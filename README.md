# 💱 FX Risk & Cost Dashboard

An **interactive dashboard on real foreign-exchange data** — the European Central
Bank's daily reference rates — built with **Streamlit + Plotly**. It turns raw
exchange rates into risk analytics and a Revolut-style conversion-cost analysis.

[![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](#)
[![Streamlit](https://img.shields.io/badge/Streamlit-app-FF4B4B?logo=streamlit&logoColor=white)](#)
[![Plotly](https://img.shields.io/badge/Plotly-interactive-3F4F75?logo=plotly&logoColor=white)](#)
[![Data](https://img.shields.io/badge/data-ECB%20via%20Frankfurter-2962ff)](#)
[![tests](https://img.shields.io/badge/tests-pytest%20passing-2e7d32)](#)

> **▶ Live demo:** _add your Streamlit Community Cloud URL here after deploy_

![Rates Explorer](docs/preview_rates.png)

## Why this project

It uses **real, continuously-updatable data** (no synthetic generation) and ships
an **interactive dashboard** rather than static notebooks. The domain — multi-
currency FX — is the core of a neobank like Revolut, and the four views map to
how a data team actually reasons about currencies: explore, measure risk,
quantify cost, and stay honest about what can be forecast.

## What it does — four interactive views

| Tab | Content |
|---|---|
| 📈 **Rates Explorer** | Re-base the whole dataset to **any** currency, pick pairs, date range, and an "index to 100" view to compare relative moves. |
| 📊 **Risk** | Rolling **annualised volatility**, return **correlation heatmap**, and a per-currency table of **VaR**, **Expected Shortfall** and **max drawdown**. |
| 💸 **Cost Simulator** | The Revolut angle: mid-market vs a provider **markup**. Shows the hidden fee on a conversion and the **cumulative cost** of that spread over time. |
| 🎯 **Forecast check** | A **random-walk vs moving-average** backtest showing FX is hard to beat out of sample — statistical maturity over false precision. |

**📊 Risk** — rolling volatility, return-correlation heatmap and a VaR/ES/drawdown table:

![Risk tab](docs/preview_risk.png)

**💸 Cost Simulator** — the spread you pay between the mid-market rate and a marked-up rate:

![Cost Simulator tab](docs/preview_cost.png)

**🎯 Forecast check** — a moving-average model does *not* beat the random walk out of sample:

![Forecast check tab](docs/preview_forecast.png)

## Data

**European Central Bank reference rates** via the free, key-less
[Frankfurter API](https://frankfurter.dev) — daily rates for 15 liquid
currencies since 2019 (~1,900 trading days), cached to
`data/rates_snapshot.csv` so the app is reproducible and works offline. Refresh
any time:

```bash
python src/data.py --start 2019-01-01
```

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py            # opens http://localhost:8501
pytest -q                       # 9 unit tests on the analytics
```

## Deploy a live demo (free, ~2 min)

1. Push this repo to GitHub (public).
2. Go to **share.streamlit.io** → *New app* → pick the repo, branch `main`,
   main file `app.py`.
3. Deploy. Paste the resulting URL into the **Live demo** badge above.

## Project structure

```
fx-risk-dashboard/
├── app.py                    # Streamlit + Plotly dashboard (4 tabs)
├── src/
│   ├── data.py              # ECB rates via Frankfurter API + CSV snapshot, re-basing
│   ├── risk.py              # log returns, rolling vol, correlation, VaR/ES, drawdown
│   ├── cost.py              # mid-market vs markup conversion-cost simulator
│   └── benchmark.py         # random-walk vs moving-average backtest
├── data/rates_snapshot.csv  # real ECB data (committed)
├── tests/test_risk.py       # pytest: analytics correctness
└── requirements.txt
```

## Methodology notes

- **Re-basing:** rates are stored EUR-based (ECB native) and divided on the fly to
  express any base/quote pair, so EUR is not privileged in the analysis.
- **Risk:** volatility is annualised with √252; VaR/ES are **historical**
  (empirical quantiles of daily log returns), reported as positive loss
  magnitudes; ES ≥ VaR by construction.
- **Honesty over hype:** the forecast tab is designed to show that a moving
  average does **not** beat a random walk out of sample — the correct, defensible
  conclusion for exchange rates.

---

*Data: European Central Bank via Frankfurter. Educational project — not investment advice.*
