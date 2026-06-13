"""
Page 10: Soccer Deep Dive — EPL / Champions League / La Liga
xG-based predictions, BTTS, clean sheets, anytime scorer props.
"""
import streamlit as st
import sys, os, random
import plotly.graph_objects as go
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from utils.styles import apply_dark_theme
from utils.database import init_database
from utils.soccer_stats import (
    TOP_PLAYERS, LEAGUES, TEAMS_BY_LEAGUE, EPL_TEAMS,
    get_league_table, get_player_stats, get_match_prediction,
    get_h2h, get_form_last5, get_clean_sheet_stats, get_upcoming_matches,
)
from utils.charts import plotly_mini_gauge

st.set_page_config(page_title="Soccer Deep Dive · SGP Builder Pro", page_icon="⚽", layout="wide")
apply_dark_theme()
init_database()

def _prob_color(p): return "#00ff88" if p >= 0.65 else "#fbbf24" if p >= 0.45 else "#ff4444"
def _form_color(r): return {"W":"#00ff88","D":"#fbbf24","L":"#ff4444"}.get(r,"#6b7280")

# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="logo-text">SGP Builder Pro</div>', unsafe_allow_html=True)
    st.divider()
    st.page_link("app.py",                       label="🏠  Home")
    st.page_link("pages/3_Smart_Picks.py",       label="⚡  Smart Picks")
    st.page_link("pages/9_Cricket_Deep_Dive.py", label="🏏  Cricket")
    st.page_link("pages/10_Soccer_Deep_Dive.py", label="⚽  Soccer Deep Dive")

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="gradient-header">
  <div style="font-size:2rem;font-weight:800;color:#f0f4ff;margin-bottom:4px;">⚽ Soccer Deep Dive</div>
  <div style="color:#6b7280;font-size:14px;">EPL 2025/26 · xG predictions · BTTS · Anytime scorer · Clean sheet props</div>
