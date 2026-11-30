import { useEffect, useState } from "react";
import Plot from "react-plotly.js";
import "./App.css";

function StatCard({ title, value }) {
  return (
    <div className="stat-card">
      <span>{title}</span>
      <strong>{value}</strong>
    </div>
  );
}

function App() {
  const [symbols, setSymbols] = useState([]);
  const [symbol, setSymbol] = useState("");
  const [data, setData] = useState(null);
  const [file, setFile] = useState(null);
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);
  const [chartType, setChartType] = useState("line");

  useEffect(() => {
    loadSymbols();
  }, []);

  useEffect(() => {
    if (symbol) loadData(symbol);
  }, [symbol]);

  async function loadSymbols(selectSymbol) {
    try {
      const response = await fetch("/api/symbols");
      const result = await response.json();
      setSymbols(result);
      const target = selectSymbol || (result.includes(symbol) ? symbol : result[0]);
      if (target) {
        setSymbol(target);
        loadData(target);
      }
    } catch (err) {
      setMessage("Backend is not running. Start Flask first.");
    }
  }

  async function loadData(stockSymbol) {
    if (!stockSymbol) return;
    setLoading(true);
    try {
      const response = await fetch(`/api/data?symbol=${stockSymbol}`);
      const result = await response.json();
      if (result.error) {
        setMessage(result.error);
        setData(null);
        return;
      }
      setData(result);
    } catch (err) {
      setMessage(`Failed to load data for ${stockSymbol}: ${err.message}`);
      setData(null);
    } finally {
      setLoading(false);
    }
  }

  async function uploadCSV() {
    if (!file) {
      setMessage("Please choose a CSV file first.");
      return;
    }

    try {
      const formData = new FormData();
      formData.append("file", file);

      const response = await fetch("/api/upload", {
        method: "POST",
        body: formData
      });

      const result = await response.json();
      setMessage(result.message || result.error);

      if (response.ok && result.message) {
        const firstSymbol = result.symbols && result.symbols.length > 0 ? result.symbols[0] : null;
        await loadSymbols(firstSymbol);
      }
    } catch (err) {
      setMessage(`Upload error: ${err.message}`);
    }
  }

  const summary = data?.summary;
  const chart = data?.chart;

  const commonLayout = {
    paper_bgcolor: "transparent",
    plot_bgcolor: "transparent",
    font: { color: "#dbe7ff" },
    margin: { t: 20, r: 20, b: 50, l: 55 },
    xaxis: { gridcolor: "#24324a" },
    yaxis: { gridcolor: "#24324a" },
    legend: { orientation: "h" },
    autosize: true
  };

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <div className="logo">↗</div>
          <div>
            <h2>Stock EDA</h2>
            <p>Market Analytics</p>
          </div>
        </div>

        <div className="side-section">
          <label>Stock Symbol</label>
          <select value={symbol} onChange={(e) => setSymbol(e.target.value)}>
            {symbols.map((item) => (
              <option key={item} value={item}>{item}</option>
            ))}
          </select>
        </div>

        <div className="side-section upload">
          <label>Import CSV</label>
          <input
            type="file"
            accept=".csv"
            onChange={(e) => setFile(e.target.files[0])}
          />
          <button onClick={uploadCSV}>Import Data</button>
          <small>
            Required: symbol, date, open, high, low, close, volume
          </small>
        </div>

        <div className="tech-stack">
          <span>React</span>
          <span>Vite</span>
          <span>Flask</span>
          <span>Pandas</span>
          <span>SQLite</span>
          <span>Plotly</span>
        </div>
      </aside>

      <main className="main">
        <header className="header">
          <div>
            <div className="eyebrow">PYTHON • PANDAS • PLOTLY • SQLITE</div>
            <h1>Stock Market Exploratory Data Analysis</h1>
            <p>
              Explore historical prices, trading volume, moving averages and
              market volatility.
            </p>
          </div>

          <div className="status">
            <span className="dot"></span>
            Live Dashboard
          </div>
        </header>

        {message && <div className="message">{message}</div>}

        {summary && chart ? (
          <>
            <section className="stats">
              <StatCard title="Latest Close" value={`$${summary.latest_close}`} />
              <StatCard title="Highest Close" value={`$${summary.highest_close}`} />
              <StatCard title="Lowest Close" value={`$${summary.lowest_close}`} />
              <StatCard title="Volatility" value={`${summary.volatility}%`} />
            </section>

            <section className="chart-card large">
              <div className="card-heading">
                <div>
                  <h2>{summary.symbol} Price Trend</h2>
                  <p>{summary.records} historical trading records</p>
                </div>
                <div style={{ display: "flex", gap: "8px", alignItems: "center" }}>
                  <button
                    type="button"
                    style={{
                      width: "auto",
                      margin: 0,
                      padding: "6px 14px",
                      fontSize: "12px",
                      cursor: "pointer",
                      borderRadius: "6px",
                      background: chartType === "line" ? "#4b83f5" : "#1a273f",
                      color: chartType === "line" ? "#fff" : "#94a3b8"
                    }}
                    onClick={() => setChartType("line")}
                  >
                    Line
                  </button>
                  <button
                    type="button"
                    style={{
                      width: "auto",
                      margin: 0,
                      padding: "6px 14px",
                      fontSize: "12px",
                      cursor: "pointer",
                      borderRadius: "6px",
                      background: chartType === "candlestick" ? "#4b83f5" : "#1a273f",
                      color: chartType === "candlestick" ? "#fff" : "#94a3b8"
                    }}
                    onClick={() => setChartType("candlestick")}
                  >
                    Candlestick
                  </button>
                  <span className="badge">20-Day MA</span>
                </div>
              </div>

              <Plot
                data={
                  chartType === "candlestick" && chart.open && chart.open.length > 0
                    ? [
                        {
                          x: chart.dates,
                          open: chart.open,
                          high: chart.high,
                          low: chart.low,
                          close: chart.close,
                          type: "candlestick",
                          name: "OHLC",
                          increasing: { line: { color: "#22c55e" } },
                          decreasing: { line: { color: "#ef4444" } }
                        },
                        {
                          x: chart.dates,
                          y: chart.moving_avg_20,
                          type: "scatter",
                          mode: "lines",
                          name: "20-Day Moving Avg",
                          line: { width: 2, dash: "dash", color: "#f59e0b" }
                        }
                      ]
                    : [
                        {
                          x: chart.dates,
                          y: chart.close,
                          type: "scatter",
                          mode: "lines",
                          name: "Close Price",
                          line: { width: 2, color: "#38bdf8" }
                        },
                        {
                          x: chart.dates,
                          y: chart.moving_avg_20,
                          type: "scatter",
                          mode: "lines",
                          name: "20-Day Moving Avg",
                          line: { width: 2, dash: "dash", color: "#f59e0b" }
                        }
                      ]
                }
                layout={{
                  ...commonLayout,
                  height: 420,
                  yaxis: { ...commonLayout.yaxis, tickprefix: "$" }
                }}
                config={{ responsive: true, displaylogo: false }}
                useResizeHandler
                style={{ width: "100%" }}
              />
            </section>

            <section className="bottom-grid">
              <div className="chart-card">
                <div className="card-heading">
                  <div>
                    <h2>Trading Volume</h2>
                    <p>Daily market activity</p>
                  </div>
                </div>

                <Plot
                  data={[
                    {
                      x: chart.dates,
                      y: chart.volume,
                      type: "bar",
                      name: "Volume"
                    }
                  ]}
                  layout={{
                    ...commonLayout,
                    height: 350
                  }}
                  config={{ responsive: true, displaylogo: false }}
                  useResizeHandler
                  style={{ width: "100%" }}
                />
              </div>

              <div className="chart-card">
                <div className="card-heading">
                  <div>
                    <h2>EDA Summary</h2>
                    <p>Calculated using Pandas</p>
                  </div>
                </div>

                <div className="summary">
                  <div><span>Symbol</span><b>{summary.symbol}</b></div>
                  <div><span>Average Close</span><b>${summary.average_close}</b></div>
                  <div><span>Total Volume</span><b>{summary.total_volume.toLocaleString()}</b></div>
                  <div><span>Highest Close</span><b>${summary.highest_close}</b></div>
                  <div><span>Lowest Close</span><b>${summary.lowest_close}</b></div>
                  <div><span>Volatility</span><b>{summary.volatility}%</b></div>
                </div>
              </div>
            </section>
          </>
        ) : (
          <div className="empty">
            <div className="empty-icon">📊</div>
            <h2>{loading ? "Loading stock analysis..." : "No data available"}</h2>
            <p>{loading ? "Calculating statistical metrics with Pandas..." : "Select a stock symbol from the sidebar or import a CSV."}</p>
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
