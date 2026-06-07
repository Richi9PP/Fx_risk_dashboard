"""
Data layer — real ECB foreign-exchange reference rates via the Frankfurter API.

Frankfurter (https://frankfurter.dev) is a free, key-less API that serves the
European Central Bank's daily reference rates (published every TARGET business
day since 1999). We fetch a EUR-based time series and cache it on disk as a CSV
snapshot so the dashboard is reproducible, fast, and works offline. The app can
re-base the rates to any currency on the fly.

CLI:
    python src/data.py --start 2019-01-01           # refresh the snapshot
"""
from __future__ import annotations

import argparse
import os
from datetime import date

import pandas as pd
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SNAPSHOT = os.path.join(ROOT, "data", "rates_snapshot.csv")

API = "https://api.frankfurter.dev/v1"

# Liquid, Revolut-relevant currencies (ECB publishes ~30). Base is always EUR.
CURRENCIES = [
    "USD", "GBP", "PLN", "CHF", "JPY", "AUD", "CAD",
    "SEK", "NOK", "DKK", "CZK", "HUF", "RON", "TRY", "CNY",
]

DEFAULT_START = "2019-01-01"


def fetch_timeseries(start: str, end: str | None = None,
                     symbols: list[str] | None = None,
                     base: str = "EUR") -> pd.DataFrame:
    """Return a DataFrame indexed by date, one column per currency (vs `base`)."""
    end = end or date.today().isoformat()
    symbols = symbols or CURRENCIES
    url = f"{API}/{start}..{end}"
    params = {"base": base, "symbols": ",".join(symbols)}
    resp = requests.get(url, params=params, timeout=30)
    resp.raise_for_status()
    payload = resp.json()

    df = pd.DataFrame.from_dict(payload["rates"], orient="index")
    df.index = pd.to_datetime(df.index)
    df = df.sort_index()
    df.index.name = "date"
    return df[sorted(df.columns)]


def build_snapshot(start: str = DEFAULT_START, end: str | None = None) -> pd.DataFrame:
    """Fetch the full series and persist it to data/rates_snapshot.csv."""
    df = fetch_timeseries(start, end)
    os.makedirs(os.path.dirname(SNAPSHOT), exist_ok=True)
    df.to_csv(SNAPSHOT)
    return df


def load_rates() -> pd.DataFrame:
    """Load the cached snapshot (building it on first run if missing)."""
    if not os.path.exists(SNAPSHOT):
        return build_snapshot()
    df = pd.read_csv(SNAPSHOT, index_col="date", parse_dates=["date"])
    return df.sort_index()


def rebase(rates_eur: pd.DataFrame, base: str) -> pd.DataFrame:
    """Re-express EUR-based rates against a different base currency.

    rates_eur[ccy] = units of ccy per 1 EUR. To get units of `quote` per 1
    `base`, divide the two EUR columns. EUR itself is added as a column of 1s.
    """
    df = rates_eur.copy()
    df["EUR"] = 1.0
    if base == "EUR":
        return df[sorted(df.columns)]
    if base not in df.columns:
        raise ValueError(f"Unknown base currency: {base}")
    out = df.div(df[base], axis=0)
    return out[sorted(out.columns)]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Refresh the ECB FX snapshot.")
    ap.add_argument("--start", default=DEFAULT_START)
    ap.add_argument("--end", default=None)
    args = ap.parse_args()
    df = build_snapshot(args.start, args.end)
    print(f"Saved {SNAPSHOT}")
    print(f"  rows:       {len(df):,}  ({df.index.min().date()} -> {df.index.max().date()})")
    print(f"  currencies: {', '.join(df.columns)}")
