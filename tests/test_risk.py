"""Unit tests for the analytics modules (risk, cost, benchmark)."""
import os
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import risk      # noqa: E402
import cost      # noqa: E402
import benchmark  # noqa: E402


@pytest.fixture
def prices():
    # A deterministic upward series with a known dip (for drawdown).
    idx = pd.date_range("2020-01-01", periods=10, freq="D")
    return pd.Series([100, 102, 101, 105, 110, 90, 95, 99, 108, 112.0], index=idx)


def test_log_returns_length_and_values(prices):
    r = risk.log_returns(prices)
    assert len(r) == len(prices) - 1
    # first return = ln(102/100)
    assert r.iloc[0] == pytest.approx(np.log(102 / 100))


def test_max_drawdown_is_negative_and_correct(prices):
    # Peak 110 -> trough 90 => 90/110 - 1
    assert risk.max_drawdown(prices) == pytest.approx(90 / 110 - 1, rel=1e-9)
    assert risk.max_drawdown(prices) < 0


def test_var_and_es_positive_and_ordered():
    rng = np.random.default_rng(0)
    r = pd.Series(rng.normal(0, 0.01, 5000))
    var = risk.historical_var(r, 0.95)
    es = risk.expected_shortfall(r, 0.95)
    assert var > 0 and es > 0
    assert es >= var          # ES is always at least as large as VaR


def test_annualized_vol_scales_with_sqrt_252():
    r = pd.Series([0.01, -0.01, 0.02, -0.02, 0.0] * 50)
    assert risk.annualized_volatility(r) == pytest.approx(
        r.std() * np.sqrt(252))


def test_correlation_matrix_is_symmetric_unit_diagonal():
    df = pd.DataFrame({"A": np.arange(50.0), "B": np.arange(50.0)[::-1]})
    rets = risk.log_returns(df + 100)
    corr = risk.correlation_matrix(rets)
    assert corr.loc["A", "A"] == pytest.approx(1.0)
    assert corr.loc["A", "B"] == pytest.approx(corr.loc["B", "A"])


# --- cost ---------------------------------------------------------------- #
def test_convert_markup_reduces_received_amount():
    res = cost.convert(amount=1000, mid_rate=1.10, markup_pct=2.5)
    assert res["mid_received"] == pytest.approx(1100.0)
    # 2.5% markup -> receive 2.5% less
    assert res["customer_received"] == pytest.approx(1100.0 * 0.975)
    assert res["hidden_fee_quote"] == pytest.approx(1100.0 * 0.025)


def test_zero_markup_has_no_fee():
    res = cost.convert(500, 4.30, 0.0)
    assert res["hidden_fee_quote"] == pytest.approx(0.0)


def test_cumulative_savings_monotonic_nonneg():
    s = pd.Series([1.1, 1.2, 1.15, 1.3])
    cum = cost.cumulative_savings(s, amount_per_period=100, markup_pct=2.0)
    assert (cum.diff().dropna() >= 0).all()
    assert cum.iloc[-1] > 0


# --- benchmark ----------------------------------------------------------- #
def test_backtest_returns_metrics_and_frame():
    rng = np.random.default_rng(1)
    # A genuine random walk: MA should NOT beat RW out of sample.
    walk = pd.Series(100 + np.cumsum(rng.normal(0, 0.5, 500)),
                     index=pd.date_range("2021-01-01", periods=500))
    bt = benchmark.backtest(walk, ma_window=20, test_frac=0.3)
    assert {"random_walk", "moving_avg", "frame", "verdict"} <= set(bt)
    assert bt["random_walk"]["rmse"] > 0
    assert bt["random_walk_wins"] is True
