"""
Page 5: Live Odds Tracker
Auto-refresh every 30 seconds. Shows line movement and sharp money alerts.
"""
import streamlit as st
import sys, os, random, time
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from utils.styles import apply_dark_theme
from utils.database import init_database
from utils.ev_calculator import american_to_decimal

st.set_page_config(page_title="Live Odds · SGP Builder Pro", page_icon="📡", layout="wide")
apply_dark_theme()
init_database()

# ── Mock live games ─────────────────────────────────────────────────────────────
LIVE_GAMES = [
    {
        "id": "nba_lal_bos", "sport": "🏀 NBA", "status": "LIVE",
        "home": "LA Lakers", "away": "Boston Celtics",
        "home_score": 87, "away_score": 92, "period": "Q4", "time_left": "4:23",
        "markets": [
            {"name": "Moneyline (Lakers)", "type": "moneyline",
             "open": {"DraftKings": -110, "FanDuel": -108, "BetMGM": -112, "Caesars": -115, "bet365": -110}},
            {"name": "Spread Lakers -2.5", "type": "spread",
             "open": {"DraftKings": -110, "FanDuel": -110, "BetMGM": -108, "Caesars": -112, "bet365": -110}},
            {"name": "LeBron James 20+ Pts", "type": "player_prop",
             "open": {"DraftKings": -120, "FanDuel": -115, "BetMGM": -118, "Caesars": -120, "bet365": -122}},
            {"name": "Anthony Davis 10+ Reb", "type": "player_prop",
             "open": {"DraftKings": -130, "FanDuel": -125, "BetMGM": -128, "Caesars": -132, "bet365": -130}},
        ],
    },
    {
        "id": "nba_gsw_den", "sport": "🏀 NBA", "status": "LIVE",
        "home": "Golden State Warriors", "away": "Denver Nuggets",
        "home_score": 64, "away_score": 71, "period": "Q3", "time_left": "7:42",
        "markets": [
            {"name": "Moneyline (Warriors)", "type": "moneyline",
             "open": {"DraftKings": +105, "FanDuel": +108, "BetMGM": +100, "Caesars": +102, "bet365": +106}},
            {"name": "Stephen Curry 25+ Pts", "type": "player_prop",
             "open": {"DraftKings": -105, "FanDuel": -110, "BetMGM": -108, "Caesars": -112, "bet365": -105}},
            {"name": "Nikola Jokic 12+ Reb", "type": "player_prop",
             "open": {"DraftKings": -140, "FanDuel": -138, "BetMGM": -135, "Caesars": -142, "bet365": -140}},
        ],
    },
    {
        "id": "soccer_mci_ars", "sport": "⚽ Soccer", "status": "LIVE",
        "home": "Man City", "away": "Arsenal",
        "home_score": 1, "away_score": 1, "period": "68'", "time_left": "22 min",
        "markets": [
            {"name": "Moneyline (Man City)", "type": "moneyline",
             "open": {"DraftKings": +115, "FanDuel": +112, "BetMGM": +118, "Caesars": +110, "bet365": +115}},
            {"name": "Haaland Anytime Scorer", "type": "player_prop",
             "open": {"DraftKings": -140, "FanDuel": -145, "BetMGM": -138, "Caesars": -142, "bet365": -140}},
        ],
    },
    {
        "id": "nba_bkn_mia", "sport": "🏀 NBA", "status": "UPCOMING",
        "home": "Brooklyn Nets", "away": "Miami Heat",
        "home_score": 0, "away_score": 0, "period": "Pre", "time_left": "7:00 PM",
        "markets": [
            {"name": "Moneyline (Heat)", "type": "moneyline",
             "open": {"DraftKings": -165, "FanDuel": -162, "BetMGM": -168, "Caesars": -170, "bet365": -165}},
            {"name": "Jimmy Butler 20+ Pts", "type": "player_prop",
             "open": {"DraftKings": +115, "FanDuel": +112, "BetMGM": +118, "Caesars": +115, "bet365": +110}},
        ],
    },
    {
        "id": "cricket_ind_aus", "sport": "🏏 Cricket", "status": "LIVE",
        "home": "India", "away": "Australia",
        "home_score": 187, "away_score": 162, "period": "38th Over", "time_left": "12 overs",
        "markets": [
            {"name": "Match Winner (India)", "type": "moneyline",
             "open": {"DraftKings": -130, "FanDuel": -125, "BetMGM": -128, "Caesars": -135, "bet365": -130}},
            {"name": "Kohli 50+ Runs", "type": "player_prop",
             "open": {"DraftKings": +140, "FanDuel": +145, "BetMGM": +135, "Caesars": +138, "bet365": +142}},
        ],
    },
]

SPORT_ICONS = {"🏀 NBA": "🏀", "⚽ Soccer": "⚽", "🏏 Cricket": "🏏", "🎾 Tennis": "🎾"}


