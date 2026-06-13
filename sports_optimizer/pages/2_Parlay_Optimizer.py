"""
Page 2: Parlay Optimizer
Build parlays, see correlation warnings, AI suggestions, book comparison.
"""
import streamlit as st
import sys, os, random
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from utils.styles import apply_dark_theme
from utils.database import init_database
from utils.ev_calculator import (
    american_to_decimal, parlay_decimal, parlay_true_prob, parlay_ev, fmt_american
)
from utils.nba_stats import NBA_PLAYERS, get_player_game_log, get_prop_hit_rates, get_todays_matchups, ESPN_NBA_IDS
from utils.charts import plotly_mini_gauge
from utils.cricket_stats import BATTERS, get_upcoming_matches as cricket_matches
from utils.soccer_stats import TOP_PLAYERS, get_upcoming_matches as soccer_matches

st.set_page_config(page_title="Parlay Optimizer · SportsBet AI", page_icon="🔗", layout="wide")
apply_dark_theme()
init_database()

# ESPN_NBA_IDS imported from utils.nba_stats
_AVATAR_COLORS = ["#6366f1","#8b5cf6","#ec4899","#f59e0b","#10b981","#3b82f6","#ef4444","#14b8a6","#f97316","#84cc16"]

BOOKS = ["DraftKings", "FanDuel", "BetMGM", "Caesars", "bet365"]
BASE_PARLAY_ODDS = [-110, -110, -110, -110, -110]


def _avatar_color(name):
    return _AVATAR_COLORS[hash(name) % len(_AVATAR_COLORS)]

def _initials(name):
    p = name.split()
    return (p[0][0] + p[-1][0]).upper() if len(p) >= 2 else name[:2].upper()

def _prob_color(pct):
    return "#3fb950" if pct >= 65 else "#d29922" if pct >= 45 else "#f85149"

def small_photo(name, sport="nba", size=44):
    color = _avatar_color(name)
    initials = _initials(name)
    if sport == "nba" and name in ESPN_NBA_IDS:
        eid = ESPN_NBA_IDS[name]
        url = f"https://a.espncdn.com/combiner/i?img=/i/headshots/nba/players/full/{eid}.png&w=96&h=70"
        return f'<div style="width:{size}px;height:{size}px;border-radius:50%;overflow:hidden;flex-shrink:0;"><img src="{url}" width="{size}" height="{size}" style="object-fit:cover;" onerror="this.parentElement.style.background=\'{color}\';this.remove();"/></div>'
    return f'<div style="width:{size}px;height:{size}px;border-radius:50%;background:{color};display:flex;align-items:center;justify-content:center;font-size:{size//3}px;font-weight:700;color:#fff;flex-shrink:0;">{initials}</div>'


