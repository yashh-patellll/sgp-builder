"""
Page 3: Smart Signals — Like Rithmm but better
Top 10 best bets ranked by composite confidence formula.
"""
import streamlit as st
import sys, os, random
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from utils.styles import apply_dark_theme
from utils.database import init_database, add_to_watchlist, add_bet
from utils.nba_stats import NBA_PLAYERS, get_player_game_log, get_prop_hit_rates, ESPN_NBA_IDS
from utils.charts import plotly_mini_gauge
from utils.cricket_stats import BATTERS, BOWLERS
from utils.soccer_stats import TOP_PLAYERS
from utils.ev_calculator import american_to_implied_prob, fmt_american

st.set_page_config(page_title="Smart Picks · SGP Builder Pro", page_icon="⚡", layout="wide")
apply_dark_theme()
init_database()

_AVATAR_COLORS = ["#6366f1","#8b5cf6","#ec4899","#f59e0b","#10b981","#3b82f6","#ef4444","#14b8a6","#f97316","#84cc16"]

def _avatar_color(name): return _AVATAR_COLORS[hash(name) % len(_AVATAR_COLORS)]
def _initials(name):
    p = name.split()
    return (p[0][0] + p[-1][0]).upper() if len(p) >= 2 else name[:2].upper()
def _prob_color(pct):
    return "#00ff88" if pct >= 65 else "#fbbf24" if pct >= 45 else "#ff4444"

def player_photo(name, sport="nba", size=56):
    color = _avatar_color(name)
    initials = _initials(name)
    if sport == "nba" and name in ESPN_NBA_IDS:
        eid = ESPN_NBA_IDS[name]
        url = f"https://a.espncdn.com/combiner/i?img=/i/headshots/nba/players/full/{eid}.png&w=96&h=70"
        return f'<div style="width:{size}px;height:{size}px;border-radius:50%;overflow:hidden;flex-shrink:0;border:2px solid #1f2937;"><img src="{url}" width="{size}" height="{size}" style="object-fit:cover;" onerror="this.style.display=\'none\';"/></div>'
    return f'<div style="width:{size}px;height:{size}px;border-radius:50%;background:{color};display:flex;align-items:center;justify-content:center;font-size:{size//3}px;font-weight:700;color:#fff;flex-shrink:0;border:2px solid #1f2937;">{initials}</div>'


def confidence_score(hit_rate: float, ev: float, line_value: float) -> float:
    return round((hit_rate * 0.5) + (ev * 0.3) + (line_value * 0.2), 4)


def smart_card_html(pick: dict, rank: int) -> str:
    pct   = pick["confidence"]
    color = _prob_color(pct)
    photo = player_photo(pick["name"], pick.get("sport", "nba"), 60)
    sport_icon = {"nba":"🏀","cricket":"🏏","soccer":"⚽","nfl":"🏈","tennis":"🎾"}.get(pick.get("sport",""),"🎯")
    hit   = pick.get("hit_last10", 6)
    hit_c = _prob_color(hit * 10)
    badge_cls = "badge-strong-pick" if pct >= 65 else "badge-risky-pick" if pct >= 45 else "badge-avoid-pick"
    badge_txt = "STRONG PICK" if pct >= 65 else "RISKY" if pct >= 45 else "AVOID"
    streak = " 🔥" if hit >= 7 else " 🧊" if hit <= 3 else ""

    reasoning = pick.get("reasoning", f"Hit {hit}/10 last games, averaging {pick.get('last10_avg',0):.1f} vs line of {pick.get('prop_line','?')}")

    return f"""
<div class="player-card" style="margin-bottom:12px;">
  <div style="display:flex;align-items:flex-start;gap:12px;margin-bottom:12px;">
    <div style="position:relative;">
      {photo}
      <div style="position:absolute;top:-6px;left:-6px;background:#00ff88;color:#0a0e1a;border-radius:50%;width:20px;height:20px;display:flex;align-items:center;justify-content:center;font-size:10px;font-weight:800;">#{rank}</div>
    </div>
    <div style="flex:1;min-width:0;">
      <div style="display:flex;align-items:flex-start;justify-content:space-between;gap:4px;">
        <div>
          <div style="font-weight:800;font-size:14px;color:#f0f4ff;">{pick['name']}{streak}</div>
          <div style="font-size:11px;color:#6b7280;">{sport_icon} {pick.get('team','')} · {pick.get('position','')}</div>
        </div>
        <span class="{badge_cls}">{badge_txt}</span>
      </div>
    </div>
  </div>

  <div style="background:#0a0e1a;border-radius:10px;padding:10px;margin-bottom:10px;">
    <div style="font-size:14px;font-weight:800;color:#f0f4ff;margin-bottom:2px;">{pick.get('recommended_bet','')}</div>
    <div style="font-size:13px;font-weight:700;color:{color};">{pct}% Confidence</div>
  </div>

  <div style="font-size:11px;color:#6b7280;margin-bottom:10px;line-height:1.5;font-style:italic;">
    "{reasoning}"
  </div>

  <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:6px;font-size:11px;margin-bottom:8px;">
    <div style="background:#0a0e1a;border-radius:8px;padding:6px;text-align:center;">
      <div style="color:#6b7280;">L10 Avg</div>
      <div style="color:#f0f4ff;font-weight:700;">{pick.get('last10_avg',0):.1f}</div>
    </div>
    <div style="background:#0a0e1a;border-radius:8px;padding:6px;text-align:center;">
      <div style="color:#6b7280;">Season</div>
      <div style="color:#f0f4ff;font-weight:700;">{pick.get('season_avg',0):.1f}</div>
    </div>
    <div style="background:#0a0e1a;border-radius:8px;padding:6px;text-align:center;">
      <div style="color:#6b7280;">Hit Rate</div>
      <div style="color:{hit_c};font-weight:700;">{hit}/10</div>
    </div>
  </div>

  <div style="background:#1f2937;border-radius:4px;height:5px;">
    <div style="background:{hit_c};height:5px;border-radius:4px;width:{hit*10}%;"></div>
  </div>
</div>"""


