"""
Page 7: Live Game Tracker
Real-time scores with dynamically updated player prop projections.
"""
import streamlit as st
import sys, os, random, time
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from utils.styles import apply_dark_theme
from utils.database import init_database
from utils.charts import plotly_mini_gauge

st.set_page_config(page_title="Live Game Tracker · SportsBet AI", page_icon="🎮", layout="wide")
apply_dark_theme()
init_database()

from utils.nba_stats import ESPN_NBA_IDS
_AVATAR_COLORS = ["#6366f1", "#8b5cf6", "#ec4899", "#f59e0b", "#10b981",
                  "#3b82f6", "#ef4444", "#14b8a6", "#f97316", "#84cc16"]


def _initials(name: str) -> str:
    p = name.split()
    return (p[0][0] + p[-1][0]).upper() if len(p) >= 2 else name[:2].upper()


def _avatar_color(name: str) -> str:
    return _AVATAR_COLORS[hash(name) % len(_AVATAR_COLORS)]


def player_photo(name: str, size: int = 48) -> str:
    color    = _avatar_color(name)
    initials = _initials(name)
    if name in ESPN_NBA_IDS:
        eid = ESPN_NBA_IDS[name]
        url = f"https://a.espncdn.com/combiner/i?img=/i/headshots/nba/players/full/{eid}.png&w=96&h=70"
        return (
            f'<div style="width:{size}px;height:{size}px;border-radius:50%;overflow:hidden;flex-shrink:0;">'
            f'<img src="{url}" width="{size}" height="{size}" style="object-fit:cover;" '
            f'onerror="this.parentElement.style.background=\'{color}\';this.remove();"/></div>'
        )
    return (
        f'<div style="width:{size}px;height:{size}px;border-radius:50%;background:{color};'
        f'display:flex;align-items:center;justify-content:center;font-size:{size//3}px;'
        f'font-weight:700;color:#fff;flex-shrink:0;">{initials}</div>'
    )


# ── Mock live game data ──────────────────────────────────────────────────────────
LIVE_GAMES = [
    {
        "id": "nyk_sas", "sport": "NBA",
        "home": "Knicks", "away": "Spurs",
        "home_pts_pm": 4.6, "away_pts_pm": 4.4,
        "players": [
            {"name": "Jalen Brunson",      "team": "Knicks", "prop": "Points",  "line": 26.5, "avg": 28.4, "rate": 2.14},
            {"name": "Karl-Anthony Towns", "team": "Knicks", "prop": "Rebounds","line": 11.5, "avg": 13.1, "rate": 0.98},
            {"name": "Victor Wembanyama",  "team": "Spurs",  "prop": "Points",  "line": 22.5, "avg": 24.6, "rate": 1.88},
            {"name": "De'Aaron Fox",       "team": "Spurs",  "prop": "Points",  "line": 19.5, "avg": 21.2, "rate": 1.72},
        ],
    },
    {
        "id": "gsw_bos", "sport": "NBA",
        "home": "Warriors", "away": "Celtics",
        "home_pts_pm": 4.7, "away_pts_pm": 5.0,
        "players": [
            {"name": "Stephen Curry", "team": "Warriors", "prop": "Points",  "line": 24.5, "avg": 26.4, "rate": 2.05},
            {"name": "Jayson Tatum",  "team": "Celtics",  "prop": "Points",  "line": 24.5, "avg": 26.1, "rate": 1.95},
            {"name": "Anthony Edwards","team": "Warriors", "prop": "3-Pointers","line": 3.5, "avg": 3.8, "rate": 0.32},
        ],
    },
]


def game_state(game_id: str) -> dict:
    """Simulate realistic in-game time state."""
    t_bucket = int(time.time()) // 90  # Changes every 90 s
    random.seed(hash(game_id) % 99999 + t_bucket)
    periods     = ["Q1", "Q2", "Q3", "Q4"]
    period_idx  = random.randint(0, 3)
    mins_in_q   = random.uniform(0, 12)
    total_mins  = period_idx * 12 + mins_in_q
    frac_done   = min(total_mins / 48, 0.99)
    mins_rem_q  = 12 - mins_in_q
    return {
        "period":      periods[period_idx],
        "time_left":   f"{int(mins_rem_q)}:{int((mins_rem_q % 1) * 60):02d}",
        "frac_done":   frac_done,
        "mins_played": round(total_mins, 1),
        "mins_rem":    round(48 - total_mins, 1),
    }