def simulate_odds(game_id: str, book: str, market: str, open_odds: int) -> int:
    t_window = int(time.time()) // 300
    random.seed(hash(f"{game_id}_{book}_{market}") % 99999 + t_window)
    moves = [-15, -10, -10, -5, -5, 0, 0, 0, 0, 5, 5, 10, 15, 20]
    return open_odds + random.choice(moves)


def movement_html(current: int, open_odds: int) -> str:
    diff = current - open_odds
    if abs(diff) < 3:
        return '<span style="color:#6b7280;font-size:11px;">— flat</span>'
    elif diff > 0:
        return f'<span style="color:#00ff88;font-size:11px;">▲ +{diff}</span>'
    else:
        return f'<span style="color:#ff4444;font-size:11px;">▼ {diff}</span>'


def fmt_o(o: int) -> str:
    return f"+{o}" if o > 0 else str(o)


# ── Sidebar ─────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="logo-text">SGP Builder Pro</div>', unsafe_allow_html=True)
    st.divider()
    st.page_link("app.py",                       label="🏠  Home")
    st.page_link("pages/1_My_Dashboard.py",      label="📊  My Dashboard")
    st.page_link("pages/2_Parlay_Optimizer.py",  label="🔗  Parlay Optimizer")
    st.page_link("pages/3_Smart_Picks.py",       label="⚡  Smart Picks")
    st.page_link("pages/4_Bet_Tracker.py",       label="📈  Bet Tracker")
    st.page_link("pages/5_Live_Odds.py",         label="📡  Live Odds")
    st.page_link("pages/6_Arbitrage_Finder.py",  label="🎯  Arbitrage")
    st.page_link("pages/7_Live_Game_Tracker.py", label="🎮  Live Games")
    st.page_link("pages/8_Price_Alerts.py",      label="🔔  Price Alerts")
    st.page_link("pages/9_Cricket_Deep_Dive.py", label="🏏  Cricket")
    st.page_link("pages/10_Soccer_Deep_Dive.py", label="⚽  Soccer")
    st.page_link("pages/11_Budget_Optimizer.py", label="💰  Budget Optimizer")
    st.page_link("pages/12_Settings.py",         label="⚙️  Settings")
    st.divider()
    auto_refresh   = st.toggle("Auto-refresh (30s)", value=True)
    sport_filter   = st.selectbox("Filter Sport",   ["All", "🏀 NBA", "⚽ Soccer", "🏏 Cricket"])
    market_filter  = st.selectbox("Market Type",    ["All", "moneyline", "spread", "player_prop"])
    status_filter  = st.selectbox("Status",         ["All", "LIVE", "UPCOMING"])

# ── Header ──────────────────────────────────────────────────────────────────────
now_str = datetime.now().strftime("%H:%M:%S")
st.markdown(f"""
<div class="gradient-header" style="display:flex;align-items:center;justify-content:space-between;">
  <div>
    <div style="font-size:2rem;font-weight:800;color:#f0f4ff;">📡 Live Odds Tracker</div>
    <div style="color:#6b7280;font-size:14px;margin-top:4px;">
      Real-time line movement · Sharp money alerts · Last updated {now_str}
    </div>
  </div>
  <span class="badge badge-live" style="font-size:14px;padding:6px 16px;">● LIVE</span>
</div>
""", unsafe_allow_html=True)

# ── Pre-scan for sharp moves ─────────────────────────────────────────────────────
sharp_alerts = []
for game in LIVE_GAMES:
    if sport_filter  != "All" and game["sport"]   != sport_filter:  continue
    if status_filter != "All" and game["status"]  != status_filter: continue
    for mkt in game["markets"]:
        if market_filter != "All" and mkt["type"] != market_filter: continue
        for book, open_o in mkt["open"].items():
            curr_o = simulate_odds(game["id"], book, mkt["name"], open_o)
            if abs(curr_o - open_o) >= 10:
                sharp_alerts.append(f"{mkt['name']} on {book} ({fmt_o(open_o)} → {fmt_o(curr_o)})")