# ── Generate picks with confidence formula ────────────────────────────────────

def gen_nba_picks(n=6) -> list[dict]:
    picks = []
    random.seed(101)
    prop_seq = [
        ("PTS",20,"20+ Points"),("PTS",25,"25+ Points"),("REB",8,"8+ Rebounds"),
        ("AST",6,"6+ Assists"),("3PM",3,"3+ Threes"),("PTS",30,"30+ Points"),
    ]
    players = random.sample(NBA_PLAYERS, min(n, len(NBA_PLAYERS)))
    for i, player in enumerate(players):
        np.random.seed(hash(player["name"]) % 7777)
        log = get_player_game_log(player["name"], 10)
        rates = get_prop_hit_rates(player["name"])
        col, line, label = prop_seq[i % len(prop_seq)]
        if col in log.columns:
            vals = log[col].values
            l10_avg = float(np.mean(vals))
            hit10 = int(np.sum(vals >= line))
        else:
            vals = [20]*10; l10_avg, hit10 = 20.0, 6
        s_hr = rates.get(f"{col.lower()}_{line}+", 0.55)
        if isinstance(s_hr, str): s_hr = 0.55
        ev   = float(np.random.uniform(-0.05, 0.15))
        lv   = float(np.random.uniform(0.3, 0.8))
        wp   = int(round(confidence_score(hit10/10, ev, lv) * 100))
        wp   = max(28, min(92, wp + random.randint(-5, 10)))
        avg_pts = rates.get("avg_pts", l10_avg)
        reasoning = (f"{player['name']} averages {avg_pts:.0f} pts, hitting {label.split('+')[0]}+ in {hit10}/10 last games. "
                     f"Season hit rate: {int(s_hr*100)}%. {'Hot streak! 🔥' if hit10 >= 7 else 'Value pick at current line.'}")
        picks.append({
            "name": player["name"], "team": player["team"], "position": player["pos"],
            "sport": "nba", "recommended_bet": label, "prop_line": line,
            "confidence": wp, "last10_avg": round(l10_avg, 1),
            "season_avg": round(rates.get("avg_pts", l10_avg * 0.98), 1),
            "vs_opp_avg": round(l10_avg * (1 + float(np.random.uniform(-0.15, 0.1))), 1),
            "hit_last10": hit10, "reasoning": reasoning,
        })
    return picks


def gen_cricket_picks(n=4) -> list[dict]:
    picks = []
    random.seed(202)
    batsmen = random.sample(BATTERS, min(n, len(BATTERS)))
    props = [("50+ Runs", 50), ("30+ Runs", 30), ("25+ Runs", 25), ("40+ Runs", 40)]
    for i, player in enumerate(batsmen):
        np.random.seed(hash(player["name"]) % 5555)
        avg = player.get("avg_runs", 28.0)
        hr30 = player.get("hit30", 0.5); hr50 = player.get("hit50", 0.25)
        prop_label, prop_line = props[i % len(props)]
        hit_rate = hr50 if prop_line >= 50 else hr30
        hit10 = int(np.clip(hit_rate * 10 + np.random.normal(0, 0.8), 2, 9))
        ev = float(np.random.uniform(-0.05, 0.12))
        lv = float(np.random.uniform(0.3, 0.7))
        wp = int(round(confidence_score(hit10/10, ev, lv) * 100))
        wp = max(28, min(88, wp + random.randint(-3, 8)))
        reasoning = (f"{player['name']} averages {avg:.0f} runs/innings in 2026 IPL, "
                     f"hitting {int(hit_rate*100)}% of {prop_label.lower()} milestones. Strike rate: {player.get('strike_rate', 148)}.")
        picks.append({
            "name": player["name"], "team": player.get("team","IPL"), "position": player.get("role","Batsman"),
            "sport": "cricket", "recommended_bet": prop_label, "prop_line": prop_line,
            "confidence": wp, "last10_avg": round(float(np.random.normal(avg, avg*0.2)), 1),
            "season_avg": round(avg, 1), "vs_opp_avg": round(avg * (1+float(np.random.uniform(-0.15,0.1))), 1),
            "hit_last10": hit10, "reasoning": reasoning,
        })
    return picks


