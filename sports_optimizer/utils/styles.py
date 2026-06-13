"""
SGP Builder Pro — Design System
Premium fintech-style dark theme with #0a0e1a bg and #00ff88 accent.
"""

DARK_THEME_CSS = """
<style>
/* ── Base ──────────────────────────────────────────────── */
html, body, [class*="css"] {
    font-family: system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif !important;
}

.stApp { background-color: #0a0e1a; color: #f0f4ff; }

/* Hide default Streamlit header */
#MainMenu { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent; }
footer { visibility: hidden; }

/* ── Sidebar ────────────────────────────────────────────── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d1221 0%, #080c18 100%);
    border-right: 1px solid #1f2937;
}
[data-testid="stSidebar"] .stMarkdown p { color: #6b7280; font-size: 0.8rem; }

/* Sidebar nav links */
[data-testid="stSidebarNav"] a {
    color: #9ca3af !important;
    border-radius: 10px !important;
    padding: 8px 12px !important;
    margin: 1px 4px !important;
    transition: all 0.2s !important;
}
[data-testid="stSidebarNav"] a:hover {
    background: rgba(0,255,136,0.08) !important;
    color: #00ff88 !important;
}
[data-testid="stSidebarNav"] [aria-current="page"] {
    background: linear-gradient(90deg, rgba(0,255,136,0.12), transparent) !important;
    color: #00ff88 !important;
    border-left: 3px solid #00ff88 !important;
    font-weight: 600 !important;
}

/* ── Typography ────────────────────────────────────────── */
h1 { color: #f0f4ff !important; font-size: 2.2rem !important; font-weight: 800 !important; letter-spacing: -0.5px !important; }
h2 { color: #e2e8f0 !important; font-size: 1.4rem !important; font-weight: 700 !important; }
h3 { color: #94a3b8 !important; font-size: 1.1rem !important; font-weight: 500 !important; }

/* ── Metric cards ──────────────────────────────────────── */
[data-testid="stMetric"] {
    background: #111827;
    border: 1px solid #1f2937;
    border-radius: 16px;
    padding: 16px 20px;
    transition: border-color 0.2s;
}
[data-testid="stMetric"]:hover { border-color: rgba(0,255,136,0.3); }
[data-testid="stMetricValue"]  { color: #00ff88 !important; font-size: 1.9rem !important; font-weight: 700 !important; }
[data-testid="stMetricLabel"]  { color: #6b7280 !important; font-size: 0.85rem !important; }
[data-testid="stMetricDelta"]  { font-size: 0.85rem !important; }

/* ── DataFrames ────────────────────────────────────────── */
[data-testid="stDataFrame"] { border-radius: 12px; overflow: hidden; }
.dataframe { background-color: #111827 !important; color: #e2e8f0 !important; }
.dataframe thead tr th { background-color: #1f2937 !important; color: #00ff88 !important; border: 1px solid #374151 !important; }
.dataframe tbody tr td { border: 1px solid #1f2937 !important; }
.dataframe tbody tr:hover td { background-color: #1a2433 !important; }

/* ── Buttons ───────────────────────────────────────────── */
.stButton > button {
    background: linear-gradient(135deg, #00ff88, #00cc6a) !important;
    color: #0a0e1a !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
    font-size: 14px !important;
    padding: 10px 22px !important;
    transition: all 0.2s !important;
    box-shadow: 0 2px 8px rgba(0,255,136,0.2) !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 20px rgba(0,255,136,0.35) !important;
}
.stButton > button:active { transform: translateY(0) !important; }

/* ── Form inputs ────────────────────────────────────────── */
.stSelectbox > div > div,
.stTextInput > div > div > input,
.stNumberInput > div > div > input,
.stTextArea textarea {
    background-color: #111827 !important;
    color: #e2e8f0 !important;
    border: 1px solid #374151 !important;
    border-radius: 10px !important;
}
.stSelectbox > div > div:hover,
.stTextInput > div > div > input:focus,
.stNumberInput > div > div > input:focus {
    border-color: #00ff88 !important;
    box-shadow: 0 0 0 2px rgba(0,255,136,0.1) !important;
}

/* ── Tabs ──────────────────────────────────────────────── */
[data-baseweb="tab-list"] {
    background-color: #111827 !important;
    border-radius: 12px;
    padding: 4px;
    gap: 4px;
    border: 1px solid #1f2937;
}
[data-baseweb="tab"] {
    color: #6b7280 !important;
    border-radius: 8px !important;
    font-weight: 500;
    transition: all 0.2s !important;
}
[data-baseweb="tab"][aria-selected="true"] {
    background: linear-gradient(135deg, rgba(0,255,136,0.15), rgba(0,204,106,0.08)) !important;
    color: #00ff88 !important;
    border-bottom: none !important;
    font-weight: 700 !important;
}

/* ── Expander ──────────────────────────────────────────── */
[data-testid="stExpander"] {
    background: #111827 !important;
    border: 1px solid #1f2937 !important;
    border-radius: 12px !important;
}
[data-testid="stExpander"] summary { color: #e2e8f0 !important; }
[data-testid="stExpander"] summary:hover { color: #00ff88 !important; }

/* ── Progress bars ─────────────────────────────────────── */
.stProgress > div > div > div {
    background: linear-gradient(90deg, #00ff88, #00cc6a) !important;
    border-radius: 4px !important;
}

/* ── Sliders ───────────────────────────────────────────── */
[data-testid="stSlider"] > div > div > div { background: #00ff88 !important; }

/* ── Alerts ────────────────────────────────────────────── */
[data-testid="stAlert"] { border-radius: 12px !important; }

/* ── Spinner ───────────────────────────────────────────── */
.stSpinner > div { border-top-color: #00ff88 !important; }

/* ── Divider ───────────────────────────────────────────── */
hr { border-color: #1f2937 !important; }

/* ══════════════════════════════════════════════════════════
   CUSTOM COMPONENT CLASSES
══════════════════════════════════════════════════════════ */

/* ── Cards ─────────────────────────────────────────────── */
.sgp-card {
    background: #111827;
    border: 1px solid #1f2937;
    border-radius: 16px;
    padding: 22px;
    margin-bottom: 14px;
    transition: border-color 0.25s, transform 0.15s, box-shadow 0.25s;
}
.sgp-card:hover {
    border-color: rgba(0,255,136,0.25);
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(0,0,0,0.3);
}

.sgp-card-accent {
    background: linear-gradient(135deg, rgba(0,255,136,0.06), rgba(0,0,0,0));
    border: 1px solid rgba(0,255,136,0.25);
    border-radius: 16px;
    padding: 22px;
    margin-bottom: 14px;
}

.sgp-card-danger {
    background: linear-gradient(135deg, rgba(255,68,68,0.06), rgba(0,0,0,0));
    border: 1px solid rgba(255,68,68,0.25);
    border-radius: 16px;
    padding: 22px;
    margin-bottom: 14px;
}

/* ── Player Cards ──────────────────────────────────────── */
.player-card {
    background: #111827;
    border: 1px solid #1f2937;
    border-radius: 16px;
    padding: 18px;
    margin: 6px 0;
    position: relative;
    transition: border-color 0.25s, transform 0.15s, box-shadow 0.25s;
}
.player-card:hover {
    border-color: rgba(0,255,136,0.3);
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(0,0,0,0.3);
}
.player-card.selected {
    border-color: #00ff88;
    background: rgba(0,255,136,0.04);
    box-shadow: 0 0 0 1px rgba(0,255,136,0.2);
}

/* ── Stat Pills ────────────────────────────────────────── */
.stat-pill {
    display: inline-block;
    background: #1f2937;
    border-radius: 20px;
    padding: 4px 12px;
    font-size: 0.78rem;
    color: #6b7280;
    margin: 2px;
    font-weight: 500;
}
.green-pill  { background: rgba(0,255,136,0.12);  color: #00ff88; border: 1px solid rgba(0,255,136,0.25);  }
.yellow-pill { background: rgba(251,191,36,0.12); color: #fbbf24; border: 1px solid rgba(251,191,36,0.25); }
.red-pill    { background: rgba(255,68,68,0.12);  color: #ff4444; border: 1px solid rgba(255,68,68,0.25);  }
.teal-pill   { background: rgba(56,189,248,0.12); color: #38bdf8; border: 1px solid rgba(56,189,248,0.25); }
.purple-pill { background: rgba(167,139,250,0.12);color: #a78bfa; border: 1px solid rgba(167,139,250,0.25);}

/* ── Section Header ─────────────────────────────────────── */
.section-header {
    font-size: 1.1rem;
    font-weight: 700;
    color: #f0f4ff;
    border-left: 3px solid #00ff88;
    padding-left: 12px;
    margin: 24px 0 14px 0;
    letter-spacing: -0.2px;
}

/* ── Logo ───────────────────────────────────────────────── */
.logo-text {
    font-size: 1.6rem;
    font-weight: 900;
    background: linear-gradient(135deg, #00ff88, #00cc6a);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    letter-spacing: -1px;
}

/* ── Badges ─────────────────────────────────────────────── */
.badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.5px;
    text-transform: uppercase;
}
.badge-live   { background: rgba(255,68,68,0.15);  color: #ff4444; border: 1px solid rgba(255,68,68,0.4); }
.badge-hot    { background: rgba(251,146,60,0.15); color: #fb923c; border: 1px solid rgba(251,146,60,0.4); }
.badge-new    { background: rgba(0,255,136,0.15);  color: #00ff88; border: 1px solid rgba(0,255,136,0.4); }
.badge-value  { background: rgba(56,189,248,0.15); color: #38bdf8; border: 1px solid rgba(56,189,248,0.4); }

.badge-strong-pick {
    background: rgba(0,255,136,0.12); color: #00ff88;
    border: 1px solid rgba(0,255,136,0.35);
    padding: 3px 10px; border-radius: 20px; font-size: 11px; font-weight: 700;
    letter-spacing: 0.5px; text-transform: uppercase;
    white-space: nowrap;
}
.badge-risky-pick {
    background: rgba(251,191,36,0.12); color: #fbbf24;
    border: 1px solid rgba(251,191,36,0.35);
    padding: 3px 10px; border-radius: 20px; font-size: 11px; font-weight: 700;
    letter-spacing: 0.5px; text-transform: uppercase;
    white-space: nowrap;
}
.badge-avoid-pick {
    background: rgba(255,68,68,0.12); color: #ff4444;
    border: 1px solid rgba(255,68,68,0.35);
    padding: 3px 10px; border-radius: 20px; font-size: 11px; font-weight: 700;
    letter-spacing: 0.5px; text-transform: uppercase;
    white-space: nowrap;
}

/* ── Layout helpers ─────────────────────────────────────── */
.advisor-box {
    background: #111827;
    border: 1px solid #1f2937;
    border-radius: 16px;
    padding: 20px;
    margin: 8px 0;
}
.advisor-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 10px 14px;
    border-radius: 10px;
    margin-bottom: 8px;
    background: #0a0e1a;
    border: 1px solid #1f2937;
}
.rec-box {
    background: linear-gradient(135deg, rgba(0,255,136,0.08), rgba(0,204,106,0.03));
    border: 1px solid rgba(0,255,136,0.25);
    border-radius: 14px;
    padding: 16px 20px;
    margin-top: 12px;
}
.correlation-warning {
    background: rgba(251,191,36,0.08);
    border: 1px solid rgba(251,191,36,0.25);
    border-radius: 12px;
    padding: 12px 16px;
    margin: 6px 0;
    color: #fbbf24;
    font-size: 13px;
}
.parlay-leg {
    background: #0a0e1a;
    border: 1px solid #1f2937;
    border-radius: 10px;
    padding: 12px 16px;
    margin: 6px 0;
    display: flex;
    align-items: center;
    justify-content: space-between;
    transition: border-color 0.2s;
}
.parlay-leg:hover { border-color: #374151; }
.book-row-best {
    background: rgba(0,255,136,0.08);
    border: 1px solid rgba(0,255,136,0.25);
    border-radius: 10px;
    padding: 10px 16px;
    margin: 4px 0;
}
.sport-chip {
    display: inline-block;
    background: #1f2937;
    border: 1px solid #374151;
    border-radius: 20px;
    padding: 5px 14px;
    font-size: 13px;
    font-weight: 600;
    color: #6b7280;
    cursor: pointer;
    margin: 3px;
    transition: all 0.2s;
}
.sport-chip.active {
    background: rgba(0,255,136,0.12);
    border-color: #00ff88;
    color: #00ff88;
}

/* ── Alert banner ───────────────────────────────────────── */
.alert-banner {
    background: rgba(255,68,68,0.1);
    border: 1px solid rgba(255,68,68,0.35);
    border-radius: 12px;
    padding: 14px 18px;
    margin: 8px 0;
    color: #ff4444;
    font-weight: 600;
    animation: pulse 2s infinite;
}
@keyframes pulse {
    0%, 100% { border-color: rgba(255,68,68,0.35); }
    50% { border-color: rgba(255,68,68,0.7); }
}

/* ── Gradient header ────────────────────────────────────── */
.gradient-header {
    background: linear-gradient(135deg, #111827 0%, #0f1a2e 100%);
    border: 1px solid #1f2937;
    border-radius: 20px;
    padding: 32px;
    margin-bottom: 24px;
    position: relative;
    overflow: hidden;
}
.gradient-header::before {
    content: '';
    position: absolute;
    top: -50%;
    right: -20%;
    width: 60%;
    height: 200%;
    background: radial-gradient(ellipse, rgba(0,255,136,0.06) 0%, transparent 70%);
    pointer-events: none;
}

/* ── Ticker ─────────────────────────────────────────────── */
.ticker-bar {
    background: #111827;
    border: 1px solid #1f2937;
    border-radius: 10px;
    padding: 10px 16px;
    margin-bottom: 16px;
    display: flex;
    align-items: center;
    gap: 24px;
    overflow-x: auto;
    white-space: nowrap;
}

/* ── Affiliate buttons ─────────────────────────────────── */
.aff-btn {
    display: inline-block;
    background: linear-gradient(135deg, #00ff88, #00cc6a);
    color: #0a0e1a !important;
    padding: 8px 18px;
    border-radius: 8px;
    font-weight: 700;
    font-size: 13px;
    text-decoration: none !important;
    cursor: pointer;
    transition: all 0.2s;
    border: none;
}
.aff-btn:hover { opacity: 0.9; transform: translateY(-1px); }

/* ── Mobile responsive ──────────────────────────────────── */
@media (max-width: 768px) {
    .sgp-card { padding: 14px; border-radius: 12px; }
    .player-card { padding: 12px; }
    .gradient-header { padding: 20px; }
    h1 { font-size: 1.6rem !important; }
}

/* ── Scrollbar ──────────────────────────────────────────── */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: #0a0e1a; }
::-webkit-scrollbar-thumb { background: #374151; border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: #4b5563; }
</style>
"""


