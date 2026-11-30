from flask import Flask, jsonify, request
from flask_cors import CORS
import sqlite3
import os
from datetime import date, timedelta
import pandas as pd
import numpy as np

app = Flask(__name__)
CORS(app)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE_DIR, "stock_market.db")
DATASETS_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "datasets"))

COMPANY_METADATA = {
    # US Listed
    "AAPL": {"name": "Apple Inc.", "currency": "$", "market": "US (NASDAQ)", "country": "US"},
    "AMD": {"name": "Advanced Micro Devices", "currency": "$", "market": "US (NASDAQ)", "country": "US"},
    "AMZN": {"name": "Amazon.com Inc.", "currency": "$", "market": "US (NASDAQ)", "country": "US"},
    "GOOGL": {"name": "Alphabet Inc.", "currency": "$", "market": "US (NASDAQ)", "country": "US"},
    "INTC": {"name": "Intel Corp.", "currency": "$", "market": "US (NASDAQ)", "country": "US"},
    "META": {"name": "Meta Platforms", "currency": "$", "market": "US (NASDAQ)", "country": "US"},
    "MSFT": {"name": "Microsoft Corp.", "currency": "$", "market": "US (NASDAQ)", "country": "US"},
    "NFLX": {"name": "Netflix Inc.", "currency": "$", "market": "US (NASDAQ)", "country": "US"},
    "NVDA": {"name": "NVIDIA Corp.", "currency": "$", "market": "US (NASDAQ)", "country": "US"},
    "TSLA": {"name": "Tesla Inc.", "currency": "$", "market": "US (NASDAQ)", "country": "US"},

    # Indian Listed (NSE/BSE)
    "RELIANCE": {"name": "Reliance Industries", "currency": "₹", "market": "India (NSE/BSE)", "country": "IN"},
    "TCS": {"name": "Tata Consultancy Services", "currency": "₹", "market": "India (NSE)", "country": "IN"},
    "INFY": {"name": "Infosys Ltd", "currency": "₹", "market": "India (NSE)", "country": "IN"},
    "HDFCBANK": {"name": "HDFC Bank Ltd", "currency": "₹", "market": "India (NSE)", "country": "IN"},
    "TATAMOTORS": {"name": "Tata Motors Ltd", "currency": "₹", "market": "India (NSE)", "country": "IN"},
    "ICICIBANK": {"name": "ICICI Bank Ltd", "currency": "₹", "market": "India (NSE)", "country": "IN"},
    "SBIN": {"name": "State Bank of India", "currency": "₹", "market": "India (NSE)", "country": "IN"},
    "BHARTIARTL": {"name": "Bharti Airtel Ltd", "currency": "₹", "market": "India (NSE)", "country": "IN"},
    "ITC": {"name": "ITC Limited", "currency": "₹", "market": "India (NSE)", "country": "IN"},
    "WIPRO": {"name": "Wipro Limited", "currency": "₹", "market": "India (NSE)", "country": "IN"},
}

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS stock_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol TEXT NOT NULL,
            date TEXT NOT NULL,
            open REAL,
            high REAL,
            low REAL,
            close REAL,
            volume INTEGER,
            UNIQUE(symbol, date)
        )
    """)

    count = conn.execute(
        "SELECT COUNT(*) AS c FROM stock_data"
    ).fetchone()["c"]

    if count == 0:
        # Load from datasets folder if available
        if os.path.isdir(DATASETS_DIR):
            csv_files = [f for f in os.listdir(DATASETS_DIR) if f.endswith(".csv")]
            for csv_file in csv_files:
                csv_path = os.path.join(DATASETS_DIR, csv_file)
                try:
                    df = pd.read_csv(csv_path)
                    df.columns = [c.strip().lower() for c in df.columns]
                    required = ["symbol", "date", "open", "high", "low", "close", "volume"]
                    if all(col in df.columns for col in required):
                        df["symbol"] = df["symbol"].astype(str).str.upper()
                        df["date"] = pd.to_datetime(df["date"]).dt.strftime("%Y-%m-%d")
                        rows = df[required].replace({np.nan: None}).values.tolist()
                        conn.executemany("""
                            INSERT OR IGNORE INTO stock_data
                            (symbol, date, open, high, low, close, volume)
                            VALUES (?, ?, ?, ?, ?, ?, ?)
                        """, rows)
                except Exception as err:
                    print(f"Error loading {csv_file}: {err}")

        # Check if table still has zero or few records, generate defaults
        current_count = conn.execute("SELECT COUNT(*) AS c FROM stock_data").fetchone()["c"]
        if current_count == 0:
            rng = np.random.default_rng(42)
            symbols = ["AAPL", "GOOGL", "MSFT", "AMZN", "TSLA"]
            base_prices = {
                "AAPL": 230,
                "GOOGL": 175,
                "MSFT": 420,
                "AMZN": 220,
                "TSLA": 390
            }

            rows = []
            for symbol in symbols:
                price = base_prices[symbol]
                for i in range(180):
                    current_date = date(2025, 1, 1) + timedelta(days=i)
                    if current_date.weekday() >= 5:
                        continue
                    daily_change = rng.normal(0.001, 0.018)
                    open_price = price * (1 + rng.normal(0, 0.006))
                    close_price = max(1, open_price * (1 + daily_change))
                    high_price = max(open_price, close_price) * (1 + abs(rng.normal(0, 0.008)))
                    low_price = min(open_price, close_price) * (1 - abs(rng.normal(0, 0.008)))
                    volume = int(rng.integers(800_000, 8_000_000))
                    rows.append((
                        symbol,
                        current_date.isoformat(),
                        round(open_price, 2),
                        round(high_price, 2),
                        round(low_price, 2),
                        round(close_price, 2),
                        volume
                    ))
                    price = close_price

            conn.executemany("""
                INSERT OR IGNORE INTO stock_data
                (symbol, date, open, high, low, close, volume)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, rows)

        conn.commit()

    conn.close()

