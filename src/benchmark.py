"""
Forecast reality check — why naive FX forecasting is hard to beat.

Exchange rates behave close to a random walk: the best guess of tomorrow's rate
is today's rate. This module backtests two simple one-step-ahead forecasters on
a hold-out window and reports error metrics, demonstrating that a moving-average
model does NOT beat the random walk out of sample. Showing this is a sign of
statistical maturity — not a failure to "predict" FX.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def _metrics(actual: pd.Series, pred: pd.Series) -> dict:
    err = (actual - pred).dropna()
    rmse = float(np.sqrt((err ** 2).mean()))
    mae = float(err.abs().mean())
    return {"rmse": rmse, "mae": mae}


def backtest(prices: pd.Series, ma_window: int = 20,
             test_frac: float = 0.3) -> dict:
    """One-step-ahead backtest of random-walk vs moving-average forecasts.

    random walk : prediction_t = price_{t-1}
    moving avg   : prediction_t = mean(price_{t-ma_window .. t-1})

    Returns metrics for both plus a tidy frame for plotting, evaluated on the
    last `test_frac` of the series.
    """
    prices = prices.dropna()
    n = len(prices)
    split = int(n * (1 - test_frac))

    rw_pred = prices.shift(1)
    ma_pred = prices.shift(1).rolling(ma_window).mean()

    test_idx = prices.index[split:]
    actual = prices.loc[test_idx]
    rw = rw_pred.loc[test_idx]
    ma = ma_pred.loc[test_idx]

    rw_m = _metrics(actual, rw)
    ma_m = _metrics(actual, ma)

    frame = pd.DataFrame({
        "actual": actual,
        "random_walk": rw,
        "moving_avg": ma,
    })

    rw_wins = rw_m["rmse"] <= ma_m["rmse"]
    verdict = (
        "The random walk is not beaten by the moving-average model out of "
        "sample — consistent with FX being close to a random walk."
        if rw_wins else
        "The moving-average edged the random walk on this window — treat with "
        "caution; it rarely holds across periods."
    )

    return {
        "n_test": len(actual),
        "ma_window": ma_window,
        "random_walk": {k: round(v, 6) for k, v in rw_m.items()},
        "moving_avg": {k: round(v, 6) for k, v in ma_m.items()},
        "random_walk_wins": bool(rw_wins),
        "verdict": verdict,
        "frame": frame,
    }
