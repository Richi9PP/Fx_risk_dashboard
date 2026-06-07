"""
FX Risk & Cost Dashboard — Streamlit + Plotly.

    streamlit run app.py

Real ECB reference rates (via the cached Frankfurter snapshot) with four views:
  1. Rates Explorer   — interactive rate history, any base currency
  2. Risk             — rolling volatility, correlations, VaR/ES, drawdowns
  3. Cost Simulator   — mid-market vs marked-up conversion (the Revolut angle)
  4. Forecast check   — random-walk vs moving-average backtest
"""
from __future__ import annotations

import os
import sys

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))
import data as fxdata          # noqa: E402
import risk                    # noqa: E402
import cost                    # noqa: E402
import benchmark               # noqa: E402
import theme                   # noqa: E402

st.set_page_config(page_title="FX Risk & Cost Dashboard", page_icon="💱",
                   layout="wide")
theme.inject_css()

ACCENT = theme.ACCENT


@st.cache_data(ttl=60 * 60)
def get_rates() -> pd.DataFrame:
    return fxdata.load_rates()


rates_eur = get_rates()
all_ccys = sorted(list(rates_eur.columns) + ["EUR"])

# --------------------------------------------------------------------------- #
# Sidebar controls
# --------------------------------------------------------------------------- #
st.sidebar.title("💱 FX Risk & Cost")
st.sidebar.caption("Real ECB reference rates · Frankfurter API")

base = st.sidebar.selectbox("Base currency", all_ccys,
                            index=all_ccys.index("EUR"))
rates = fxdata.rebase(rates_eur, base).drop(columns=[base])

dmin, dmax = rates.index.min().date(), rates.index.max().date()
start, end = st.sidebar.slider(
    "Date range", min_value=dmin, max_value=dmax, value=(dmin, dmax),
    format="YYYY-MM")
rates = rates.loc[str(start):str(end)]

default_quotes = [c for c in ["USD", "GBP", "PLN", "CHF"] if c in rates.columns][:4]
quotes = st.sidebar.multiselect("Currencies to compare", list(rates.columns),
                                default=default_quotes or list(rates.columns)[:3])

st.sidebar.markdown("---")
st.sidebar.caption(f"Data: {dmin} → {dmax} · {len(rates_eur.columns)} currencies "
                   f"· {len(rates_eur):,} trading days")

st.markdown(
    "<div style='display:flex;align-items:center;gap:.6rem;"
    "font-family:Geist Mono,monospace;font-size:.72rem;letter-spacing:.18em;"
    "text-transform:uppercase;color:#a89e86;margin-bottom:.2rem'>"
    "<span style='width:7px;height:7px;border-radius:50%;background:#5bbfa6;"
    "box-shadow:0 0 0 3px rgba(91,191,166,0.18)'></span>Live · ECB reference rates</div>",
    unsafe_allow_html=True)
st.title("FX Risk & Cost Dashboard")
st.caption(f"Quote currencies are priced as **units per 1 {base}**. "
           "Data are real ECB daily reference rates.")

tab_rates, tab_risk, tab_cost, tab_fc = st.tabs(
    ["📈 Rates Explorer", "📊 Risk", "💸 Cost Simulator", "🎯 Forecast check"])

# --------------------------------------------------------------------------- #
# Tab 1 — Rates Explorer
# --------------------------------------------------------------------------- #
with tab_rates:
    st.subheader(f"Exchange-rate history (per 1 {base})")
    normalize = st.checkbox("Index to 100 at start (compare relative moves)",
                            value=False)
    if not quotes:
        st.info("Pick at least one currency in the sidebar.")
    else:
        plot_df = rates[quotes].dropna(how="all")
        if normalize:
            plot_df = plot_df / plot_df.iloc[0] * 100
        fig = px.line(plot_df, labels={"value": "rate", "date": "", "variable": ""})
        fig.update_traces(line=dict(width=2.2))
        fig.update_layout(legend_title_text="")
        theme.style_fig(fig, height=460)
        st.plotly_chart(fig, width="stretch")

        cols = st.columns(len(quotes))
        for c, q in zip(cols, quotes):
            s = rates[q].dropna()
            chg = (s.iloc[-1] / s.iloc[0] - 1) * 100
            c.metric(f"{base}/{q}", f"{s.iloc[-1]:.4f}", f"{chg:+.1f}% over period")

