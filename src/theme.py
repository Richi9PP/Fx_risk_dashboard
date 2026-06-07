"""
Visual theme for the FX Risk & Cost Dashboard — "The Spread".

A warm premium-dark fintech surface where colour carries meaning rather than
decoration: GOLD is the value you keep (the mid-market rate), CORAL is the cost
you lose (the provider's markup). Espresso-ink canvas, hairline borders, true
tabular figures. Revolut-grade polish with its own identity — no cyan-on-dark,
no gradient text, no decorative glow.

Two entry points:
  * ``inject_css()``  — global page styling (call once, right after set_page_config)
  * ``style_fig(fig)`` — apply the matching Plotly look to any figure
"""
from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

# --------------------------------------------------------------------------- #
# Palette — single source of truth, shared by CSS and Plotly.
# Hex values (so Plotly can use them) chosen to approximate a warm-tinted
# OKLCH ramp; the CSS layer uses oklch()/color-mix for surfaces and states.
# --------------------------------------------------------------------------- #
INK        = "#100f0c"   # deepest background — warm near-black (espresso ink)
SURFACE    = "#191712"   # card / panel
SURFACE_2  = "#231f17"   # raised panel
HAIRLINE   = "rgba(216, 196, 150, 0.14)"   # warm gold-tinted hairline
TEXT       = "#f2ede0"   # warm off-white (never pure white)
MUTED      = "#a89e86"   # warm muted

GOLD       = "#e0b15e"   # primary — the value you keep (mid-market)
GOLD_HI    = "#f0c878"   # brighter gold for hover / emphasis
CORAL      = "#e06a52"   # the cost you lose (markup / negative)
JADE       = "#5bbfa6"   # secondary signal — safe / positive
AMBER      = "#d98b4a"

# Back-compat aliases (app.py refers to these names)
ACCENT     = GOLD        # primary brand accent
ACCENT_2   = JADE        # secondary signal
MINT       = JADE        # positive (legacy name)

# Categorical sequence for multi-line charts — muted, cohesive, distinct.
COLORWAY = ["#e0b15e", "#5bbfa6", "#e06a52", "#8a9bd1",
            "#d98b4a", "#b58bb0", "#9fb872", "#6fb6c9"]

GRID = "rgba(216, 196, 150, 0.08)"


def inject_css() -> None:
    """Inject the global stylesheet. Call once after st.set_page_config()."""
    st.markdown(_CSS, unsafe_allow_html=True)


def style_fig(fig: go.Figure, *, height: int | None = None) -> go.Figure:
    """Apply the 'The Spread' look to a Plotly figure (in place) and return it."""
    fig.update_layout(
        template="plotly_dark",
        colorway=COLORWAY,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Hanken Grotesk, system-ui, sans-serif",
                  color=TEXT, size=13),
        # NOTE: do not set title_font here. Streamlit bundles an older Plotly.js
        # that renders a titled-but-textless figure as the literal "undefined".
        # These charts are titled via st.subheader, so we leave the title unset.
        title=dict(text=""),
        margin=dict(t=16, r=12, b=8, l=8),
        legend=dict(
            orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0,
            bgcolor="rgba(0,0,0,0)", font=dict(size=12, color=MUTED),
        ),
        hoverlabel=dict(
            bgcolor=SURFACE_2, bordercolor=HAIRLINE,
            font=dict(family="Geist Mono, monospace", size=12, color=TEXT),
        ),
        xaxis=dict(gridcolor=GRID, zerolinecolor=GRID, linecolor=HAIRLINE,
                   tickfont=dict(family="Geist Mono, monospace",
                                 size=11, color=MUTED)),
        yaxis=dict(gridcolor=GRID, zerolinecolor=GRID, linecolor=HAIRLINE,
                   tickfont=dict(family="Geist Mono, monospace",
                                 size=11, color=MUTED)),
    )
    if height is not None:
        fig.update_layout(height=height)
    return fig


# --------------------------------------------------------------------------- #
# The stylesheet
# --------------------------------------------------------------------------- #
_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,600;12..96,700;12..96,800&family=Hanken+Grotesk:wght@400;500;600;700&family=Geist+Mono:wght@400;500;600&display=swap');