def build_pool(sport, game) -> list[dict]:
    """Build a pool of 6-8 player cards for the optimizer."""
    if sport == "NBA":
        home, away = game.get("home", ""), game.get("away", "")
        home_p = [p for p in NBA_PLAYERS if p["team"] == home]
        away_p = [p for p in NBA_PLAYERS if p["team"] == away]
        random.seed(hash(home + away) % 9999)
        if len(home_p) < 3:
            home_p = random.sample(NBA_PLAYERS[:10], 3)
        if len(away_p) < 3:
            away_p = random.sample([p for p in NBA_PLAYERS if p not in home_p][:10], 3)
        players = (home_p[:3] + away_p[:3])
        prop_seq = [
            ("PTS", 20, "20+ Points"), ("PTS", 25, "25+ Points"), ("REB", 8, "8+ Reb"),
            ("AST", 6, "6+ Ast"), ("3PM", 3, "3+ Threes"), ("PTS", 15, "15+ Points"),
        ]
        pool = []
        for i, player in enumerate(players):
            np.random.seed(hash(player["name"]) % 7777)
            log = get_player_game_log(player["name"], 10)
            rates = get_prop_hit_rates(player["name"])
            col, line, label = prop_seq[i % len(prop_seq)]
            df_col = col
            if df_col in log.columns:
                vals = log[df_col].values
                l10_avg = float(np.mean(vals))
                hit10 = int(np.sum(vals >= line))
            else:
                l10_avg, hit10 = 20.0, 6
            s_hr = rates.get(f"{col.lower()}_{line}+", rates.get("pts_20+", 0.55))
            if isinstance(s_hr, str):
                s_hr = 0.55
            v_hr = float(np.clip(s_hr + np.random.uniform(-0.12, 0.12), 0.2, 0.9))
            wp = int(round((hit10/10 * 0.6 + s_hr * 0.3 + v_hr * 0.1) * 100))
            wp = max(28, min(90, wp))
            pool.append({
                "name": player["name"], "team": player["team"],
                "position": player["pos"], "sport": "nba",
                "prop": label, "prop_line": line,
                "win_prob": wp, "last10_avg": round(l10_avg, 1),
                "hit_rate_last10": hit10, "season_hr": round(s_hr, 2),
            })
        return pool

    elif sport == "Cricket":
        _C_AVG = {
            "Rohit Sharma": 32.0, "Virat Kohli": 36.5, "KL Rahul": 33.0,
            "Shubman Gill": 30.0, "Suryakumar Yadav": 29.0, "Rishabh Pant": 28.5,
            "Hardik Pandya": 24.0, "Jos Buttler": 38.0, "David Warner": 34.0,
            "Faf du Plessis": 31.0, "MS Dhoni": 22.0, "Shreyas Iyer": 28.0,
            "Ishan Kishan": 25.0, "Yashasvi Jaiswal": 32.0, "Babar Azam": 35.0,
        }
        random.seed(42)
        selected = random.sample(BATTERS, min(6, len(BATTERS)))
        props = [("50+ Runs", 50), ("30+ Runs", 30), ("25+ Runs", 25),
                 ("20+ Runs", 20), ("1+ Six", 1), ("15+ Runs", 15)]
        pool = []
        for i, player in enumerate(selected):
            np.random.seed(hash(player["name"]) % 5555)
            prop_label, prop_line = props[i % len(props)]
            avg = _C_AVG.get(player["name"], 28.0)
            hit10 = int(np.clip(np.round(avg / prop_line * 0.6 * 10), 2, 9))
            s_hr = float(np.clip(hit10 / 10 + np.random.uniform(-0.1, 0.1), 0.2, 0.85))
            wp = int(round((hit10/10 * 0.6 + s_hr * 0.4) * 100))
            wp = max(25, min(88, wp))
            pool.append({
                "name": player["name"], "team": player.get("team", ""),
                "position": player.get("role", "Batsman"), "sport": "cricket",
                "prop": prop_label, "prop_line": prop_line,
                "win_prob": wp, "last10_avg": round(float(np.random.normal(avg, avg*0.2)), 1),
                "hit_rate_last10": hit10, "season_hr": s_hr,
            })
        return pool

    else:  # Soccer / other
        random.seed(99)
        selected = random.sample(TOP_PLAYERS, min(6, len(TOP_PLAYERS)))
        props = ["Anytime Scorer", "Assist", "2+ Shots", "1+ Key Pass", "MOTM", "Clean Sheet"]
        pool = []
        for i, player in enumerate(selected):
            np.random.seed(hash(player["name"]) % 3333)
            wp = int(np.clip(int(np.random.normal(58, 12)), 30, 85))
            hit10 = int(round(wp / 10))
            pool.append({
                "name": player["name"], "team": player.get("team", ""),
                "position": player.get("position", "FW"), "sport": "soccer",
                "prop": props[i % len(props)], "prop_line": 1,
                "win_prob": wp, "last10_avg": round(float(np.random.uniform(0.3, 2.5)), 2),
                "hit_rate_last10": hit10, "season_hr": round(wp/100, 2),
            })
        return pool


def mock_book_odds(base_decimal, book_name):
    """Return a slightly varied decimal odds for each book."""
    random.seed(hash(book_name) % 9999)
    variation = random.uniform(-0.05, 0.08)
    return round(base_decimal + variation, 3)


def parlay_book_comparison(legs: list[dict], stake: float) -> list[dict]:
    """Return per-book parlay odds and payout for the selected legs."""
    if not legs:
        return []
    base_leg_decimal = 1.909  # -110 standard
    true_decimal = parlay_decimal([base_leg_decimal] * len(legs))
    rows = []
    for book in BOOKS:
        random.seed(hash(book + str(len(legs))) % 9999)
        book_decimal = parlay_decimal(
            [mock_book_odds(base_leg_decimal, f"{book}{i}") for i in range(len(legs))]
        )
        payout = round(stake * book_decimal)
        american = int(round((book_decimal - 1) * 100))
        rows.append({"book": book, "decimal": book_decimal, "payout": payout, "american": american})
    rows.sort(key=lambda r: r["decimal"], reverse=True)
    return rows