def apply_dark_theme():
    import streamlit as st
    st.markdown(DARK_THEME_CSS, unsafe_allow_html=True)


def metric_card(label: str, value: str, delta: str = "", color: str = "#00ff88") -> str:
    delta_html = f'<p style="color:#6b7280;font-size:0.8rem;margin:4px 0 0 0;">{delta}</p>' if delta else ""
    return f"""
    <div class="sgp-card" style="text-align:center;">
        <p style="color:#6b7280;font-size:0.82rem;margin:0 0 6px 0;text-transform:uppercase;letter-spacing:1px;">{label}</p>
        <p style="color:{color};font-size:2rem;font-weight:700;margin:0;">{value}</p>
        {delta_html}
    </div>
    """


def section_header(title: str, subtitle: str = "") -> None:
    import streamlit as st
    sub = f'<p style="color:#6b7280;font-size:0.85rem;margin:2px 0 0 0;">{subtitle}</p>' if subtitle else ""
    st.markdown(f'<div class="section-header">{title}{sub}</div>', unsafe_allow_html=True)


def confidence_badge(rate: float) -> str:
    if rate >= 0.7:
        return f'<span class="stat-pill green-pill">✅ {rate*100:.0f}% hit rate</span>'
    elif rate >= 0.5:
        return f'<span class="stat-pill yellow-pill">⚠️ {rate*100:.0f}% hit rate</span>'
    else:
        return f'<span class="stat-pill red-pill">❌ {rate*100:.0f}% hit rate</span>'