:root {
  --ink: #100f0c;
  --surface: #191712;
  --surface-2: #231f17;
  --hairline: rgba(216, 196, 150, 0.14);
  --hairline-strong: rgba(216, 196, 150, 0.28);
  --text: #f2ede0;
  --muted: #a89e86;
  --gold: #e0b15e;
  --gold-hi: #f0c878;
  --coral: #e06a52;
  --jade: #5bbfa6;

  /* 4pt spacing scale, semantic names */
  --space-xs: 4px;  --space-sm: 8px;  --space-md: 12px;
  --space-lg: 16px; --space-xl: 24px; --space-2xl: 32px;

  --r-sm: 10px; --r-md: 14px; --r-lg: 18px;

  --ease-out: cubic-bezier(0.22, 1, 0.36, 1);   /* ease-out-quint */
}

/* ---------- Canvas: warm ink + one faint top warmth + fine grain ---------- */
.stApp {
  background:
    radial-gradient(1100px 540px at 18% -10%, rgba(224,177,94,0.07), transparent 62%),
    var(--ink);
  color: var(--text);
  font-family: 'Hanken Grotesk', system-ui, sans-serif;
  -webkit-font-smoothing: antialiased;
}
.stApp::before {
  content: "";
  position: fixed; inset: 0; pointer-events: none; z-index: 0; opacity: 0.028;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='140' height='140'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
}
.block-container { padding-top: 2.6rem; max-width: 1320px; position: relative; z-index: 1; }

/* ---------- Typography ---------- */
h1, h2, h3, h4 {
  font-family: 'Bricolage Grotesque', sans-serif !important;
  color: var(--text); letter-spacing: -0.02em;
}
h1 {
  font-weight: 800 !important; font-size: 2.5rem !important; line-height: 1.04;
  color: var(--text) !important;          /* solid — no gradient text */
}
/* short gold rule under the main page title — purposeful brand mark */
h1:first-of-type { position: relative; padding-bottom: 0.55rem; }
h1:first-of-type::after {
  content: ""; position: absolute; left: 2px; bottom: 0;
  width: 56px; height: 3px; border-radius: 3px; background: var(--gold);
}
h2 { font-weight: 700 !important; font-size: 1.55rem !important; }
h3 { font-weight: 600 !important; font-size: 1.2rem !important; }
[data-testid="stCaptionContainer"], .stCaption, small { color: var(--muted) !important; }
p, label, .stMarkdown { color: var(--text); }
.block-container p { max-width: 74ch; }

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, rgba(35,31,23,0.94), rgba(16,15,12,0.94));
  border-right: 1px solid var(--hairline);
  backdrop-filter: blur(12px);
}
[data-testid="stSidebar"] h1 {
  font-size: 1.3rem !important; color: var(--text); padding-bottom: 0;
}
[data-testid="stSidebar"] h1::after { display: none; }
[data-testid="stSidebar"] * { color: var(--text); }

/* ---------- Metric cards: warm tiles, gold capline ---------- */
[data-testid="stMetric"] {
  background: var(--surface);
  border: 1px solid var(--hairline);
  border-radius: var(--r-md);
  padding: 1.05rem 1.2rem 1.1rem;
  box-shadow: 0 1px 0 rgba(255,255,255,0.03) inset,
              0 18px 40px -30px rgba(0,0,0,0.9);
  position: relative; overflow: hidden;
  transition: transform .28s var(--ease-out), border-color .28s, box-shadow .28s;
  animation: rise .5s var(--ease-out) both;
}
[data-testid="stMetric"]::before {
  content: ""; position: absolute; top: 0; left: 0; right: 0; height: 2px;
  background: var(--gold); opacity: .55;
}
[data-testid="stMetric"]:hover {
  transform: translateY(-3px);
  border-color: var(--hairline-strong);
  box-shadow: 0 1px 0 rgba(255,255,255,0.05) inset,
              0 26px 50px -28px rgba(224,177,94,0.4);
}
[data-testid="stMetricLabel"] {
  color: var(--muted) !important;
  font-family: 'Geist Mono', monospace !important;
  font-size: 0.72rem !important; text-transform: uppercase; letter-spacing: 0.08em;
}
[data-testid="stMetricValue"] {
  font-family: 'Geist Mono', monospace !important;
  font-weight: 600 !important; font-size: 1.7rem !important; color: var(--text) !important;
  font-variant-numeric: tabular-nums; letter-spacing: -0.01em;
}
[data-testid="stMetricDelta"] {
  font-family: 'Geist Mono', monospace !important; font-weight: 500 !important;
  font-variant-numeric: tabular-nums;
}