# ── Session state for selected legs ─────────────────────────────────────────
if "parlay_legs" not in st.session_state:
    st.session_state.parlay_legs = []

# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="logo-text">SportsBet AI</div>', unsafe_allow_html=True)
    st.divider()
    st.page_link("app.py", label="Home", icon="🏠")
    st.page_link("pages/1_My_Dashboard.py", label="My Dashboard", icon="📊")
    st.page_link("pages/2_Parlay_Optimizer.py", label="Parlay Optimizer", icon="🔗")
    st.page_link("pages/3_Smart_Picks.py", label="Smart Picks", icon="⚡")
    st.page_link("pages/4_Bet_Tracker.py", label="Bet Tracker", icon="📈")
    st.divider()
    parlay_stake = st.number_input("Parlay Stake ($)", min_value=5, max_value=1000, value=25, step=5)
    if st.button("Clear Parlay", use_container_width=True):
        st.session_state.parlay_legs = []
        st.rerun()

# ── Page header ──────────────────────────────────────────────────────────────
st.markdown("""
<div style="margin-bottom:24px;">
  <div style="font-size:1.8rem;font-weight:800;color:#e6edf3;">🔗 Parlay Optimizer</div>
  <div style="color:#8b949e;font-size:14px;margin-top:4px;">Add legs · see correlation warnings · find the best book</div>
</div>
""", unsafe_allow_html=True)

# ── Controls ──────────────────────────────────────────────────────────────────
ctrl1, ctrl2, ctrl3 = st.columns([1, 2, 1])
with ctrl1:
    p_sport = st.selectbox("Sport", ["NBA", "Cricket", "Soccer"], key="p_sport")
with ctrl2:
    if p_sport == "NBA":
        games = get_todays_matchups()
        g_labels = [f"{g['home']} vs {g['away']}" for g in games]
        gi = st.selectbox("Game", range(len(g_labels)), format_func=lambda i: g_labels[i], key="p_game")
        p_game = games[gi]
    elif p_sport == "Cricket":
        raw_mts = cricket_matches() or [{"match": "MI vs CSK", "date": "Today"}]
        for m in raw_mts:
            if "home" not in m:
                parts = m.get("match", "MI vs CSK").split(" vs ")
                m["home"] = parts[0].strip()
                m["away"] = parts[1].strip() if len(parts) > 1 else "TBD"
        g_labels = [f"{m['home']} vs {m['away']}" for m in raw_mts[:5]]
        gi = st.selectbox("Match", range(len(g_labels)), format_func=lambda i: g_labels[i], key="p_game_c")
        p_game = raw_mts[gi]
    else:
        raw_mts = soccer_matches() or [{"match": "Arsenal vs Man City"}]
        for m in raw_mts:
            if "home" not in m:
                parts = m.get("match", "Arsenal vs Man City").split(" vs ")
                m["home"] = parts[0].strip()
                m["away"] = parts[1].strip() if len(parts) > 1 else "TBD"
        g_labels = [f"{m['home']} vs {m['away']}" for m in raw_mts[:5]]
        gi = st.selectbox("Match", range(len(g_labels)), format_func=lambda i: g_labels[i], key="p_game_s")
        p_game = raw_mts[gi]
with ctrl3:
    max_legs = st.number_input("Max Legs", min_value=2, max_value=8, value=4, step=1)

st.divider()

player_pool = build_pool(p_sport, p_game)

# ── Two columns: card grid (left) + parlay builder (right) ──────────────────
left, right = st.columns([3, 2], gap="large")

