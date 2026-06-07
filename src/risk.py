"""
FX risk analytics — pure functions over a price/return series or matrix.

All functions take plain pandas objects so they are trivially unit-testable and
independent of the data source or the dashboard. Conventions:
  * "prices" = exchange-rate levels (quote per 1 base), indexed by date
  * "returns" = daily log returns
  * annualisation uses 252 trading days
"""
from __future__ import annotations

import numpy as np
import pandas as pd

TRADING_DAYS = 252


def log_returns(prices: pd.DataFrame | pd.Series) -> pd.DataFrame | pd.Series:
    """Daily log returns. First row (NaN) is dropped."""
    return np.log(prices / prices.shift(1)).dropna(how="all")


def rolling_volatility(returns: pd.Series, window: int = 30,
                       annualize: bool = True) -> pd.Series:
    """Rolling standard deviation of returns, annualised by default."""
    vol = returns.rolling(window).std()
    if annualize:
        vol = vol * np.sqrt(TRADING_DAYS)
    return vol


def annualized_volatility(returns: pd.Series) -> float:
    """Single annualised volatility figure for the whole sample."""
    return float(returns.std() * np.sqrt(TRADING_DAYS))


def correlation_matrix(returns: pd.DataFrame) -> pd.DataFrame:
    """Pearson correlation of daily returns across currencies."""
    return returns.corr()


def drawdown(prices: pd.Series) -> pd.Series:
    """Drawdown series: current level relative to the running peak (<= 0)."""
    running_max = prices.cummax()
    return prices / running_max - 1.0


def max_drawdown(prices: pd.Series) -> float:
    """Worst peak-to-trough decline over the sample (negative number)."""
    return float(drawdown(prices).min())


def historical_var(returns: pd.Series, alpha: float = 0.95) -> float:
    """Historical Value-at-Risk: the loss not exceeded with prob `alpha`.

    Returned as a POSITIVE number (magnitude of the daily loss at the
    (1-alpha) quantile of the return distribution).
    """
    q = returns.quantile(1 - alpha)
    return float(-q)


def expected_shortfall(returns: pd.Series, alpha: float = 0.95) -> float:
    """Expected Shortfall (CVaR): mean loss in the worst (1-alpha) tail."""
    q = returns.quantile(1 - alpha)
    tail = returns[returns <= q]
    if tail.empty:
        return float("nan")
    return float(-tail.mean())


def summary_table(prices: pd.DataFrame, alpha: float = 0.95) -> pd.DataFrame:
    """Per-currency risk summary used by the dashboard's Risk tab."""
    rets = log_returns(prices)
    rows = []
    for col in prices.columns:
        r = rets[col].dropna()
        if r.empty:
            continue
        rows.append({
            "currency": col,
            "ann_volatility_%": round(annualized_volatility(r) * 100, 2),
            f"VaR_{int(alpha*100)}_%": round(historical_var(r, alpha) * 100, 3),
            f"ES_{int(alpha*100)}_%": round(expected_shortfall(r, alpha) * 100, 3),
            "max_drawdown_%": round(max_drawdown(prices[col].dropna()) * 100, 2),
        })
    return pd.DataFrame(rows).set_index("currency")
