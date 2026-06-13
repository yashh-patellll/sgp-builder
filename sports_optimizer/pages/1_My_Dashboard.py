"""
Page 1: My Betting Dashboard — Premium redesign 2026
"""
import streamlit as st
import sys, os, random
import numpy as np
import plotly.graph_objects as go

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from utils.styles import apply_dark_theme
from utils.database import init_database, add_to_watchlist
from utils.ev_calculator import kelly, american_to_decimal, parlay_true_prob
from utils.nba_stats import NBA_PLAYERS, get_player_game_log, get_prop_hit_rates, get_todays_matchups, ESPN_NBA_IDS
from utils.charts import plotly_mini_gauge
from utils.cricket_stats import get_upcoming_matches as cricket_matches, BATTERS
from utils.soccer_stats import get_upcoming_matches as soccer_matches, TOP_PLAYERS

st.set_page_config(page_title="Dashboard · SGP Builder Pro", page_icon="📊", layout="wide")
apply_dark_theme()
init_database()

_AVATAR_COLORS = ["#6366f1","#8b5cf6","#ec4899","#f59e0b","#10b981","#3b82f6","#ef4444","#14b8a6","#f97316","#84cc16"]

def _avatar_color(name): return _AVATAR_COLORS[hash(name) % len(_AVATAR_COLORS)]
def _initials(name):
    p = name.split()
    return (p[0][0] + p[-1][0]).upper() if len(p) >= 2 else name[:2].upper()
def _prob_color(pct):
    return "#00ff88" if pct >= 65 else "#fbbf24" if pct >= 45 else "#ff4444"
def _badge_html(pct):
    if pct >= 65: return '<span class="badge-strong-pick">STRONG PICK</span>'
    if pct >= 45: return '<span class="badge-risky-pick">RISKY</span>'
    return '<span class="badge-avoid-pick">AVOID</span>'


def player_photo_html(name: str, sport: str = "nba", size: int = 80) -> str:
    color = _avatar_color(name)
    initials = _initials(name)
    if sport == "nba" and name in ESPN_NBA_IDS:
        eid = ESPN_NBA_IDS[name]
        url = f"https://a.espncdn.com/combiner/i?img=/i/headshots/nba/players/full/{eid}.png&w=96&h=70"
        return f'''<div style="width:{size}px;height:{size}px;border-radius:50%;overflow:hidden;flex-shrink:0;border:2px solid #1f2937;">
          <img src="{url}" width="{size}" height="{size}" style="object-fit:cover;border-radius:50%;"
               onerror="this.parentElement.style.background='{color}';this.parentElement.innerHTML='<span style=font-size:{size//3}px;font-weight:700;color:#fff;display:flex;align-items:center;justify-content:center;height:100%;>{initials}</span>';"/>
        </div>'''
    return f'<div style="width:{size}px;height:{size}px;border-radius:50%;background:{color};display:flex;align-items:center;justify-content:center;font-size:{size//3}px;font-weight:700;color:#fff;flex-shrink:0;border:2px solid #1f2937;">{initials}</div>'


