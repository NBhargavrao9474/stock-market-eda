# Stock Market Exploratory Data Analysis

A local stock-market dashboard that combines a Flask and Pandas API with a React and Plotly interface. Explore bundled historical CSV datasets or import another CSV to calculate summary statistics and visualize prices and trading volume.

## Features

- Browse available stock symbols and company metadata.
- View latest, average, highest, and lowest closing prices, total volume, and return volatility.
- Plot closing prices with a 20-day moving average or switch to an OHLC candlestick chart.
- Inspect daily trading volume.
- Import CSV files matching the documented schema.
- Load bundled datasets into a local SQLite database on the first backend start.

## Technology

- **Backend:** Python, Flask, Flask-CORS, Pandas, NumPy, SQLite
- **Frontend:** React, Vite, Plotly.js

## Run locally

### Requirements

- Python 3
- Node.js and npm

### Start the backend

From the repository root, open a terminal and run:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

The API listens on `http://127.0.0.1:5000`. On first start, it reads compatible CSV files from `datasets/` and creates `backend/stock_market.db`.

### Start the frontend

In a second terminal:

```powershell
cd frontend
npm ci
npm run dev
```

Open the local URL printed by Vite (normally `http://localhost:5173`). Vite proxies `/api` requests to the Flask server on port 5000.

## Data files

The `datasets/` directory includes sample files for Indian equities, NVDA, META, a technology basket, and a small upload example. The application expects these columns (case-insensitive):

```text
symbol,date,open,high,low,close,volume
```

`date` should be parseable as a date; numeric fields should contain prices and volume. The CSV source and redistribution terms are not documented in the project files, so verify them before making the repository public.

## API overview

- `GET /api/symbols` — list symbols available in the local database
- `GET /api/companies` — list symbols with company metadata
- `GET /api/data?symbol=NVDA` — return summary statistics and chart series
- `POST /api/upload` — import a CSV file

The SQLite database is runtime data and is excluded from version control. The repository includes the source CSVs needed to initialize it.