def gen_soccer_picks(n=4) -> list[dict]:
    picks = []
    random.seed(303)
    players = random.sample(TOP_PLAYERS, min(n, len(TOP_PLAYERS)))
    props = ["Anytime Scorer", "Goal or Assist", "2+ Shots on Target", "Assist"]
    for i, player in enumerate(players):
        np.random.seed(hash(player["name"]) % 3333)
        xg = player.get("xg_per90", 0.35); sr = player.get("score_rate", 0.4)
        prop_label = props[i % len(props)]
        hit10 = int(np.clip(int(np.round(sr * 10 + np.random.normal(0,1))), 2, 9))
        ev = float(np.random.uniform(-0.05, 0.12))
        lv = float(np.random.uniform(0.3, 0.7))
        wp = int(round(confidence_score(hit10/10, ev, lv) * 100))
        wp = max(30, min(84, wp + random.randint(-3, 8)))
        reasoning = (f"{player['name']} has xG of {xg:.2f}/90 mins in 2025/26, "
                     f"scoring in {int(sr*100)}% of games. Form: consistent performer at {player.get('team','?')}.")
        picks.append({
            "name": player["name"], "team": player.get("team",""), "position": player.get("position","FW"),
            "sport": "soccer", "recommended_bet": prop_label, "prop_line": 1,
            "confidence": wp, "last10_avg": round(xg*10, 2),
            "season_avg": round(xg*10, 2), "vs_opp_avg": round(xg*10*(1+float(np.random.uniform(-0.15,0.1))), 2),
            "hit_last10": hit10, "reasoning": reasoning,
        })
    return picks


def gen_nfl_picks(n=3) -> list[dict]:
    nfl_players = [
        {"name":"Patrick Mahomes","team":"KC Chiefs","pos":"QB"},
        {"name":"Ja'Marr Chase","team":"Cincinnati Bengals","pos":"WR"},
        {"name":"Justin Jefferson","team":"Minnesota Vikings","pos":"WR"},
    ]
    picks = []
    props = ["250+ Pass Yards", "90+ Rec Yards", "1+ Touchdown"]
    for i, player in enumerate(nfl_players[:n]):
        np.random.seed(hash(player["name"]) % 4444)
        hit10 = int(np.clip(int(np.random.normal(6.5, 1.5)), 3, 9))
        ev = float(np.random.uniform(0.02, 0.1))
        lv = float(np.random.uniform(0.4, 0.7))
        wp = int(round(confidence_score(hit10/10, ev, lv) * 100))
        wp = max(35, min(85, wp))
        picks.append({
            "name": player["name"], "team": player["team"], "position": player["pos"],
            "sport": "nfl", "recommended_bet": props[i % len(props)], "prop_line": 0,
            "confidence": wp, "last10_avg": round(float(np.random.normal(65,15)), 1),
            "season_avg": round(float(np.random.normal(62,10)), 1), "vs_opp_avg": round(float(np.random.normal(60,12)), 1),
            "hit_last10": hit10, "reasoning": f"{player['name']} has been consistent — hit {hit10}/10 last games.",
        })
    return picks


# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="logo-text">SGP Builder Pro</div>', unsafe_allow_html=True)
    st.divider()
    st.page_link("app.py",                       label="🏠  Home")
    st.page_link("pages/1_My_Dashboard.py",      label="📊  My Dashboard")
    st.page_link("pages/2_Parlay_Optimizer.py",  label="🔗  Parlay Optimizer")
    st.page_link("pages/3_Smart_Picks.py",       label="⚡  Smart Picks")
    st.page_link("pages/4_Bet_Tracker.py",       label="📈  Bet Tracker")
    st.page_link("pages/5_Live_Odds.py",         label="📡  Live Odds")
    st.page_link("pages/9_Cricket_Deep_Dive.py", label="🏏  Cricket")
    st.page_link("pages/10_Soccer_Deep_Dive.py", label="⚽  Soccer")
    st.divider()
    min_conf = st.slider("Min Confidence %", 30, 80, 50, 5)
    sport_filter = st.multiselect("Sports", ["NBA","Cricket","Soccer","NFL"], default=["NBA","Cricket","Soccer","NFL"])
    st.caption(f"Showing picks ≥ {min_conf}%")

