"""
Conversion-cost simulator — the Revolut value-proposition module.

Banks and brokers quote a rate that is worse than the mid-market (interbank)
rate by a markup (spread). This module quantifies how much that markup costs on
a given conversion, and how it accumulates across repeated conversions — which
is exactly the saving a mid-market provider like Revolut advertises.
"""
from __future__ import annotations

import pandas as pd


def convert(amount: float, mid_rate: float, markup_pct: float) -> dict:
    """Compare a mid-market conversion with a marked-up one.

    amount      : units of the BASE currency to convert
    mid_rate    : mid-market price (quote per 1 base)
    markup_pct  : provider markup applied to the rate, e.g. 2.5 for 2.5%

    When buying the quote currency, a markup makes the effective rate worse
    (you receive fewer quote units), so the customer rate is mid * (1 - m).
    """
    m = markup_pct / 100.0
    customer_rate = mid_rate * (1 - m)
    mid_received = amount * mid_rate
    customer_received = amount * customer_rate
    fee = mid_received - customer_received
    return {
        "amount_base": amount,
        "mid_rate": mid_rate,
        "customer_rate": round(customer_rate, 6),
        "mid_received": round(mid_received, 2),
        "customer_received": round(customer_received, 2),
        "hidden_fee_quote": round(fee, 2),
        "hidden_fee_pct": round(markup_pct, 3),
    }


def cost_over_time(rate_series: pd.Series, amount: float,
                   markup_pct: float) -> pd.DataFrame:
    """The hidden fee (in quote currency) for the same conversion each day.

    Useful to show how the absolute cost of a fixed markup drifts with the
    exchange rate over time.
    """
    m = markup_pct / 100.0
    fee = amount * rate_series * m
    return pd.DataFrame({
        "mid_rate": rate_series,
        "hidden_fee": fee,
    })


def spread_band(rate_series: pd.Series, markup_pct: float) -> pd.DataFrame:
    """Mid-market rate vs the marked-up customer rate over time.

    The gap between the two lines is the spread the customer pays on every
    conversion. Because it tracks the real rate, it never collapses to a flat
    line the way a cumulative-fee total does.
    """
    m = markup_pct / 100.0
    mid = rate_series.dropna()
    return pd.DataFrame({
        "mid-market rate": mid,
        "your rate (with markup)": mid * (1 - m),
    })


def cumulative_savings(rate_series: pd.Series, amount_per_period: float,
                       markup_pct: float) -> pd.Series:
    """Cumulative hidden fee paid if converting `amount_per_period` each day.

    This is the running total a customer would save by using a mid-market rate
    instead of the marked-up one over the period.
    """
    m = markup_pct / 100.0
    per_period_fee = amount_per_period * rate_series * m
    return per_period_fee.cumsum()
