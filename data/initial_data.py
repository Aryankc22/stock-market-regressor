import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path
import time

# ── Current Nifty 50 constituents with Sectors (March 2026 review) ───────────
NIFTY50 = [
    # (Yahoo Finance Ticker,       Clean Name,       Sector)
    ("RELIANCE.NS",    "RELIANCE",    "Energy"),
    ("HDFCBANK.NS",    "HDFCBANK",    "Financial Services"),
    ("BHARTIARTL.NS",  "BHARTIARTL",  "Telecommunication"),
    ("SBIN.NS",        "SBIN",        "Financial Services"),
    ("ICICIBANK.NS",   "ICICIBANK",   "Financial Services"),
    ("TCS.NS",         "TCS",         "Information Technology"),
    ("INFY.NS",        "INFY",        "Information Technology"),
    ("BAJFINANCE.NS",  "BAJFINANCE",  "Financial Services"),
    ("HINDUNILVR.NS",  "HINDUNILVR",  "FMCG"),
    ("LT.NS",          "LT",          "Construction"),
    ("SUNPHARMA.NS",   "SUNPHARMA",   "Healthcare"),
    ("MARUTI.NS",      "MARUTI",      "Automobile"),
    ("M&M.NS",         "M&M",         "Automobile"),
    ("HCLTECH.NS",     "HCLTECH",     "Information Technology"),
    ("AXISBANK.NS",    "AXISBANK",    "Financial Services"),
    ("ITC.NS",         "ITC",         "FMCG"),
    ("NTPC.NS",        "NTPC",        "Power"),
    ("ONGC.NS",        "ONGC",        "Energy"),
    ("KOTAKBANK.NS",   "KOTAKBANK",   "Financial Services"),
    ("TITAN.NS",       "TITAN",       "Consumer Durables"),
    ("ULTRACEMCO.NS",  "ULTRACEMCO",  "Construction Materials"),
    ("ADANIPORTS.NS",  "ADANIPORTS",  "Services"),
    ("BEL.NS",         "BEL",         "Capital Goods"),
    ("TECHM.NS",       "TECHM",       "Information Technology"),
    ("WIPRO.NS",       "WIPRO",       "Information Technology"),
    ("TATACONSUM.NS",  "TATACONSUM",  "FMCG"),          # Tata Consumer Products
    ("BAJAJ-AUTO.NS",  "BAJAJ-AUTO",  "Automobile"),
    ("ASIANPAINT.NS",  "ASIANPAINT",  "Consumer Durables"),
    ("TATASTEEL.NS",   "TATASTEEL",   "Metals & Mining"),
    ("POWERGRID.NS",   "POWERGRID",   "Power"),
    ("NESTLEIND.NS",   "NESTLEIND",   "FMCG"),
    ("BRITANNIA.NS",   "BRITANNIA",   "FMCG"),
    ("DRREDDY.NS",     "DRREDDY",     "Healthcare"),
    ("CIPLA.NS",       "CIPLA",       "Healthcare"),
    ("DIVISLAB.NS",    "DIVISLAB",    "Healthcare"),
    ("EICHERMOT.NS",   "EICHERMOT",   "Automobile"),
    ("HINDALCO.NS",    "HINDALCO",    "Metals & Mining"),
    ("JSWSTEEL.NS",    "JSWSTEEL",    "Metals & Mining"),
    ("COALINDIA.NS",   "COALINDIA",   "Metals & Mining"),
    ("BPCL.NS",        "BPCL",        "Energy"),
    ("HEROMOTOCO.NS",  "HEROMOTOCO",  "Automobile"),
    ("SHRIRAMFIN.NS",  "SHRIRAMFIN",  "Financial Services"),
    ("GRASIM.NS",      "GRASIM",      "Construction Materials"),
    ("TRENT.NS",       "TRENT",       "Consumer Discretionary"),
    ("INDUSINDBK.NS",  "INDUSINDBK",  "Financial Services"),
    ("APOLLOHOSP.NS",  "APOLLOHOSP",  "Healthcare"),
    ("BAJAJFINSV.NS",  "BAJAJFINSV",  "Financial Services"),
    ("SBILIFE.NS",     "SBILIFE",     "Financial Services"),
    ("HDFCLIFE.NS",    "HDFCLIFE",    "Financial Services"),
    ("MAXHEALTH.NS",   "MAXHEALTH",   "Healthcare"),
    # NOTE: Tata Motors trades as TTMT.NS on NSE / TATACONSUM above is separate.
    # Per user: Tata Motors → TATACONSUM was replaced; use TATACONSUM.NS
    # If you specifically need Tata Motors CV segment use TTMT.NS
    # ("TTMT.NS",        "TATAMOTORS",  "Automobile"),  # ← uncomment if needed
]

# ── Date range ────────────────────────────────────────────────────────────────
END_DATE   = datetime.today()
START_DATE = END_DATE - timedelta(days=400)  # buffer → trimmed to 250 later

# ── Output path (works on both Windows and Linux/Mac) ─────────────────────────
OUT_FILE = Path(__file__).parent / "nifty50_ohlcv_250days.csv"


def fetch_all() -> pd.DataFrame:
    frames = []
    failed = []

    print(f"Fetching {len(NIFTY50)} Nifty 50 stocks …")
    print(f"Period : {START_DATE.date()} → {END_DATE.date()}\n")

    for yf_ticker, clean_name, sector in NIFTY50:
        try:
            raw = yf.download(
                yf_ticker,
                start=START_DATE.strftime("%Y-%m-%d"),
                end=END_DATE.strftime("%Y-%m-%d"),
                auto_adjust=True,
                progress=False,
            )

            if raw.empty:
                print(f"  [WARN] No data for {yf_ticker}")
                failed.append(yf_ticker)
                continue

            # Flatten MultiIndex columns (yfinance ≥ 0.2.x)
            if isinstance(raw.columns, pd.MultiIndex):
                raw.columns = raw.columns.get_level_values(0)

            raw = raw[["Open", "High", "Low", "Close", "Volume"]].copy()
            raw.index.name = "Date"
            raw.reset_index(inplace=True)

            raw.sort_values("Date", inplace=True)
            raw = raw.tail(250).copy()

            # Add Ticker and Sector as the first two columns
            raw.insert(0, "Ticker", clean_name)
            raw.insert(1, "Sector", sector)

            frames.append(raw)
            print(f"  ✓  {clean_name:<15}  sector={sector:<30}  rows={len(raw)}")

        except Exception as exc:
            print(f"  [ERROR] {yf_ticker}: {exc}")
            failed.append(yf_ticker)

        time.sleep(0.3)

    if not frames:
        raise RuntimeError("No data fetched — check internet connection or ticker list.")

    df = pd.concat(frames, ignore_index=True)

    df["Date"]   = pd.to_datetime(df["Date"]).dt.date
    df["Open"]   = df["Open"].round(2)
    df["High"]   = df["High"].round(2)
    df["Low"]    = df["Low"].round(2)
    df["Close"]  = df["Close"].round(2)
    df["Volume"] = df["Volume"].astype("Int64")

    print(f"\n{'─'*60}")
    print(f"Total rows  : {len(df):,}")
    print(f"Stocks      : {df['Ticker'].nunique()} / {len(NIFTY50)}")
    print(f"Date range  : {df['Date'].min()} → {df['Date'].max()}")
    if failed:
        print(f"Failed      : {failed}")

    return df


if __name__ == "__main__":
    df = fetch_all()
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)   # create dir if missing
    df.to_csv(OUT_FILE, index=False)
    print(f"\n✅  Saved → {OUT_FILE.resolve()}")