# --------------------------------------------------------------------------- #
# Tab 2 — Risk
# --------------------------------------------------------------------------- #
with tab_risk:
    st.subheader("Volatility, correlation & tail risk")
    c1, c2 = st.columns(2)
    window = c1.slider("Rolling volatility window (days)", 10, 120, 30, step=5)
    alpha = c2.select_slider("VaR / ES confidence", options=[0.90, 0.95, 0.99],
                             value=0.95)

    rets = risk.log_returns(rates[quotes]) if quotes else risk.log_returns(rates)

    if quotes:
        vol = pd.DataFrame({q: risk.rolling_volatility(rets[q], window) * 100
                            for q in quotes}).dropna(how="all")
        figv = px.line(vol, labels={"value": "annualised vol (%)", "date": "",
                                    "variable": ""})
        figv.update_traces(line=dict(width=2.2))
        figv.update_layout(legend_title_text="")
        theme.style_fig(figv, height=380)
        st.plotly_chart(figv, width="stretch")

    left, right = st.columns([1, 1])
    with left:
        st.markdown("**Return correlation**")
        corr = risk.correlation_matrix(risk.log_returns(rates[quotes])) \
            if len(quotes) >= 2 else None
        if corr is not None:
            figc = px.imshow(corr, text_auto=".2f", color_continuous_scale="RdBu",
                             zmin=-1, zmax=1, aspect="auto")
            theme.style_fig(figc, height=360)
            figc.update_xaxes(showgrid=False)
            figc.update_yaxes(showgrid=False)
            st.plotly_chart(figc, width="stretch")
        else:
            st.info("Select at least two currencies for a correlation matrix.")
    with right:
        st.markdown(f"**Risk summary** (VaR/ES at {int(alpha*100)}%)")
        st.dataframe(risk.summary_table(rates[quotes] if quotes else rates, alpha),
                     width="stretch")
    st.caption("VaR = daily loss not exceeded with the given confidence; "
               "ES = average loss in the tail beyond VaR; vol annualised with √252.")

# --------------------------------------------------------------------------- #
# Tab 3 — Cost Simulator
# --------------------------------------------------------------------------- #
with tab_cost:
    st.subheader("What does an FX markup really cost?")
    c1, c2, c3 = st.columns(3)
    pair_ccy = c1.selectbox("Convert to", list(rates.columns),
                            index=0 if "USD" not in rates.columns
                            else list(rates.columns).index("USD"))
    amount = c2.number_input(f"Amount ({base})", min_value=1.0, value=1000.0,
                             step=100.0)
    markup = c3.slider("Provider markup (%)", 0.0, 5.0, 2.5, step=0.1)

    series = rates[pair_ccy].dropna()
    mid = float(series.iloc[-1])
    res = cost.convert(amount, mid, markup)

    m1, m2, m3 = st.columns(3)
    m1.metric("Mid-market you'd receive", f"{res['mid_received']:,.2f} {pair_ccy}")
    m2.metric("With markup you'd receive",
              f"{res['customer_received']:,.2f} {pair_ccy}",
              f"-{res['hidden_fee_quote']:,.2f}")
    m3.metric("Hidden fee", f"{res['hidden_fee_quote']:,.2f} {pair_ccy}",
              f"{markup:.1f}% of value")

    st.markdown(f"**The spread you pay** — mid-market {base}/{pair_ccy} vs the "
                f"rate you'd get at a {markup:.1f}% markup. The shaded band is "
                "the cut taken on every conversion.")
    band = cost.spread_band(series, markup)
    figk = go.Figure()
    figk.add_trace(go.Scatter(
        x=band.index, y=band["mid-market rate"], name="mid-market rate",
        line=dict(color=theme.GOLD, width=2.4)))
    figk.add_trace(go.Scatter(
        x=band.index, y=band["your rate (with markup)"], name="your rate",
        line=dict(color=theme.CORAL, width=2.2), fill="tonexty",
        fillcolor="rgba(224,106,82,0.16)"))
    theme.style_fig(figk, height=340)
    figk.update_layout(yaxis_title=f"{pair_ccy} per 1 {base}", hovermode="x unified")
    st.plotly_chart(figk, width="stretch")

    cum = cost.cumulative_savings(series, amount, markup)
    st.caption(f"Convert **{amount:,.0f} {base} → {pair_ccy}** every trading day "
               f"over this period and the markup quietly skims "
               f"**{cum.iloc[-1]:,.0f} {pair_ccy}** in total — the saving a "
               "mid-market rate delivers.")

# --------------------------------------------------------------------------- #
# Tab 4 — Forecast reality check
# --------------------------------------------------------------------------- #
with tab_fc:
    st.subheader("Can we forecast FX? A random-walk reality check")
    c1, c2, c3 = st.columns(3)
    fc_ccy = c1.selectbox("Currency", list(rates.columns), key="fc_ccy")
    ma_window = c2.slider("Moving-average window", 5, 60, 20, step=5)
    test_frac = c3.slider("Hold-out fraction", 0.1, 0.5, 0.3, step=0.05)

    bt = benchmark.backtest(rates[fc_ccy], ma_window=ma_window, test_frac=test_frac)
    a, b = st.columns(2)
    a.metric("Random walk — RMSE", f"{bt['random_walk']['rmse']:.5f}")
    b.metric("Moving average — RMSE", f"{bt['moving_avg']['rmse']:.5f}",
             f"{(bt['moving_avg']['rmse']-bt['random_walk']['rmse']):+.5f} vs RW")

    fr = bt["frame"].dropna()
    figf = px.line(fr, labels={"value": f"{base}/{fc_ccy}", "date": "",
                               "variable": ""})
    figf.update_traces(line=dict(width=2.2))
    figf.update_layout(legend_title_text="")
    theme.style_fig(figf, height=380)
    st.plotly_chart(figf, width="stretch")
    (st.success if bt["random_walk_wins"] else st.warning)(bt["verdict"])

st.markdown("---")
st.caption("Built by Patryk Piasecki · data: European Central Bank via Frankfurter "
           "· not investment advice.")