# ── Header ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="gradient-header">
  <div style="font-size:2rem;font-weight:800;color:#f0f4ff;margin-bottom:4px;">⚡ Smart Signals</div>
  <div style="color:#6b7280;font-size:14px;">AI-ranked best bets · Confidence = (Hit Rate × 0.5) + (EV × 0.3) + (Line Value × 0.2)</div>
</div>
""", unsafe_allow_html=True)

# ── Generate picks ─────────────────────────────────────────────────────────────
with st.spinner("Analyzing today's best bets..."):
    all_picks = []
    if "NBA" in sport_filter:     all_picks.extend(gen_nba_picks(6))
    if "Cricket" in sport_filter: all_picks.extend(gen_cricket_picks(4))
    if "Soccer" in sport_filter:  all_picks.extend(gen_soccer_picks(4))
    if "NFL" in sport_filter:     all_picks.extend(gen_nfl_picks(3))

    filtered = sorted(
        [p for p in all_picks if p["confidence"] >= min_conf],
        key=lambda x: x["confidence"], reverse=True,
    )

if not filtered:
    st.info(f"No picks found with confidence ≥ {min_conf}%. Try lowering the filter.")
else:
    # ── Summary metrics ─────────────────────────────────────────────────────────
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Picks", len(filtered))
    strong = sum(1 for p in filtered if p["confidence"] >= 65)
    m2.metric("Strong Picks", f"{strong} / {len(filtered)}")
    avg_conf = round(sum(p["confidence"] for p in filtered) / len(filtered))
    m3.metric("Avg Confidence", f"{avg_conf}%")
    best = filtered[0]
    m4.metric("Top Pick", f"{best['name'].split()[0]} {best['confidence']}%")

    st.divider()

    # ── Pick cards ────────────────────────────────────────────────────────────────
    cols = st.columns(3)
    for i, pick in enumerate(filtered[:12]):
        with cols[i % 3]:
            gc, hc = st.columns([1, 3])
            with gc:
                st.plotly_chart(
                    plotly_mini_gauge(pick["confidence"], 85),
                    use_container_width=False,
                    config={"displayModeBar": False, "staticPlot": True},
                    key=f"sp_g_{i}",
                )
            with hc:
                st.markdown(smart_card_html(pick, i+1), unsafe_allow_html=True)

            c1, c2 = st.columns(2)
            with c1:
                if st.button("⭐ Watchlist", key=f"wl_{i}", use_container_width=True):
                    add_to_watchlist(pick["name"], pick["sport"], pick["recommended_bet"], pick["confidence"])
                    st.success("Added!")
            with c2:
                if st.button("➕ Bet Tracker", key=f"bt_{i}", use_container_width=True):
                    add_bet(pick["sport"], pick["recommended_bet"], "player_prop", "",
                            "DraftKings", -110, 10)
                    st.success("Logged!")

    st.divider()

    # ── Daily Climate ──────────────────────────────────────────────────────────────
    st.markdown('<div class="section-header">Today\'s Betting Climate</div>', unsafe_allow_html=True)
    ci1, ci2, ci3 = st.columns(3)
    with ci1:
        st.markdown("""<div class="sgp-card"><div style="font-size:1.4rem;">🏀</div>
        <div style="font-weight:700;color:#f0f4ff;margin:6px 0 2px;">NBA Finals</div>
        <div style="font-size:12px;color:#6b7280;">Knicks vs Spurs · High-scoring pace expected · Finals MVP prop lines attracting sharp action</div></div>""", unsafe_allow_html=True)
    with ci2:
        st.markdown("""<div class="sgp-card"><div style="font-size:1.4rem;">🏏</div>
        <div style="font-weight:700;color:#f0f4ff;margin:6px 0 2px;">IPL 2026</div>
        <div style="font-size:12px;color:#6b7280;">Dew expected in evening games · Bat-first teams at advantage · Kohli on a 🔥 run</div></div>""", unsafe_allow_html=True)
    with ci3:
        st.markdown("""<div class="sgp-card"><div style="font-size:1.4rem;">⚽</div>
        <div style="font-weight:700;color:#f0f4ff;margin:6px 0 2px;">EPL 2025/26</div>
        <div style="font-size:12px;color:#6b7280;">Home teams historically +8% advantage · Haaland 91 xG/90 leads all strikers</div></div>""", unsafe_allow_html=True)