def mini_bar_chart(vals: list, line: float) -> go.Figure:
    colors = ["#00ff88" if v >= line else "#ff4444" for v in vals]
    fig = go.Figure(go.Bar(
        x=list(range(1, len(vals)+1)),
        y=vals,
        marker_color=colors,
        hoverinfo="skip",
    ))
    fig.add_hline(y=line, line_color="#fbbf24", line_dash="dash", line_width=1.5)
    fig.update_layout(
        showlegend=False,
        margin=dict(l=0, r=0, t=4, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=60, xaxis_visible=False,
        yaxis=dict(visible=False, gridcolor="rgba(0,0,0,0)"),
    )
    return fig


def player_card_html(p: dict) -> str:
    pct   = p["win_prob"]
    color = _prob_color(pct)
    photo = player_photo_html(p["name"], p.get("sport", "nba"), 80)
    badge = _badge_html(pct)
    hit   = p.get("hit_rate_last10", 5)

    streak_icon = ""
    if hit >= 7:  streak_icon = " 🔥"
    elif hit <= 3: streak_icon = " 🧊"

    last10_avg = p.get("last10_avg", 0)
    sea_avg    = p.get("season_avg", 0)
    vs_opp     = p.get("vs_opp_avg", 0)
    ha         = p.get("home_away", "HOME")
    stat_label = p.get("stat_label", "")

    bar_w = hit * 10
    bar_c = _prob_color(bar_w)

    trend_icon = {"up": "↑ Hot", "neutral": "→ Neutral", "down": "↓ Cold"}.get(p.get("trend","neutral"), "—")
    trend_col  = {"up": "#00ff88", "neutral": "#fbbf24", "down": "#ff4444"}.get(p.get("trend","neutral"), "#6b7280")

    return f"""
<div class="player-card">
  <div style="display:flex;align-items:center;gap:14px;margin-bottom:14px;">
    {photo}
    <div style="flex:1;min-width:0;">
      <div style="display:flex;align-items:flex-start;justify-content:space-between;gap:6px;">
        <div>
          <div style="font-weight:800;font-size:15px;color:#f0f4ff;">{p['name']}{streak_icon}</div>
          <div style="font-size:11px;color:#6b7280;margin-top:2px;">{p.get('team','')} · {p.get('position','')}</div>
        </div>
        {badge}
      </div>
      <div style="margin-top:6px;font-size:13px;font-weight:700;color:#f0f4ff;">{p.get('prop','')}</div>
      <div style="display:flex;align-items:center;gap:8px;margin-top:3px;">
        <span style="font-size:14px;font-weight:800;color:{color};">{pct}%</span>
        <span style="font-size:12px;color:{trend_col};font-weight:600;">{trend_icon}</span>
      </div>
    </div>
  </div>
  <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:6px;font-size:11px;margin-bottom:8px;">
    <div style="background:#0a0e1a;border-radius:8px;padding:6px;text-align:center;">
      <div style="color:#6b7280;margin-bottom:2px;">L10 Avg</div>
      <div style="color:#f0f4ff;font-weight:700;">{last10_avg:.1f}</div>
    </div>
    <div style="background:#0a0e1a;border-radius:8px;padding:6px;text-align:center;">
      <div style="color:#6b7280;margin-bottom:2px;">Season</div>
      <div style="color:#f0f4ff;font-weight:700;">{sea_avg:.1f}</div>
    </div>
    <div style="background:#0a0e1a;border-radius:8px;padding:6px;text-align:center;">
      <div style="color:#6b7280;margin-bottom:2px;">vs Opp</div>
      <div style="color:#f0f4ff;font-weight:700;">{vs_opp:.1f}</div>
    </div>
  </div>
  <div style="font-size:11px;color:#6b7280;margin-bottom:4px;">Hit Rate L10: {hit}/10{streak_icon}</div>
  <div style="background:#1f2937;border-radius:6px;height:6px;">
    <div style="background:{bar_c};height:6px;border-radius:6px;width:{bar_w}%;transition:width 0.3s;"></div>
  </div>
  <div style="display:flex;justify-content:space-between;margin-top:6px;font-size:11px;">
    <span style="color:#6b7280;">Split: <strong style="color:#00ff88;">{ha}</strong></span>
    <span style="color:#6b7280;">Stat: {stat_label}</span>
  </div>
</div>"""


def build_nba_player_cards(game: dict) -> list[dict]:
    home, away = game["home"], game["away"]
    home_players = [p for p in NBA_PLAYERS if p["team"] == home]
    away_players = [p for p in NBA_PLAYERS if p["team"] == away]
    random.seed(hash(home + away) % 9999)
    if len(home_players) < 2:
        home_players = random.sample(NBA_PLAYERS, 2)
    if len(away_players) < 2:
        away_players = random.sample([p for p in NBA_PLAYERS if p not in home_players], 2)

    selected = home_players[:3] + away_players[:3]
    prop_options = [
        ("pts", 20, "20+ Points", "pts"), ("pts", 25, "25+ Points", "pts"),
        ("reb", 8,  "8+ Rebounds", "reb"), ("ast", 6,  "6+ Assists", "ast"),
        ("pts", 15, "15+ Points",  "pts"), ("3PM", 3,  "3+ Threes",  "3PM"),
    ]
    cards = []
    for i, player in enumerate(selected):
        random.seed(hash(player["name"]) % 7777)
        np.random.seed(hash(player["name"]) % 7777)
        log = get_player_game_log(player["name"], 10)
        rates = get_prop_hit_rates(player["name"])
        prop_col, prop_line, prop_label, stat_col = prop_options[i % len(prop_options)]
        col_map = {"pts": "PTS", "reb": "REB", "ast": "AST", "3PM": "3PM"}
        df_col = col_map.get(prop_col, "PTS")
        if df_col in log.columns:
            vals = log[df_col].values
            last10_avg = float(np.mean(vals))
            hit_last10 = int(np.sum(vals >= prop_line))
            trend = "up" if np.mean(vals[:5]) > np.mean(vals[5:]) * 1.05 else \
                    "down" if np.mean(vals[:5]) < np.mean(vals[5:]) * 0.95 else "neutral"
        else:
            vals = [20]*10; last10_avg, hit_last10, trend = 20.0, 6, "neutral"
        season_hr = rates.get(f"{prop_col}_{prop_line}+", rates.get("pts_20+", 0.55))
        if isinstance(season_hr, str): season_hr = 0.55
        vs_opp_hr = float(np.clip(season_hr + np.random.uniform(-0.12, 0.12), 0.2, 0.95))
        l10_hr = hit_last10 / 10
        win_prob = int(round((l10_hr * 0.6 + season_hr * 0.3 + vs_opp_hr * 0.1) * 100))
        win_prob = max(25, min(92, win_prob))
        cards.append({
            "name": player["name"], "team": player["team"], "position": player["pos"],
            "sport": "nba", "prop": prop_label, "prop_line": prop_line, "prop_col": prop_col,
            "win_prob": win_prob, "last10_avg": round(last10_avg, 1), "hit_rate_last10": hit_last10,
            "trend": trend, "season_avg": round(rates.get(f"avg_{prop_col}", last10_avg * 0.98), 1),
            "vs_opp_avg": round(last10_avg * (1 + np.random.uniform(-0.15, 0.1)), 1),
            "home_away": "HOME" if player["team"] == home else "AWAY",
            "stat_label": stat_col.lower(), "vals_last10": list(map(int, vals)),
        })
    return sorted(cards, key=lambda x: x["win_prob"], reverse=True)


def build_cricket_player_cards(match: dict) -> list[dict]:
    from utils.cricket_stats import get_prop_hit_rates as cph
    random.seed(42)
    selected = random.sample(BATTERS, min(6, len(BATTERS)))
    cards = []
    props = [("50+ Runs", 50), ("30+ Runs", 30), ("25+ Runs", 25), ("20+ Runs", 20), ("40+ Runs", 40), ("35+ Runs", 35)]
    for i, player in enumerate(selected):
        np.random.seed(hash(player["name"]) % 5555)
        prop_label, prop_line = props[i % len(props)]
        avg = player.get("avg_runs", 28.0)
        hr = player.get("hit30", 0.5) if prop_line == 30 else player.get("hit50", 0.25)
        last10_avg = float(np.clip(np.random.normal(avg, avg * 0.2), 10, 80))
        hit_last10 = int(np.clip(np.round(hr * 10 + np.random.normal(0,1)), 2, 10))
        season_hr = hr; vs_opp_hr = float(np.clip(hr + np.random.uniform(-0.1, 0.1), 0.2, 0.9))
        win_prob = int(round((hit_last10/10 * 0.6 + season_hr * 0.3 + vs_opp_hr * 0.1) * 100))
        win_prob = max(25, min(88, win_prob))
        trend = "up" if win_prob > 65 else "down" if win_prob < 45 else "neutral"
        cards.append({
            "name": player["name"], "team": player.get("team", ""), "position": player.get("role", "Batsman"),
            "sport": "cricket", "prop": prop_label, "prop_line": prop_line, "win_prob": win_prob,
            "last10_avg": round(last10_avg, 1), "hit_rate_last10": hit_last10, "trend": trend,
            "season_avg": round(avg, 1), "vs_opp_avg": round(avg * (1 + np.random.uniform(-0.15, 0.1)), 1),
            "home_away": random.choice(["HOME", "AWAY"]), "stat_label": "runs", "vals_last10": [],
        })
    return sorted(cards, key=lambda x: x["win_prob"], reverse=True)


def build_soccer_player_cards(match: dict) -> list[dict]:
    random.seed(99)
    selected = random.sample(TOP_PLAYERS, min(6, len(TOP_PLAYERS)))
    cards = []
    props = [("Anytime Scorer", 1), ("Assist", 1), ("2+ Shots on Target", 2), ("1+ Key Pass", 1), ("Goal or Assist", 1), ("Shots on Target", 2)]
    for i, player in enumerate(selected):
        np.random.seed(hash(player["name"]) % 3333)
        prop_label, _ = props[i % len(props)]
        xg = player.get("xg_per90", 0.35); sr = player.get("score_rate", 0.4)
        hit_last10 = int(np.clip(int(np.round(sr * 10 + np.random.normal(0,1))), 2, 9))
        season_hr = float(np.clip(hit_last10 / 10 + np.random.uniform(-0.1, 0.1), 0.2, 0.85))
        vs_opp_hr = float(np.clip(season_hr + np.random.uniform(-0.1, 0.1), 0.2, 0.85))
        win_prob = int(round((hit_last10/10 * 0.6 + season_hr * 0.3 + vs_opp_hr * 0.1) * 100))
        win_prob = max(30, min(85, win_prob))
        cards.append({
            "name": player["name"], "team": player.get("team", ""), "position": player.get("position", "FW"),
            "sport": "soccer", "prop": prop_label, "prop_line": 1, "win_prob": win_prob,
            "last10_avg": round(xg * 10, 2), "hit_rate_last10": hit_last10,
            "trend": "up" if win_prob > 65 else "down" if win_prob < 45 else "neutral",
            "season_avg": round(xg * 10, 2), "vs_opp_avg": round(xg * 10 * (1 + np.random.uniform(-0.15, 0.1)), 2),
            "home_away": random.choice(["HOME", "AWAY"]), "stat_label": "xG", "vals_last10": [],
        })
    return sorted(cards, key=lambda x: x["win_prob"], reverse=True)


def budget_allocation(cards: list[dict], budget: float) -> list[dict]:
    DECIMAL_ODDS = 2.10
    qualified = [c for c in cards if c["win_prob"] >= 45]
    if not qualified: return []
    kelly_fracs = []
    for c in qualified:
        p = c["win_prob"] / 100
        k = kelly(budget, p, DECIMAL_ODDS, fraction=0.25)
        kelly_fracs.append(max(0, k["frac_kelly_pct"] / 100))
    total_k = sum(kelly_fracs) or 1.0
    result = []
    for c, kf in zip(qualified, kelly_fracs):
        raw = budget * (kf / total_k) * 0.85
        amount = max(5, round(raw / 5) * 5)
        expected = round(amount * (c["win_prob"] / 100) * DECIMAL_ODDS)
        result.append({**c, "bet_amount": amount, "expected_return": expected})
    total = sum(r["bet_amount"] for r in result)
    if total > budget:
        scale = budget / total
        for r in result:
            r["bet_amount"] = max(5, round(r["bet_amount"] * scale / 5) * 5)
            r["expected_return"] = round(r["bet_amount"] * (r["win_prob"] / 100) * DECIMAL_ODDS)
    return result


# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="logo-text">SGP Builder Pro</div>', unsafe_allow_html=True)
    st.divider()
    st.page_link("app.py", label="🏠  Home")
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

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="gradient-header">
  <div style="font-size:2rem;font-weight:800;color:#f0f4ff;margin-bottom:4px;">📊 My Dashboard</div>
  <div style="color:#6b7280;font-size:14px;">Enter budget → player cards + exact bet sizing with Kelly Criterion</div>
</div>
""", unsafe_allow_html=True)

# ── Controls ──────────────────────────────────────────────────────────────────
ctrl1, ctrl2, ctrl3, ctrl4 = st.columns([1.2, 1, 2, 1])

with ctrl1:
    budget = st.number_input("💰 Budget ($)", min_value=10, max_value=100000, value=100, step=10, key="budget_input")
with ctrl2:
    sport = st.selectbox("Sport", ["NBA", "Cricket", "Soccer"], key="sport_sel")
with ctrl3:
    if sport == "NBA":
        games = get_todays_matchups()
        game_labels = [f"{g['home']} vs {g['away']} · {g['time']}" for g in games]
        game_idx = st.selectbox("Today's Game", range(len(game_labels)), format_func=lambda i: game_labels[i], key="game_sel")
        selected_game = games[game_idx]
    elif sport == "Cricket":
        raw = cricket_matches()
        for m in raw:
            if "home" not in m:
                parts = m.get("match", "TBD vs TBD").split(" vs ")
                m["home"] = parts[0].strip(); m["away"] = parts[1].strip() if len(parts) > 1 else "TBD"
        matches = raw or [{"home": "MI", "away": "CSK", "match": "MI vs CSK"}]
        labels = [f"{m['home']} vs {m['away']} · {m.get('date','Today')}" for m in matches[:5]]
        game_idx = st.selectbox("Today's Match", range(len(labels)), format_func=lambda i: labels[i], key="game_sel_cric")
        selected_game = matches[game_idx]
    else:
        raw = soccer_matches()
        for m in raw:
            if "home" not in m:
                parts = m.get("match", "TBD vs TBD").split(" vs ")
                m["home"] = parts[0].strip(); m["away"] = parts[1].strip() if len(parts) > 1 else "TBD"
        matches = raw or [{"home": "Arsenal", "away": "Man City", "match": "Arsenal vs Man City"}]
        labels = [f"{m['home']} vs {m['away']} · {m.get('time','Today')}" for m in matches[:5]]
        game_idx = st.selectbox("Today's Match", range(len(labels)), format_func=lambda i: labels[i], key="game_sel_soc")
        selected_game = matches[game_idx]
with ctrl4:
    st.markdown("<br>", unsafe_allow_html=True)
    st.button("🔄 Analyze", use_container_width=True, type="primary")

st.divider()

# ── Build cards ───────────────────────────────────────────────────────────────
with st.spinner("Loading player data..."):
    if sport == "NBA":
        cards = build_nba_player_cards(selected_game)
    elif sport == "Cricket":
        cards = build_cricket_player_cards(selected_game)
    else:
        cards = build_soccer_player_cards(selected_game)
    allocations = budget_allocation(cards, float(budget))

left_col, right_col = st.columns([3, 2], gap="large")

# ── LEFT — Player Cards ────────────────────────────────────────────────────────
with left_col:
    st.markdown('<div class="section-header">Player Cards</div>', unsafe_allow_html=True)

    if sport == "NBA":
        home_t = selected_game.get("home", "")
        away_t = selected_game.get("away", "")
        st.markdown(f"""
        <div style="background:#111827;border:1px solid #1f2937;border-radius:12px;padding:12px 16px;margin-bottom:16px;display:flex;align-items:center;gap:16px;">
          <div style="font-size:14px;font-weight:700;color:#f0f4ff;">{home_t}</div>
          <div style="background:#1f2937;padding:4px 12px;border-radius:20px;font-size:11px;color:#6b7280;">vs</div>
          <div style="font-size:14px;font-weight:700;color:#f0f4ff;">{away_t}</div>
          <div style="margin-left:auto;font-size:12px;color:#6b7280;">{selected_game.get('time','')}</div>
        </div>
        """, unsafe_allow_html=True)

    card_cols = st.columns(2)
    for i, card in enumerate(cards[:6]):
        with card_cols[i % 2]:
            gauge_col, info_col = st.columns([1, 3])
            with gauge_col:
                st.plotly_chart(
                    plotly_mini_gauge(card["win_prob"], 90),
                    use_container_width=False,
                    config={"displayModeBar": False, "staticPlot": True},
                    key=f"dash_g_{i}",
                )
            with info_col:
                st.markdown(player_card_html(card), unsafe_allow_html=True)

            if card.get("vals_last10") and len(card["vals_last10"]) >= 5:
                with st.expander("📊 L10 Trend", expanded=False):
                    fig = mini_bar_chart(card["vals_last10"], card["prop_line"])
                    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False}, key=f"bar_{i}")

            if st.button("⭐ Add to Watchlist", key=f"watch_{i}", use_container_width=True):
                add_to_watchlist(card["name"], sport, card["prop"], card["win_prob"])
                st.success(f"Added {card['name']} to watchlist!")

    if sport == "NBA":
        st.markdown("""
        <div style="margin-top:12px;padding:10px 14px;background:#111827;border-radius:10px;border-left:3px solid #fbbf24;">
          <span style="color:#fbbf24;font-size:12px;font-weight:700;">INJURY WATCH</span>
          <span style="color:#6b7280;font-size:12px;margin-left:8px;">OG Anunoby (OUT · Knee) · Devin Vassell (OUT · Hamstring) · Victor Wembanyama (PROBABLE · Ankle)</span>
        </div>
        """, unsafe_allow_html=True)

# ── RIGHT — Budget Advisor ─────────────────────────────────────────────────────
with right_col:
    st.markdown('<div class="section-header">Budget Advisor</div>', unsafe_allow_html=True)

    st.markdown(f"""
    <div style="background:linear-gradient(135deg,rgba(0,255,136,0.08),rgba(0,204,106,0.03));border:1px solid rgba(0,255,136,0.2);border-radius:14px;padding:18px 20px;margin-bottom:14px;">
      <div style="font-size:12px;color:#6b7280;text-transform:uppercase;letter-spacing:1px;margin-bottom:4px;">Today's Budget</div>
      <div style="font-size:2.6rem;font-weight:800;color:#00ff88;">${budget:,.0f}</div>
    </div>
    """, unsafe_allow_html=True)

    if allocations:
        st.markdown("**Recommended Bets (Kelly Sized)**")
        for a in allocations:
            pct = a["win_prob"]
            if pct >= 65:
                border_c, bg = "#00ff88", "rgba(0,255,136,0.06)"
            elif pct >= 45:
                border_c, bg = "#fbbf24", "rgba(251,191,36,0.06)"
            else:
                border_c, bg = "#ff4444", "rgba(255,68,68,0.06)"

            badge_html = _badge_html(pct)
            st.markdown(f"""
            <div style="background:{bg};border:1px solid {border_c}44;border-radius:12px;padding:12px 14px;margin-bottom:8px;">
              <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:6px;">
                <div style="font-size:13px;font-weight:700;color:#f0f4ff;">{a['name']}</div>
                <div style="font-size:15px;font-weight:800;color:#00ff88;">${a['bet_amount']}</div>
              </div>
              <div style="font-size:12px;color:#6b7280;margin-bottom:6px;">{a['prop']}</div>
              <div style="display:flex;justify-content:space-between;align-items:center;font-size:12px;">
                {badge_html}
                <span style="color:#6b7280;">Exp: <strong style="color:#00ff88;">${a['expected_return']}</strong></span>
              </div>
            </div>
            """, unsafe_allow_html=True)

        total_bet = sum(a["bet_amount"] for a in allocations)
        total_exp = sum(a["expected_return"] for a in allocations)
        avg_prob  = int(round(sum(a["win_prob"] for a in allocations) / len(allocations)))
        remaining = budget - total_bet

        st.markdown(f"""
        <div style="background:#0a0e1a;border:1px solid #1f2937;border-radius:12px;padding:14px;margin-top:8px;">
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;font-size:13px;">
            <div><span style="color:#6b7280;">Total Bet:</span> <strong style="color:#f0f4ff;">${total_bet}</strong></div>
            <div><span style="color:#6b7280;">Reserved:</span> <strong style="color:#6b7280;">${remaining:.0f}</strong></div>
            <div><span style="color:#6b7280;">Avg Win%:</span> <strong style="color:#f0f4ff;">{avg_prob}%</strong></div>
            <div><span style="color:#6b7280;">Exp Return:</span> <strong style="color:#00ff88;">${total_exp}</strong></div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        parlay_prob = 1.0
        parlay_dec  = 1.0
        for a in allocations:
            parlay_prob *= (a["win_prob"] / 100)
            parlay_dec  *= 2.10
        parlay_pct    = int(round(parlay_prob * 100))
        parlay_payout = int(round(budget * parlay_dec * parlay_prob))

        st.markdown(f"""
        <div style="background:#111827;border:1px solid #1f2937;border-radius:12px;padding:14px;margin-top:8px;">
          <div style="font-size:12px;font-weight:700;color:#6b7280;margin-bottom:8px;text-transform:uppercase;letter-spacing:0.5px;">Parlay Alternative</div>
          <div style="display:flex;justify-content:space-between;font-size:13px;margin-bottom:4px;">
            <span style="color:#6b7280;">Parlay Win Prob</span>
            <span style="color:#ff4444;font-weight:700;">{parlay_pct}%</span>
          </div>
          <div style="display:flex;justify-content:space-between;font-size:13px;">
            <span style="color:#6b7280;">Expected Payout</span>
            <span style="color:#fbbf24;font-weight:700;">${parlay_payout}</span>
          </div>
        </div>
        """, unsafe_allow_html=True)

        strong_count = sum(1 for a in allocations if a["win_prob"] >= 65)
        if avg_prob >= 62:
            rec_text = f"Based on your ${budget:.0f}, place {strong_count} single bet{'s' if strong_count != 1 else ''} for better EV than a parlay. Avg win probability {avg_prob}% is strong positive EV territory."
        elif avg_prob >= 50:
            rec_text = f"Mixed confidence today. Stick to ${total_bet} across {len(allocations)} singles. Keep ${remaining:.0f} in reserve — parlay win prob of {parlay_pct}% is too low."
        else:
            rec_text = f"Caution: Most picks are below 65% confidence. Consider waiting for sharper lines or reducing total stake to ${max(5, total_bet // 2)}."

        st.markdown(f"""
        <div class="rec-box">
          <div style="font-size:12px;font-weight:700;color:#00ff88;margin-bottom:6px;">🤖 AI RECOMMENDATION</div>
          <div style="font-size:13px;color:#f0f4ff;line-height:1.6;">{rec_text}</div>
        </div>
        """, unsafe_allow_html=True)

        avoid = [a for a in allocations if a["win_prob"] < 45]
        if avoid:
            avoid_names = ", ".join(a["name"] for a in avoid)
            st.markdown(f"""
            <div style="margin-top:8px;padding:10px 14px;background:rgba(255,68,68,0.06);border:1px solid rgba(255,68,68,0.2);border-radius:10px;">
              <div style="font-size:12px;font-weight:700;color:#ff4444;margin-bottom:4px;">❌ LOW CONFIDENCE — SKIP</div>
              <div style="font-size:12px;color:#6b7280;">{avoid_names} — below 45% hit rate, hurts parlay EV</div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No picks meet the 45%+ confidence threshold. Try a different game or sport.")