</div>
""", unsafe_allow_html=True)

# ── League selector ────────────────────────────────────────────────────────────
leagues = list(LEAGUES.keys())
sel_league = st.selectbox("League", leagues, format_func=lambda l: f"{LEAGUES[l]['flag']} {l}")

tab1, tab2, tab3, tab4 = st.tabs(["🎯 Match Predictions", "👟 Player Props", "📊 League Table", "📈 xG Analysis"])

# ── TAB 1: Match Predictions ──────────────────────────────────────────────────
with tab1:
    st.markdown('<div class="section-header">Match Predictions</div>', unsafe_allow_html=True)

    matches = get_upcoming_matches()
    sel_matches = [m for m in matches if m.get("league","EPL") in sel_league or sel_league == "Premier League"]
    if not sel_matches:
        sel_matches = matches[:3]

    for m in sel_matches[:4]:
        home = m.get("home","Home")
        away = m.get("away","Away")
        pred = get_match_prediction(home, away)
        h2h  = get_h2h(home, away)
        form_h = get_form_last5(home)
        form_a = get_form_last5(away)
        cs_h   = get_clean_sheet_stats(home)
        cs_a   = get_clean_sheet_stats(away)

        hw, dw, aw = int(pred["home_win"]*100), int(pred["draw"]*100), int(pred["away_win"]*100)
        btts = int(pred["btts_prob"]*100)
        o25  = int(pred["over25_prob"]*100)
        csh  = int(pred["cs_home_prob"]*100)

        form_h_html = "".join(f'<span style="display:inline-block;width:18px;height:18px;border-radius:50%;background:{_form_color(r)};color:#0a0e1a;font-size:9px;font-weight:700;text-align:center;line-height:18px;margin:1px;">{r}</span>' for r in form_h)
        form_a_html = "".join(f'<span style="display:inline-block;width:18px;height:18px;border-radius:50%;background:{_form_color(r)};color:#0a0e1a;font-size:9px;font-weight:700;text-align:center;line-height:18px;margin:1px;">{r}</span>' for r in form_a)

        with st.expander(f"**{home} vs {away}** · {m.get('date','?')} {m.get('time','?')}", expanded=True):
            col1, col2, col3 = st.columns([2, 1, 2])
            with col1:
                st.markdown(f"""
                <div style="text-align:center;">
                  <div style="font-size:1.2rem;font-weight:800;color:#f0f4ff;margin-bottom:6px;">{home}</div>
                  <div style="font-size:2rem;font-weight:900;color:#00ff88;">{hw}%</div>
                  <div style="font-size:11px;color:#6b7280;">Win probability</div>
                  <div style="margin-top:8px;">{form_h_html}</div>
                  <div style="font-size:11px;color:#6b7280;margin-top:4px;">xG: {pred['home_xg']}</div>
                </div>
                """, unsafe_allow_html=True)
            with col2:
                st.markdown(f"""
                <div style="text-align:center;padding:10px;">
                  <div style="font-size:1rem;font-weight:700;color:#fbbf24;">{dw}%</div>
                  <div style="font-size:10px;color:#6b7280;">Draw</div>
                  <div style="margin:10px 0;background:#1f2937;padding:6px;border-radius:8px;">
                    <div style="font-size:11px;color:#6b7280;">Pred Score</div>
                    <div style="font-size:14px;font-weight:700;color:#f0f4ff;">{pred['predicted_score']}</div>
                  </div>
                  <div style="font-size:10px;color:#6b7280;">Conf: {pred['confidence']}</div>
                </div>
                """, unsafe_allow_html=True)
            with col3:
                st.markdown(f"""
                <div style="text-align:center;">
                  <div style="font-size:1.2rem;font-weight:800;color:#f0f4ff;margin-bottom:6px;">{away}</div>
                  <div style="font-size:2rem;font-weight:900;color:#ff4444;">{aw}%</div>
                  <div style="font-size:11px;color:#6b7280;">Win probability</div>
                  <div style="margin-top:8px;">{form_a_html}</div>
                  <div style="font-size:11px;color:#6b7280;margin-top:4px;">xG: {pred['away_xg']}</div>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)

            pc1, pc2, pc3, pc4 = st.columns(4)
            with pc1:
                btts_c = _prob_color(pred["btts_prob"])
                st.markdown(f'<div style="background:#0a0e1a;border-radius:10px;padding:10px;text-align:center;"><div style="color:#6b7280;font-size:11px;">BTTS</div><div style="color:{btts_c};font-weight:800;font-size:1.3rem;">{btts}%</div></div>', unsafe_allow_html=True)
            with pc2:
                o25_c = _prob_color(pred["over25_prob"])
                st.markdown(f'<div style="background:#0a0e1a;border-radius:10px;padding:10px;text-align:center;"><div style="color:#6b7280;font-size:11px;">Over 2.5</div><div style="color:{o25_c};font-weight:800;font-size:1.3rem;">{o25}%</div></div>', unsafe_allow_html=True)
            with pc3:
                cs_c = _prob_color(pred["cs_home_prob"])
                st.markdown(f'<div style="background:#0a0e1a;border-radius:10px;padding:10px;text-align:center;"><div style="color:#6b7280;font-size:11px;">{home[:8]} CS</div><div style="color:{cs_c};font-weight:800;font-size:1.3rem;">{csh}%</div></div>', unsafe_allow_html=True)
            with pc4:
                corn_c = _prob_color(pred.get("corners_over85_prob", 0.55))
                st.markdown(f'<div style="background:#0a0e1a;border-radius:10px;padding:10px;text-align:center;"><div style="color:#6b7280;font-size:11px;">Corners 8.5+</div><div style="color:{corn_c};font-weight:800;font-size:1.3rem;">{int(pred.get("corners_over85_prob",0.55)*100)}%</div></div>', unsafe_allow_html=True)

            h2h_total = h2h["total"]
            h2h_hw = h2h["team1_wins"]; h2h_draw = h2h["draws"]; h2h_aw = h2h["team2_wins"]
            st.markdown(f"""
            <div style="margin-top:10px;background:#0a0e1a;border-radius:10px;padding:10px;font-size:12px;">
              <span style="color:#6b7280;font-weight:700;">H2H ({h2h_total} games):</span>
              <span style="color:#00ff88;font-weight:700;margin-left:8px;">{home}: {h2h_hw}W</span>
              <span style="color:#fbbf24;margin-left:8px;">Draw: {h2h_draw}</span>
              <span style="color:#ff4444;margin-left:8px;">{away}: {h2h_aw}W</span>
              <span style="color:#6b7280;margin-left:8px;">Avg goals: {h2h['avg_goals_per_match']}/game · BTTS: {h2h['btts_pct']}% historically</span>
            </div>
            """, unsafe_allow_html=True)