@app.get("/api/companies")
def get_companies():
    conn = get_db()
    rows = conn.execute("""
        SELECT DISTINCT symbol
        FROM stock_data
        ORDER BY symbol
    """).fetchall()
    conn.close()

    result = []
    for row in rows:
        sym = row["symbol"]
        info = COMPANY_METADATA.get(sym, {
            "name": sym,
            "currency": "$",
            "market": "Other",
            "country": "Other"
        })
        result.append({
            "symbol": sym,
            "name": info["name"],
            "currency": info["currency"],
            "market": info["market"],
            "country": info["country"]
        })
    return jsonify(result)

@app.get("/api/symbols")
def get_symbols():
    conn = get_db()

    rows = conn.execute("""
        SELECT DISTINCT symbol
        FROM stock_data
        ORDER BY symbol
    """).fetchall()

    conn.close()

    return jsonify([row["symbol"] for row in rows])

@app.get("/api/data")
def get_data():
    symbol = request.args.get("symbol", "AAPL").upper()

    conn = get_db()

    rows = conn.execute("""
        SELECT date, open, high, low, close, volume
        FROM stock_data
        WHERE symbol = ?
        ORDER BY date
    """, (symbol,)).fetchall()

    conn.close()

    if not rows:
        return jsonify({"error": "Stock symbol not found"}), 404

    df = pd.DataFrame([dict(row) for row in rows])

    df["date"] = pd.to_datetime(df["date"])

    # Pandas EDA
    df["daily_return"] = df["close"].pct_change()
    df["moving_avg_20"] = df["close"].rolling(20).mean()

    returns = df["daily_return"].dropna()
    std_val = returns.std()
    volatility = round(float(std_val * 100), 2) if pd.notna(std_val) else 0.0

    meta = COMPANY_METADATA.get(symbol, {
        "name": symbol,
        "currency": "$",
        "market": "Other",
        "country": "Other"
    })

    summary = {
        "symbol": symbol,
        "company_name": meta["name"],
        "currency": meta["currency"],
        "market": meta["market"],
        "country": meta["country"],
        "records": int(len(df)),
        "latest_close": round(float(df["close"].iloc[-1]), 2),
        "highest_close": round(float(df["close"].max()), 2),
        "lowest_close": round(float(df["close"].min()), 2),
        "average_close": round(float(df["close"].mean()), 2),
        "volatility": volatility,
        "total_volume": int(df["volume"].sum())
    }

    ma_clean = [
        None if pd.isna(val) else round(float(val), 2)
        for val in df["moving_avg_20"]
    ]

    chart = {
        "dates": df["date"].dt.strftime("%Y-%m-%d").tolist(),
        "open": [round(float(o), 2) if pd.notna(o) else None for o in df["open"]],
        "high": [round(float(h), 2) if pd.notna(h) else None for h in df["high"]],
        "low": [round(float(l), 2) if pd.notna(l) else None for l in df["low"]],
        "close": [round(float(c), 2) if pd.notna(c) else None for c in df["close"]],
        "moving_avg_20": ma_clean,
        "volume": [int(v) if pd.notna(v) else 0 for v in df["volume"]]
    }

    return jsonify({
        "summary": summary,
        "chart": chart
    })

@app.post("/api/upload")
def upload_csv():
    if "file" not in request.files:
        return jsonify({"error": "No CSV file uploaded"}), 400

    file = request.files["file"]

    if file.filename == "":
        return jsonify({"error": "Please choose a CSV file"}), 400

    try:
        df = pd.read_csv(file)
        df.columns = [column.strip().lower() for column in df.columns]

        required = [
            "symbol", "date", "open",
            "high", "low", "close", "volume"
        ]

        missing = [
            column for column in required
            if column not in df.columns
        ]

        if missing:
            return jsonify({
                "error": "Missing columns: " + ", ".join(missing)
            }), 400

        df["symbol"] = df["symbol"].astype(str).str.upper()
        df["date"] = pd.to_datetime(
            df["date"]
        ).dt.strftime("%Y-%m-%d")

        imported_symbols = sorted(df["symbol"].dropna().unique().tolist())

        conn = get_db()

        rows = df[required].replace({
            np.nan: None
        }).values.tolist()

        conn.executemany("""
            INSERT OR REPLACE INTO stock_data
            (symbol, date, open, high, low, close, volume)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, rows)

        conn.commit()
        conn.close()

        return jsonify({
            "message": f"{len(rows)} records imported successfully.",
            "symbols": imported_symbols
        })

    except Exception as error:
        return jsonify({"error": str(error)}), 400

if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=5000, debug=True)