/* ---------- Tabs: underline pills, gold highlight ---------- */
.stTabs [data-baseweb="tab-list"] {
  gap: 0.35rem; border-bottom: 1px solid var(--hairline); padding-bottom: 2px;
}
.stTabs [data-baseweb="tab"] {
  background: transparent; border: none; color: var(--muted);
  font-family: 'Bricolage Grotesque', sans-serif; font-weight: 600; font-size: 0.95rem;
  padding: 0.55rem 1rem; border-radius: 10px 10px 0 0;
  transition: color .2s, background .2s;
}
.stTabs [data-baseweb="tab"]:hover { color: var(--text); background: rgba(224,177,94,0.07); }
.stTabs [aria-selected="true"] { color: var(--text) !important; }
.stTabs [data-baseweb="tab-highlight"] {
  background: var(--gold) !important; height: 3px !important; border-radius: 3px;
}

/* ---------- Inputs / widgets ---------- */
[data-baseweb="select"] > div, .stNumberInput input, [data-baseweb="input"] {
  background: var(--surface) !important; border: 1px solid var(--hairline) !important;
  border-radius: var(--r-sm) !important; color: var(--text) !important;
}
[data-baseweb="select"] > div:focus-within,
.stNumberInput input:focus { border-color: var(--gold) !important; }
[data-baseweb="tag"] {
  background: rgba(224,177,94,0.16) !important; border-radius: 8px !important;
  color: var(--text) !important;
}
.stSlider [data-baseweb="slider"] [role="slider"] {
  box-shadow: 0 0 0 4px rgba(224,177,94,0.22);
}
.stSlider [data-baseweb="slider"] [data-testid="stTickBar"] ~ div div {
  background: var(--gold) !important;   /* filled track */
}

/* ---------- Dataframe ---------- */
[data-testid="stDataFrame"] {
  border: 1px solid var(--hairline); border-radius: var(--r-md); overflow: hidden;
  background: var(--surface);
}

/* ---------- Plotly chart frame ---------- */
[data-testid="stPlotlyChart"] {
  border: 1px solid var(--hairline); border-radius: var(--r-md);
  padding: 0.6rem 0.4rem 0.2rem; background: var(--surface);
  box-shadow: 0 18px 40px -34px rgba(0,0,0,0.9);
  animation: rise .55s var(--ease-out) both;
}

/* ---------- Alerts ---------- */
[data-testid="stAlert"] { border-radius: var(--r-sm); border: 1px solid var(--hairline); }

/* ---------- Dividers ---------- */
hr { border-color: var(--hairline) !important; }

/* ---------- Entrance motion ---------- */
@keyframes rise { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: none; } }
@media (prefers-reduced-motion: reduce) {
  [data-testid="stMetric"], [data-testid="stPlotlyChart"] { animation: none; }
  * { scroll-behavior: auto !important; }
}

/* Hide only the footer; keep the header + its controls fully interactive */
footer { visibility: hidden; }

/* Header must sit above the content layer so the sidebar toggle stays clickable */
[data-testid="stHeader"] {
  background: transparent;
  z-index: 999990 !important;
  pointer-events: none;          /* let clicks fall through the empty header bar */
}
[data-testid="stHeader"] * { pointer-events: auto; }   /* but its buttons stay clickable */

/* Sidebar expand / collapse controls — every name Streamlit has shipped. */
[data-testid="stSidebarCollapsedControl"],
[data-testid="collapsedControl"],
[data-testid="stExpandSidebarButton"],
[data-testid="stSidebarCollapseButton"],
[data-testid="baseButton-headerNoPadding"] {
  z-index: 999991 !important;
  visibility: visible !important;
  opacity: 1 !important;
  pointer-events: auto !important;
}
[data-testid="stExpandSidebarButton"],
[data-testid="baseButton-headerNoPadding"],
[data-testid="stSidebarCollapsedControl"] button,
[data-testid="collapsedControl"] button {
  background: var(--surface-2) !important;
  border: 1px solid var(--hairline) !important;
  color: var(--text) !important;
  border-radius: var(--r-sm) !important;
  box-shadow: 0 8px 22px -12px rgba(0,0,0,0.85);
}
[data-testid="stExpandSidebarButton"]:hover,
[data-testid="baseButton-headerNoPadding"]:hover,
[data-testid="stSidebarCollapsedControl"] button:hover,
[data-testid="collapsedControl"] button:hover {
  border-color: var(--hairline-strong) !important;
  background: rgba(224,177,94,0.16) !important;
}
</style>
"""