if sharp_alerts:
    examples = " · ".join(sharp_alerts[:3])
    st.markdown(f"""
    <div style="background:rgba(210,153,34,0.12);border:1px solid rgba(210,153,34,0.4);
                border-radius:12px;padding:14px 18px;margin-bottom:16px;
                display:flex;align-items:center;gap:12px;">
      <div style="font-size:1.5rem;">🦈</div>
      <div>
        <div style="font-weight:700;color:#d29922;font-size:14px;">
          Sharp Money Alert — {len(sharp_alerts)} significant line movement{"s" if len(sharp_alerts)>1 else ""} detected
        </div>
        <div style="font-size:12px;color:#6b7280;margin-top:3px;">{examples}</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

# ── Summary metrics ──────────────────────────────────────────────────────────────
live_count     = sum(1 for g in LIVE_GAMES if g["status"] == "LIVE")
upcoming_count = sum(1 for g in LIVE_GAMES if g["status"] == "UPCOMING")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Live Games",     live_count)
m2.metric("Upcoming",       upcoming_count)
m3.metric("Sharp Moves",    len(sharp_alerts))
m4.metric("Books Tracked",  5)
st.divider()

# ── Game cards ──────────────────────────────────────────────────────────────────
shown = 0
for game in LIVE_GAMES:
    if sport_filter  != "All" and game["sport"]  != sport_filter:  continue
    if status_filter != "All" and game["status"] != status_filter: continue
    shown += 1

    is_live = game["status"] == "LIVE"
    score_str = f"{game['home_score']} — {game['away_score']}" if is_live else "vs"
    label_str = f"{game['sport']} · {game['away']} {score_str} {game['home']}"

    with st.expander(label_str, expanded=is_live):
        status_badge = (
            f'<span class="badge badge-live">● LIVE · {game["period"]} {game["time_left"]}</span>'
            if is_live else
            f'<span class="badge badge-new">⏰ {game["time_left"]}</span>'
        )
        st.markdown(f"""
        <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:14px;">
          <div style="font-size:1.1rem;font-weight:700;color:#f0f4ff;">{game['away']} vs {game['home']}</div>
          {status_badge}
        </div>
        """, unsafe_allow_html=True)

        for mkt in game["markets"]:
            if market_filter != "All" and mkt["type"] != market_filter:
                continue

            book_odds = {
                book: {"current": simulate_odds(game["id"], book, mkt["name"], open_o), "open": open_o}
                for book, open_o in mkt["open"].items()
            }
            best_book  = max(book_odds, key=lambda b: book_odds[b]["current"])
            worst_book = min(book_odds, key=lambda b: book_odds[b]["current"])

            extra_profit = round(
                (american_to_decimal(book_odds[best_book]["current"])
                 - american_to_decimal(book_odds[worst_book]["current"])) * 100, 2
            )

            type_badge = {
                "moneyline":   '<span class="stat-pill teal-pill">Moneyline</span>',
                "spread":      '<span class="stat-pill green-pill">Spread</span>',
                "player_prop": '<span class="stat-pill yellow-pill">Prop</span>',
            }.get(mkt["type"], "")

            sharp_books = [b for b, o in book_odds.items() if abs(o["current"] - o["open"]) >= 10]
            sharp_html = (
                f'<span style="color:#d29922;font-size:11px;font-weight:600;">'
                f'🦈 Sharp: {", ".join(sharp_books)}</span>'
                if sharp_books else ""
            )

            st.markdown(f"""
            <div style="background:#0a0e1a;border:1px solid #1f2937;border-radius:12px;
                        padding:14px 16px;margin-bottom:10px;">
              <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:12px;">
                <div style="font-size:13px;font-weight:700;color:#f0f4ff;">{mkt['name']}</div>
                <div style="display:flex;gap:6px;align-items:center;">{type_badge}&nbsp;{sharp_html}</div>
              </div>
            """, unsafe_allow_html=True)

            for book, odds in book_odds.items():
                is_best  = book == best_book
                bg       = "rgba(63,185,80,0.08)"  if is_best else "transparent"
                border   = "rgba(63,185,80,0.25)"  if is_best else "#1f2937"
                name_col = "#00ff88"  if is_best else "#f0f4ff"
                tag      = " ✓ BEST" if is_best else ""
                curr_col = (
                    "#00ff88" if odds["current"] > odds["open"]
                    else "#ff4444" if odds["current"] < odds["open"]
                    else "#f0f4ff"
                )
                st.markdown(f"""
                <div style="background:{bg};border:1px solid {border};border-radius:8px;
                            padding:8px 12px;margin:3px 0;
                            display:grid;grid-template-columns:130px 90px 90px auto;
                            align-items:center;gap:8px;">
                  <div style="font-weight:{'700' if is_best else '500'};
                              color:{name_col};font-size:13px;">{book}{tag}</div>
                  <div style="font-size:14px;font-weight:700;color:{curr_col};">{fmt_o(odds['current'])}</div>
                  <div style="font-size:11px;color:#6b7280;">Open: {fmt_o(odds['open'])}</div>
                  <div>{movement_html(odds['current'], odds['open'])}</div>
                </div>
                """, unsafe_allow_html=True)

            if extra_profit > 0:
                st.markdown(
                    f'<div style="font-size:12px;color:#00ff88;text-align:right;margin-top:4px;padding:0 4px;">'
                    f'Best book pays ${extra_profit:.2f} more per $100 than worst</div>',
                    unsafe_allow_html=True,
                )
            st.markdown("</div>", unsafe_allow_html=True)

if shown == 0:
    st.info("No games match the selected filters.")

# ── Auto-refresh countdown ───────────────────────────────────────────────────────
if auto_refresh:
    ph = st.empty()
    for i in range(30, 0, -1):
        ph.markdown(
            f'<div style="text-align:center;padding:8px;color:#6b7280;font-size:12px;">'
            f'🔄 Auto-refreshing in {i}s…</div>',
            unsafe_allow_html=True,
        )
        time.sleep(1)
    ph.empty()
    st.rerun()