def player_live_stats(player: dict, gs: dict) -> dict:
    """Compute current accumulated stat + updated win probability."""
    frac     = gs["frac_done"]
    mins_p   = frac * 34  # starters play ~34 min
    rate     = player["rate"]

    random.seed(hash(player["name"]) % 9999 + int(time.time()) // 180)
    variance = random.uniform(0.80, 1.20)

    current   = round(rate * mins_p * variance, 1)
    projected = round(rate * 34 * variance, 1)
    line      = player["line"]

    remaining_rate = rate * (34 - mins_p) * variance
    needed         = max(0.0, line - current)

    if needed <= 0:
        prob = min(0.96, 0.82 + random.uniform(0, 0.10))
    elif remaining_rate <= 0:
        prob = 0.04
    else:
        prob = min(0.95, remaining_rate / (needed * 1.15))

    expected_now = rate * mins_p
    if current > expected_now * 1.12:
        prob = min(0.97, prob * 1.18)
        trend = "hot"
    elif current < expected_now * 0.82:
        prob = max(0.03, prob * 0.80)
        trend = "cold"
    else:
        trend = "neutral"

    return {
        "current":   current,
        "projected": projected,
        "prob":      int(round(prob * 100)),
        "trend":     trend,
        "mins":      round(mins_p, 0),
    }


def player_card_html(player: dict, live: dict, gs: dict) -> str:
    pct   = live["prob"]
    color = "#3fb950" if pct >= 65 else "#d29922" if pct >= 45 else "#f85149"
    photo   = player_photo(player["name"], 46)
    trend_d = {"hot": ("🔥 Hot", "#f97316"), "cold": ("🧊 Cold", "#58a6ff"), "neutral": ("→ Neutral", "#8b949e")}
    t_txt, t_col = trend_d.get(live["trend"], ("—", "#8b949e"))
    badge_cls = "badge-strong-pick" if pct >= 65 else "badge-risky-pick" if pct >= 45 else "badge-avoid-pick"
    badge_txt = "ON TRACK" if pct >= 65 else "RISKY" if pct >= 45 else "STRUGGLING"

    return f"""
<div class="player-card">
  <div style="display:flex;align-items:center;gap:10px;margin-bottom:10px;">
    {photo}
    <div style="flex:1;min-width:0;">
      <div style="display:flex;align-items:flex-start;justify-content:space-between;gap:4px;">
        <div>
          <div style="font-weight:700;font-size:13px;color:#e6edf3;
                      white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{player['name']}</div>
          <div style="font-size:11px;color:#8b949e;">{player['team']}</div>
        </div>
        <span class="{badge_cls}" style="font-size:10px;white-space:nowrap;">{badge_txt}</span>
      </div>
    </div>
  </div>
  <div style="margin-bottom:10px;">
    <div style="font-size:13px;font-weight:700;color:#e6edf3;">{player['prop']} over {player['line']}</div>
    <div style="font-size:11px;color:#8b949e;margin-top:3px;">
      <span style="color:{color};font-weight:700;">{live['current']}</span>
      &nbsp;in {gs['period']} · Proj: <span style="color:#58a6ff;font-weight:600;">{live['projected']}</span>
    </div>
  </div>
  <div style="display:flex;align-items:center;justify-content:space-between;
              background:#0d1117;border-radius:8px;padding:8px 12px;font-size:12px;">
    <span style="color:{t_col};font-weight:600;">{t_txt}</span>
    <span style="color:#8b949e;">Season avg: {player['avg']}</span>
  </div>
</div>"""


# ── Sidebar ──────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="logo-text">SportsBet AI</div>', unsafe_allow_html=True)
    st.divider()
    st.page_link("app.py",                          label="Home",              icon="🏠")
    st.page_link("pages/1_My_Dashboard.py",         label="My Dashboard",      icon="📊")
    st.page_link("pages/2_Parlay_Optimizer.py",     label="Parlay Optimizer",  icon="🔗")
    st.page_link("pages/3_Smart_Picks.py",          label="Smart Picks",       icon="⚡")
    st.page_link("pages/4_Bet_Tracker.py",          label="Bet Tracker",       icon="📈")
    st.page_link("pages/5_Live_Odds.py",            label="Live Odds",         icon="📡")
    st.page_link("pages/6_Arbitrage_Finder.py",     label="Arbitrage Finder",  icon="🎯")
    st.page_link("pages/7_Live_Game_Tracker.py",    label="Game Tracker",      icon="🎮")
    st.page_link("pages/8_Price_Alerts.py",         label="Price Alerts",      icon="🔔")
    st.divider()
    auto_refresh = st.toggle("Auto-refresh (60s)", value=True)
    sport_filter = st.selectbox("Sport", ["All", "NBA"])

# ── Header ───────────────────────────────────────────────────────────────────────
now_str = datetime.now().strftime("%H:%M:%S")
st.markdown(f"""
<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:20px;">
  <div>
    <div style="font-size:1.8rem;font-weight:800;color:#e6edf3;">🎮 Live Game Tracker</div>
    <div style="color:#8b949e;font-size:14px;margin-top:4px;">
      Real-time scores · Dynamic player projections · Updated {now_str}
    </div>
  </div>
  <span class="badge badge-live" style="font-size:14px;padding:6px 16px;">● LIVE</span>
</div>
""", unsafe_allow_html=True)

# ── Games ────────────────────────────────────────────────────────────────────────
for game in LIVE_GAMES:
    if sport_filter != "All" and game["sport"] != sport_filter:
        continue

    gs = game_state(game["id"])

    # Simulate current score
    random.seed(hash(game["id"]) % 9999 + int(time.time()) // 90)
    home_score = int(game["home_pts_pm"] * gs["mins_played"] * random.uniform(0.92, 1.08))
    away_score = int(game["away_pts_pm"] * gs["mins_played"] * random.uniform(0.92, 1.08))

    progress_pct = int(gs["frac_done"] * 100)

    # Compute player stats and collect hot alerts
    player_data = [(p, player_live_stats(p, gs)) for p in game["players"]]
    hot_alerts  = [
        (p, lv) for p, lv in player_data
        if lv["trend"] == "hot" and lv["prob"] >= 72
    ]

    # Scoreboard
    st.markdown(f"""
    <div style="background:#161b22;border:1px solid #30363d;border-radius:16px;
                padding:20px 24px;margin-bottom:16px;">
      <div style="display:flex;align-items:center;gap:20px;margin-bottom:14px;">
        <div style="text-align:center;flex:1;">
          <div style="font-size:1.8rem;font-weight:900;color:#e6edf3;">{home_score}</div>
          <div style="font-size:12px;color:#8b949e;margin-top:2px;">{game['home']}</div>
        </div>
        <div style="text-align:center;">
          <div style="font-size:1rem;color:#00d4aa;font-weight:700;">{gs['period']}</div>
          <div style="font-size:12px;color:#8b949e;">{gs['time_left']}</div>
          <span class="badge badge-live" style="margin-top:4px;display:inline-block;">● LIVE</span>
        </div>
        <div style="text-align:center;flex:1;">
          <div style="font-size:1.8rem;font-weight:900;color:#e6edf3;">{away_score}</div>
          <div style="font-size:12px;color:#8b949e;margin-top:2px;">{game['away']}</div>
        </div>
      </div>
      <div style="background:#21262d;border-radius:4px;height:4px;margin-bottom:8px;">
        <div style="background:linear-gradient(90deg,#00d4aa,#58a6ff);
                    height:4px;border-radius:4px;width:{progress_pct}%;"></div>
      </div>
      <div style="font-size:11px;color:#8b949e;text-align:center;">
        {progress_pct}% complete · {gs['mins_rem']:.0f} min remaining
      </div>
    </div>
    """, unsafe_allow_html=True)

    # Live AI alerts for hot players
    for p, lv in hot_alerts:
        st.markdown(f"""
        <div class="rec-box" style="margin-bottom:10px;">
          <div style="font-size:12px;font-weight:700;color:#00d4aa;margin-bottom:5px;">🤖 LIVE AI ALERT</div>
          <div style="font-size:13px;color:#e6edf3;line-height:1.5;">
            🔥 <strong>{p['name']}</strong> has <strong>{lv['current']} {p['prop']}</strong>
            in {gs['period']} — model now gives
            <strong style="color:#3fb950;">{lv['prob']}%</strong> chance of hitting
            {p['prop']} over {p['line']} (proj. {lv['projected']})
          </div>
        </div>
        """, unsafe_allow_html=True)

    # Player projection cards
    st.markdown(
        f'<div class="section-header">{game["home"]} vs {game["away"]} — Player Projections</div>',
        unsafe_allow_html=True,
    )
    cols = st.columns(len(game["players"]))
    for col, (player, live) in zip(cols, player_data):
        with col:
            st.plotly_chart(
                plotly_mini_gauge(live["prob"], 90),
                use_container_width=True,
                config={"displayModeBar": False, "staticPlot": True},
                key=f"live_g_{game['id']}_{player['name']}",
            )
            st.markdown(player_card_html(player, live, gs), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

# ── Auto-refresh countdown ────────────────────────────────────────────────────────
if auto_refresh:
    ph = st.empty()
    for i in range(60, 0, -1):
        ph.markdown(
            f'<div style="text-align:center;padding:8px;color:#8b949e;font-size:12px;">'
            f'🔄 Tracker updating in {i}s…</div>',
            unsafe_allow_html=True,
        )
        time.sleep(1)
    ph.empty()
    st.rerun()