with left:
    st.markdown('<div class="section-header">Player Pool — Click to Add/Remove</div>', unsafe_allow_html=True)

    cols = st.columns(2)
    for idx, card in enumerate(player_pool):
        name = card["name"]
        in_parlay = name in [leg["name"] for leg in st.session_state.parlay_legs]
        pct = card["win_prob"]
        color = _prob_color(pct)
        photo = small_photo(name, card.get("sport", "nba"), 46)
        border = "#00d4aa" if in_parlay else "#30363d"
        bg = "rgba(0,212,170,0.06)" if in_parlay else "#161b22"
        badge_txt = "STRONG PICK" if pct >= 65 else "RISKY" if pct >= 45 else "AVOID"
        badge_cls = "badge-strong-pick" if pct >= 65 else "badge-risky-pick" if pct >= 45 else "badge-avoid-pick"

        with cols[idx % 2]:
            gc, hc = st.columns([1, 3])
            with gc:
                st.plotly_chart(
                    plotly_mini_gauge(pct, 80),
                    use_container_width=False,
                    config={"displayModeBar": False, "staticPlot": True},
                    key=f"ply_g_{idx}",
                )
            with hc:
                st.markdown(f"""
                <div style="background:{bg};border:1px solid {border};border-radius:12px;padding:14px;margin:5px 0;">
                  <div style="display:flex;align-items:center;gap:10px;margin-bottom:8px;">
                    {photo}
                    <div style="flex:1;min-width:0;">
                      <div style="font-weight:700;font-size:13px;color:#e6edf3;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{name}</div>
                      <div style="font-size:11px;color:#8b949e;">{card['team']}</div>
                    </div>
                    <span class="{badge_cls}" style="font-size:10px;">{badge_txt}</span>
                  </div>
                  <div style="font-size:12px;font-weight:700;color:#e6edf3;">{card['prop']}</div>
                  <div style="font-size:11px;color:#8b949e;margin-top:2px;">L10 Avg: {card['last10_avg']} · Hit {card['hit_rate_last10']}/10</div>
                </div>
                """, unsafe_allow_html=True)

            if in_parlay:
                if st.button(f"Remove {name}", key=f"rm_{idx}", use_container_width=True):
                    st.session_state.parlay_legs = [
                        l for l in st.session_state.parlay_legs if l["name"] != name
                    ]
                    st.rerun()
            else:
                if len(st.session_state.parlay_legs) < max_legs:
                    if st.button(f"+ Add {name}", key=f"add_{idx}", use_container_width=True):
                        st.session_state.parlay_legs.append(card)
                        st.rerun()
                else:
                    st.markdown(f'<div style="text-align:center;font-size:11px;color:#8b949e;padding:4px;">Max {max_legs} legs reached</div>', unsafe_allow_html=True)