# ── TAB 2: Player Props ───────────────────────────────────────────────────────
with tab2:
    st.markdown('<div class="section-header">2025/26 Player Props</div>', unsafe_allow_html=True)

    prop_cols = st.columns(3)
    for i, player in enumerate(TOP_PLAYERS[:12]):
        xg   = player.get("xg_per90", 0.4)
        sr   = player.get("score_rate", 0.4)
        ar   = player.get("assist_rate", 0.3)
        hot  = " 🔥" if sr >= 0.6 else ""

        with prop_cols[i % 3]:
            st.markdown(f"""
            <div class="player-card">
              <div style="font-size:15px;font-weight:800;color:#f0f4ff;margin-bottom:2px;">{player['name']}{hot}</div>
              <div style="font-size:11px;color:#6b7280;margin-bottom:10px;">{player['team']} · {player['position']} · {player.get('country','?')}</div>
              <div style="display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-bottom:10px;">
                <div style="background:#0a0e1a;border-radius:8px;padding:8px;text-align:center;">
                  <div style="color:#6b7280;font-size:10px;">xG / 90</div>
                  <div style="color:#00ff88;font-weight:800;font-size:16px;">{xg:.2f}</div>
                </div>
                <div style="background:#0a0e1a;border-radius:8px;padding:8px;text-align:center;">
                  <div style="color:#6b7280;font-size:10px;">Score Rate</div>
                  <div style="color:#fbbf24;font-weight:700;">{int(sr*100)}%</div>
                </div>
              </div>
              <div style="font-size:11px;font-weight:700;color:#6b7280;margin-bottom:6px;">Prop Lines:</div>
              <div style="display:grid;grid-template-columns:1fr 1fr;gap:4px;font-size:11px;">
                <div style="display:flex;justify-content:space-between;background:#0a0e1a;padding:5px 8px;border-radius:6px;">
                  <span style="color:#6b7280;">Anytime scorer</span>
                  <span style="color:{_prob_color(sr)};font-weight:700;">{int(sr*100)}%</span>
                </div>
                <div style="display:flex;justify-content:space-between;background:#0a0e1a;padding:5px 8px;border-radius:6px;">
                  <span style="color:#6b7280;">Assist</span>
                  <span style="color:{_prob_color(ar)};font-weight:700;">{int(ar*100)}%</span>
                </div>
                <div style="display:flex;justify-content:space-between;background:#0a0e1a;padding:5px 8px;border-radius:6px;">
                  <span style="color:#6b7280;">G or A</span>
                  <span style="color:{_prob_color(min(1,sr+ar))};font-weight:700;">{min(99,int((sr+ar*0.6)*100))}%</span>
                </div>
                <div style="display:flex;justify-content:space-between;background:#0a0e1a;padding:5px 8px;border-radius:6px;">
                  <span style="color:#6b7280;">2+ Shots SoT</span>
                  <span style="color:{_prob_color(xg*1.2)};font-weight:700;">{min(95,int(xg*120))}%</span>
                </div>
              </div>
            </div>
            """, unsafe_allow_html=True)

            with st.expander(f"📊 {player['name'].split()[0]} last 10"):
                hist = get_player_stats(player["name"], 10)
                st.dataframe(hist[["Match #","Opponent","Goals","xG","Shots","SoT","Assists"]].style.background_gradient(
                    subset=["xG"], cmap="RdYlGn"), use_container_width=True, hide_index=True)

# ── TAB 3: League Table ───────────────────────────────────────────────────────
with tab3:
    st.markdown(f'<div class="section-header">{sel_league} Table 2025/26</div>', unsafe_allow_html=True)
    table = get_league_table(sel_league)
    st.dataframe(table.style.background_gradient(subset=["Pts"], cmap="RdYlGn"),
                 use_container_width=True, hide_index=True)

# ── TAB 4: xG Analysis ────────────────────────────────────────────────────────
with tab4:
    st.markdown('<div class="section-header">xG Leaderboard 2025/26</div>', unsafe_allow_html=True)

    xg_data = sorted(TOP_PLAYERS, key=lambda p: p.get("xg_per90", 0), reverse=True)[:10]
    names = [p["name"].split()[-1] for p in xg_data]
    xg_vals = [p["xg_per90"] for p in xg_data]
    sr_vals = [p["score_rate"] for p in xg_data]

    fig = go.Figure()
    fig.add_trace(go.Bar(name="xG / 90", x=names, y=xg_vals, marker_color="#00ff88"))
    fig.add_trace(go.Scatter(name="Score Rate", x=names, y=sr_vals, mode="lines+markers",
                             line=dict(color="#fbbf24", width=2), marker=dict(size=8)))
    fig.update_layout(
        barmode="group", paper_bgcolor="#111827", plot_bgcolor="#111827",
        font=dict(color="#f0f4ff"), legend=dict(orientation="h", y=1.05),
        margin=dict(l=20, r=20, t=20, b=40), height=340,
        xaxis=dict(gridcolor="#1f2937"), yaxis=dict(gridcolor="#1f2937"),
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    st.markdown('<div class="section-header">Top Strikers — Key Stats</div>', unsafe_allow_html=True)
    fwd_cols = st.columns(4)
    fwds = [p for p in TOP_PLAYERS if p["position"] == "FW"][:4]
    for i, p in enumerate(fwds):
        with fwd_cols[i]:
            xg = p["xg_per90"]; sr = p["score_rate"]; ar = p["assist_rate"]
            st.markdown(f"""
            <div class="sgp-card" style="text-align:center;padding:16px;">
              <div style="font-size:14px;font-weight:800;color:#f0f4ff;">{p['name']}</div>
              <div style="font-size:11px;color:#6b7280;margin-bottom:10px;">{p['team']}</div>
              <div style="font-size:2rem;font-weight:900;color:#00ff88;">{xg:.2f}</div>
              <div style="font-size:10px;color:#6b7280;margin-bottom:8px;">xG per 90 mins</div>
              <div style="font-size:12px;color:#fbbf24;font-weight:700;">Scores {int(sr*100)}% of games</div>
              <div style="font-size:11px;color:#6b7280;">Assists {int(ar*100)}% of games</div>
            </div>
            """, unsafe_allow_html=True)
