"""
SGP Builder Pro — Home Page
"""
import streamlit as st
import sys, os
from datetime import datetime
sys.path.insert(0, os.path.dirname(__file__))

from utils.styles import apply_dark_theme
from utils.database import init_database, get_portfolio_summary
from utils.nba_stats import get_todays_matchups, get_top_picks_today
from utils.charts import plotly_mini_gauge

st.set_page_config(
    page_title="SGP Builder Pro ⚡",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_dark_theme()
init_database()

# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="logo-text">SGP Builder Pro</div>', unsafe_allow_html=True)
    st.markdown('<p style="color:#6b7280;font-size:12px;margin-top:-4px;">Your premium betting advisor ⚡</p>', unsafe_allow_html=True)
    st.divider()
    try:
        port = get_portfolio_summary()
        c1, c2 = st.columns(2)
        c1.metric("Bankroll", f"${port['bankroll']:,.0f}")
        c2.metric("ROI", f"{port['roi']:+.1f}%")
        c1.metric("Win Rate", f"{port['win_rate']:.1f}%")
        c2.metric("Profit", f"${port['total_profit']:+,.0f}")
    except Exception:
        pass
    st.divider()
    st.page_link("app.py", label="🏠  Home", icon=None)
    st.page_link("pages/1_My_Dashboard.py",      label="📊  My Dashboard")
    st.page_link("pages/2_Parlay_Optimizer.py",  label="🔗  Parlay Optimizer")
    st.page_link("pages/3_Smart_Picks.py",       label="⚡  Smart Picks")
    st.page_link("pages/4_Bet_Tracker.py",       label="📈  Bet Tracker")
    st.page_link("pages/5_Live_Odds.py",         label="📡  Live Odds")
    st.page_link("pages/6_Arbitrage_Finder.py",  label="🎯  Arbitrage Finder")
    st.page_link("pages/7_Live_Game_Tracker.py", label="🎮  Live Games")
    st.page_link("pages/8_Price_Alerts.py",      label="🔔  Price Alerts")
    st.page_link("pages/9_Cricket_Deep_Dive.py", label="🏏  Cricket Deep Dive")
    st.page_link("pages/10_Soccer_Deep_Dive.py", label="⚽  Soccer Deep Dive")
    st.page_link("pages/11_Budget_Optimizer.py", label="💰  Budget Optimizer")
    st.page_link("pages/12_Settings.py",         label="⚙️  Settings")
    st.divider()
    st.caption("v3.0 · SGP Builder Pro · Bet Responsibly")

# ── Day greeting + hero ───────────────────────────────────────────────────────
now = datetime.now()
hour = now.hour
greeting = "Good Morning" if hour < 12 else "Good Afternoon" if hour < 18 else "Good Evening"
day_str = now.strftime("%A, %B %d")

st.markdown(f"""
<div class="gradient-header">
  <div style="font-size:13px;color:#6b7280;font-weight:600;letter-spacing:1px;text-transform:uppercase;margin-bottom:6px;">
    {day_str}
  </div>
  <div style="font-size:2.8rem;font-weight:900;letter-spacing:-1.5px;line-height:1.1;margin-bottom:8px;">
    <span style="background:linear-gradient(135deg,#00ff88,#00cc6a);-webkit-background-clip:text;-webkit-text-fill-color:transparent;">
      {greeting}
    </span>
  </div>
  <div style="font-size:1rem;color:#6b7280;max-width:500px;">
    Enter your budget → get AI-ranked picks, Kelly sizing & live odds across all sportsbooks
  </div>
</div>
""", unsafe_allow_html=True)

# ── Budget + quick nav ────────────────────────────────────────────────────────
b1, b2, b3, b4 = st.columns([2, 1, 1, 1])
with b1:
    budget = st.slider("💰 Today's Budget", min_value=10, max_value=10000, value=100, step=10,
                       key="home_budget", format="$%d")
with b2:
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("📊 Dashboard", use_container_width=True, type="primary"):
        st.switch_page("pages/1_My_Dashboard.py")
with b3:
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("⚡ Smart Picks", use_container_width=True):
        st.switch_page("pages/3_Smart_Picks.py")
with b4:
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("💰 Budget Optimizer", use_container_width=True):
        st.switch_page("pages/11_Budget_Optimizer.py")

st.divider()

# ── Live game ticker ──────────────────────────────────────────────────────────
st.markdown('<div class="section-header">🔴 Live · Today\'s Games</div>', unsafe_allow_html=True)

try:
    games = get_todays_matchups()
except Exception:
    games = []

if games:
    gcols = st.columns(min(len(games), 3))
    for i, g in enumerate(games[:3]):
        home_ml = g.get("home_ml", -110)
        away_ml = g.get("away_ml", +100)
        total   = g.get("total", 220.5)
        tv      = g.get("tv", "ESPN")
        gtime   = g.get("time", "TBD")
        fmt_ml  = lambda ml: f"+{int(ml)}" if ml > 0 else str(int(ml))
        with gcols[i % len(gcols)]:
            st.markdown(f"""
            <div class="sgp-card" style="text-align:center;padding:16px;">
              <div style="display:flex;justify-content:space-between;margin-bottom:10px;align-items:center;">
                <span style="font-size:11px;color:#6b7280;">{gtime} · {tv}</span>
                <span class="badge badge-live" style="font-size:10px;">NBA</span>
              </div>
              <div style="display:flex;align-items:center;gap:8px;justify-content:center;">
                <div style="flex:1;text-align:right;">
                  <div style="font-size:14px;font-weight:700;color:#f0f4ff;">{g['home']}</div>
                  <div style="font-size:15px;font-weight:800;color:#00ff88;margin-top:4px;">{fmt_ml(home_ml)}</div>
                </div>
                <div style="background:#1f2937;padding:4px 10px;border-radius:20px;font-size:11px;color:#6b7280;">vs</div>
                <div style="flex:1;text-align:left;">
                  <div style="font-size:14px;font-weight:700;color:#f0f4ff;">{g['away']}</div>
                  <div style="font-size:15px;font-weight:800;color:#38bdf8;margin-top:4px;">{fmt_ml(away_ml)}</div>
                </div>
              </div>
              <div style="margin-top:8px;font-size:11px;color:#6b7280;">O/U {total}</div>
            </div>
            """, unsafe_allow_html=True)

st.divider()

# ── Top 3 picks today ─────────────────────────────────────────────────────────
st.markdown('<div class="section-header">🔥 Top 3 Picks Today</div>', unsafe_allow_html=True)

try:
    top_picks = get_top_picks_today(3)
except Exception:
    top_picks = []

if top_picks:
    pick_cols = st.columns(3)
    for i, pick in enumerate(top_picks):
        pct = pick["confidence"]
        color = "#00ff88" if pct >= 65 else "#fbbf24" if pct >= 45 else "#ff4444"
        badge_cls = "badge-strong-pick" if pct >= 65 else "badge-risky-pick" if pct >= 45 else "badge-avoid-pick"
        badge_txt = "STRONG PICK" if pct >= 65 else "RISKY" if pct >= 45 else "AVOID"
        fire = " 🔥" if pct >= 75 else ""
        with pick_cols[i]:
            st.markdown(f"""
            <div class="sgp-card" style="text-align:center;padding:18px;">
              <div style="font-size:11px;color:#6b7280;font-weight:700;letter-spacing:1px;margin-bottom:8px;">#{i+1} PICK{fire}</div>
              <div style="font-size:15px;font-weight:700;color:#f0f4ff;margin-bottom:2px;">{pick['name']}</div>
              <div style="font-size:11px;color:#6b7280;margin-bottom:10px;">{pick['team']} · {pick['prop']}</div>
            </div>
            """, unsafe_allow_html=True)
            st.plotly_chart(
                plotly_mini_gauge(pct, 100),
                use_container_width=False,
                config={"displayModeBar": False, "staticPlot": True},
                key=f"home_g_{i}",
            )
            st.markdown(f'<div style="text-align:center;margin-top:-10px;"><span class="{badge_cls}">{badge_txt}</span></div>', unsafe_allow_html=True)

st.divider()

# ── Quick stats strip ─────────────────────────────────────────────────────────
try:
    port = get_portfolio_summary()
    s1, s2, s3, s4 = st.columns(4)
    s1.metric("Your Win Rate", f"{port['win_rate']:.1f}%", delta="+2.3% this month")
    s2.metric("Total Profit", f"${port['total_profit']:+,.0f}", delta=f"{port['roi']:+.1f}% ROI")
    s3.metric("Total Bets", str(port['total_bets']), delta="Tracked bets")
    s4.metric("Current Bankroll", f"${port['bankroll']:,.0f}", delta="Available balance")
except Exception:
    pass

st.divider()

# ── Nav cards grid ─────────────────────────────────────────────────────────────
st.markdown('<div class="section-header">All Features</div>', unsafe_allow_html=True)

nav_cards = [
    ("📊", "My Dashboard", "Enter budget → player cards + Kelly-sized bets", "START HERE", "green-pill", "pages/1_My_Dashboard.py"),
    ("🔗", "Parlay Optimizer", "Build parlays · correlation warnings · EV analysis", "EV Analysis", "teal-pill", "pages/2_Parlay_Optimizer.py"),
    ("⚡", "Smart Picks", "AI-ranked best bets across all sports today", "All Sports", "yellow-pill", "pages/3_Smart_Picks.py"),
    ("📈", "Bet Tracker", "Log bets · ROI charts · win rate by sport", "Analytics", "purple-pill", "pages/4_Bet_Tracker.py"),
    ("📡", "Live Odds", "Real-time lines · sharp money alerts · auto-refresh", "● LIVE", "red-pill", "pages/5_Live_Odds.py"),
    ("🎯", "Arbitrage Finder", "Guaranteed profit · cross-book value detection", "Risk-Free", "green-pill", "pages/6_Arbitrage_Finder.py"),
    ("🎮", "Live Game Tracker", "Scores · live projections · real-time alerts", "In-Game", "teal-pill", "pages/7_Live_Game_Tracker.py"),
    ("🔔", "Price Alerts", "Set line targets · get notified when odds hit target", "Alerts", "yellow-pill", "pages/8_Price_Alerts.py"),
    ("🏏", "Cricket Deep Dive", "IPL/T20 analysis · pitch reports · fantasy points", "IPL 2026", "purple-pill", "pages/9_Cricket_Deep_Dive.py"),
    ("⚽", "Soccer Deep Dive", "xG predictions · BTTS · anytime scorer props", "EPL 25/26", "teal-pill", "pages/10_Soccer_Deep_Dive.py"),
    ("💰", "Budget Optimizer", "3 strategies: Safe / Balanced / Aggressive", "Kelly Calc", "green-pill", "pages/11_Budget_Optimizer.py"),
    ("⚙️", "Settings", "API keys · preferred books · timezone · preferences", "Config", "purple-pill", "pages/12_Settings.py"),
]

rows = [nav_cards[i:i+4] for i in range(0, len(nav_cards), 4)]
for row in rows:
    cols = st.columns(4)
    for j, (icon, title, desc, pill_txt, pill_cls, page) in enumerate(row):
        with cols[j]:
            st.markdown(f"""
            <div class="sgp-card" style="text-align:center;min-height:155px;cursor:pointer;">
                <div style="font-size:2.2rem;margin-bottom:8px;">{icon}</div>
                <div style="font-size:1rem;font-weight:700;color:#f0f4ff;margin-bottom:4px;">{title}</div>
                <div style="font-size:0.78rem;color:#6b7280;margin-bottom:10px;line-height:1.4;">{desc}</div>
                <span class="stat-pill {pill_cls}">{pill_txt}</span>
            </div>
            """, unsafe_allow_html=True)

# ── Sports strip ──────────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
st.markdown("""
<div style="text-align:center;padding:16px;background:#111827;border-radius:16px;border:1px solid #1f2937;">
  <span style="color:#6b7280;font-size:11px;font-weight:700;letter-spacing:1.5px;text-transform:uppercase;">Supported Sports</span><br><br>
  <span style="font-size:22px;margin:0 8px;">🏀</span>
  <span style="font-size:22px;margin:0 8px;">🏏</span>
  <span style="font-size:22px;margin:0 8px;">⚽</span>
  <span style="font-size:22px;margin:0 8px;">🏈</span>
  <span style="font-size:22px;margin:0 8px;">🎾</span>
  <span style="font-size:22px;margin:0 8px;">🏎️</span>
  <span style="font-size:22px;margin:0 8px;">⛳</span>
  <span style="font-size:22px;margin:0 8px;">🥊</span>
  <span style="font-size:22px;margin:0 8px;">🏒</span>
  <span style="font-size:22px;margin:0 8px;">🤼</span>
</div>
""", unsafe_allow_html=True)

st.markdown('<p style="text-align:center;color:#6b7280;font-size:11px;margin-top:20px;">Bet responsibly · 18+ only · Past performance does not guarantee future results</p>', unsafe_allow_html=True)