with right:
    legs = st.session_state.parlay_legs
    st.markdown('<div class="section-header">Parlay Builder</div>', unsafe_allow_html=True)

    if not legs:
        st.markdown("""
        <div style="background:#161b22;border:1px dashed #30363d;border-radius:12px;padding:30px;text-align:center;">
          <div style="font-size:2rem;margin-bottom:10px;">🔗</div>
          <div style="color:#8b949e;font-size:13px;">Click "+ Add" on player cards to build your parlay</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        # Running parlay stats
        running_prob = 1.0
        running_decimal = 1.0
        for leg in legs:
            running_prob *= (leg["win_prob"] / 100)
            running_decimal *= 1.909  # -110 odds

        parlay_prob_pct = round(running_prob * 100, 1)
        parlay_payout = round(parlay_stake * running_decimal)
        parlay_ev_val = round((running_prob * parlay_payout) - parlay_stake, 2)

        # Summary strip
        ev_color = "#3fb950" if parlay_ev_val > 0 else "#f85149"
        st.markdown(f"""
        <div style="background:#161b22;border:1px solid #30363d;border-radius:12px;padding:14px;margin-bottom:12px;">
          <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px;text-align:center;">
            <div>
              <div style="font-size:11px;color:#8b949e;">Win Prob</div>
              <div style="font-size:1.5rem;font-weight:800;color:#f85149;">{parlay_prob_pct}%</div>
            </div>
            <div>
              <div style="font-size:11px;color:#8b949e;">Payout</div>
              <div style="font-size:1.5rem;font-weight:800;color:#d29922;">${parlay_payout}</div>
            </div>
            <div>
              <div style="font-size:11px;color:#8b949e;">EV</div>
              <div style="font-size:1.5rem;font-weight:800;color:{ev_color};">${parlay_ev_val:+.0f}</div>
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        # Leg list with impact
        st.markdown("**Legs**")
        for i, leg in enumerate(legs):
            # Without this leg
            without_probs = [l["win_prob"]/100 for j,l in enumerate(legs) if j != i]
            without_prob = 1.0
            for p in without_probs:
                without_prob *= p
            impact = round((running_prob / max(without_prob, 0.001) - 1) * 100, 1)
            helps = leg["win_prob"] >= 55
            impact_color = "#3fb950" if helps else "#f85149"
            impact_txt = f"{'↑' if helps else '↓'} {abs(impact):.0f}% on win prob"

            pct = leg["win_prob"]
            photo_s = small_photo(leg["name"], leg.get("sport","nba"), 36)
            st.markdown(f"""
            <div class="parlay-leg">
              <div style="display:flex;align-items:center;gap:10px;flex:1;">
                {photo_s}
                <div style="min-width:0;">
                  <div style="font-weight:700;font-size:12px;color:#e6edf3;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{leg['name']}</div>
                  <div style="font-size:11px;color:#8b949e;">{leg['prop']} · {pct}% win prob</div>
                </div>
              </div>
              <span style="color:{impact_color};font-size:11px;font-weight:600;white-space:nowrap;">{impact_txt}</span>
            </div>
            """, unsafe_allow_html=True)

        # Correlation warnings
        from collections import Counter
        team_counts = Counter(leg["team"] for leg in legs)
        corr_teams = [t for t, cnt in team_counts.items() if cnt >= 2]
        if corr_teams:
            for ct in corr_teams:
                ct_legs = [l for l in legs if l["team"] == ct]
                st.markdown(f"""
                <div class="correlation-warning">
                  <strong>Correlation Warning:</strong> {ct_legs[0]['name']} + {ct_legs[1]['name'] if len(ct_legs)>1 else ''} are from {ct} — their stats are correlated. Sportsbooks reduce parlay EV for correlated legs.
                </div>
                """, unsafe_allow_html=True)

        # AI suggestion
        weakest = min(legs, key=lambda l: l["win_prob"])
        if weakest["win_prob"] < 55:
            # Find best non-parlay pool player as replacement
            pool_candidates = [p for p in player_pool if p["name"] not in [l["name"] for l in legs] and p["win_prob"] > weakest["win_prob"]]
            if pool_candidates:
                replacement = max(pool_candidates, key=lambda p: p["win_prob"])
                ev_gain = round((replacement["win_prob"] - weakest["win_prob"]) * 0.1, 1)
                st.markdown(f"""
                <div class="rec-box" style="margin-top:10px;">
                  <div style="font-size:12px;font-weight:700;color:#00d4aa;margin-bottom:6px;">🤖 AI SUGGESTION</div>
                  <div style="font-size:12px;color:#e6edf3;line-height:1.5;">
                    Remove <strong>{weakest['name']}</strong> — only {weakest['hit_rate_last10']}/10 hit rate last 10.<br>
                    Replace with <strong>{replacement['name']} {replacement['prop']}</strong> ({replacement['win_prob']}% win prob) to increase parlay EV by ~{ev_gain}%.
                  </div>
                </div>
                """, unsafe_allow_html=True)

        # Book comparison
        st.markdown("<br>**Book Comparison**", unsafe_allow_html=True)
        book_rows = parlay_book_comparison(legs, parlay_stake)
        if book_rows:
            best_book = book_rows[0]
            for i, row in enumerate(book_rows):
                is_best = i == 0
                bg = "rgba(63,185,80,0.08)" if is_best else "#0d1117"
                border = "rgba(63,185,80,0.3)" if is_best else "#21262d"
                label = " ✓ BEST" if is_best else ""
                amer = f"+{row['american']}" if row["american"] > 0 else str(row["american"])
                st.markdown(f"""
                <div style="background:{bg};border:1px solid {border};border-radius:8px;
                            padding:10px 14px;margin-bottom:5px;display:flex;align-items:center;justify-content:space-between;">
                  <div style="font-weight:{'700' if is_best else '500'};color:{'#3fb950' if is_best else '#e6edf3'};font-size:13px;">{row['book']}{label}</div>
                  <div style="text-align:right;">
                    <div style="font-size:13px;font-weight:700;color:{'#3fb950' if is_best else '#e6edf3'};">${row['payout']}</div>
                    <div style="font-size:11px;color:#8b949e;">{amer}</div>
                  </div>
                </div>
                """, unsafe_allow_html=True)

            profit_diff = book_rows[0]["payout"] - book_rows[-1]["payout"]
            if profit_diff > 0:
                st.markdown(f'<div style="font-size:12px;color:#3fb950;text-align:right;margin-top:4px;">Best book pays ${profit_diff} more than worst</div>', unsafe_allow_html=True)
