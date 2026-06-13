"""
Page 9: Cricket Deep Dive — IPL/T20/ODI/Test
2026 IPL season analysis with pitch reports, weather, fantasy points.
"""
import streamlit as st
import sys, os, random
import plotly.graph_objects as go
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from utils.styles import apply_dark_theme
from utils.database import init_database
from utils.cricket_stats import (
    BATTERS, BOWLERS, IPL_TEAMS, VENUES,
    get_player_batting_history, get_player_bowling_history,
    get_prop_hit_rates, get_bowling_prop_hit_rates,
    get_pitch_report, get_weather_impact, get_toss_impact,
    get_h2h_record, get_ipl_standings, get_upcoming_matches, get_fantasy_lineup,
)
from utils.charts import plotly_mini_gauge

st.set_page_config(page_title="Cricket Deep Dive · SGP Builder Pro", page_icon="🏏", layout="wide")
apply_dark_theme()
init_database()

def _prob_color(p): return "#00ff88" if p >= 0.65 else "#fbbf24" if p >= 0.45 else "#ff4444"

# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="logo-text">SGP Builder Pro</div>', unsafe_allow_html=True)
    st.divider()
    st.page_link("app.py",                       label="🏠  Home")
    st.page_link("pages/3_Smart_Picks.py",       label="⚡  Smart Picks")
    st.page_link("pages/9_Cricket_Deep_Dive.py", label="🏏  Cricket Deep Dive")
    st.page_link("pages/10_Soccer_Deep_Dive.py", label="⚽  Soccer Deep Dive")

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="gradient-header">
  <div style="font-size:2rem;font-weight:800;color:#f0f4ff;margin-bottom:4px;">🏏 Cricket Deep Dive</div>
  <div style="color:#6b7280;font-size:14px;">IPL 2026 · Pitch reports · Weather · Fantasy projections · Prop analysis</div>
</div>
""", unsafe_allow_html=True)

# ── Match selector ─────────────────────────────────────────────────────────────
matches = get_upcoming_matches()
match_labels = [f"{m['match']} · {m.get('date','?')} · {m.get('format','T20')}" for m in matches]
sel_idx = st.selectbox("Select Match", range(len(match_labels)), format_func=lambda i: match_labels[i])
sel_match = matches[sel_idx]
venue = sel_match.get("venue", list(VENUES.keys())[0])

tab1, tab2, tab3, tab4, tab5 = st.tabs(["🏟️ Match Info", "🏏 Batting Props", "🎳 Bowling Props", "📊 Fantasy", "📈 Standings"])

# ── TAB 1: Match Info ─────────────────────────────────────────────────────────
with tab1:
    c1, c2, c3 = st.columns(3)

    pitch = get_pitch_report(venue)
    with c1:
        st.markdown(f"""
        <div class="sgp-card">
          <div style="font-size:12px;color:#6b7280;font-weight:700;letter-spacing:1px;text-transform:uppercase;">Pitch Report</div>
          <div style="font-size:1.2rem;font-weight:800;color:{pitch['color']};margin:8px 0;">{pitch['rating']}</div>
          <div style="font-size:12px;color:#6b7280;line-height:1.5;margin-bottom:8px;">{pitch['description']}</div>
          <div style="font-size:13px;font-weight:700;color:#f0f4ff;">{pitch['prediction']}</div>
          <div style="margin-top:8px;display:flex;gap:6px;flex-wrap:wrap;">
            <span class="stat-pill {'green-pill' if pitch['batting_friendly'] else 'red-pill'}">{'🏏 Bat-Friendly' if pitch['batting_friendly'] else '🎳 Bowl-Friendly'}</span>
            {'<span class="stat-pill yellow-pill">🌀 Spin</span>' if pitch.get('spin_assist') else ''}
            {'<span class="stat-pill teal-pill">💧 Dew</span>' if pitch.get('dew_factor') else ''}
          </div>
        </div>
        """, unsafe_allow_html=True)

    weather = get_weather_impact(venue)
    with c2:
        rain_color = "#ff4444" if weather["rain_chance"] > 25 else "#fbbf24" if weather["rain_chance"] > 10 else "#00ff88"
        st.markdown(f"""
        <div class="sgp-card">
          <div style="font-size:12px;color:#6b7280;font-weight:700;letter-spacing:1px;text-transform:uppercase;">Weather Report</div>
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:10px 0;font-size:12px;">
            <div><span style="color:#6b7280;">🌡️ Temp</span><br><strong style="color:#f0f4ff;">{weather['temp']}°C</strong></div>
            <div><span style="color:#6b7280;">💧 Humidity</span><br><strong style="color:#f0f4ff;">{weather['humidity']}%</strong></div>
            <div><span style="color:{rain_color};">🌧️ Rain</span><br><strong style="color:{rain_color};">{weather['rain_chance']}%</strong></div>
            <div><span style="color:#6b7280;">💨 Wind</span><br><strong style="color:#f0f4ff;">{weather['wind']} km/h</strong></div>
          </div>
          <div style="font-size:12px;padding:8px;background:#0a0e1a;border-radius:8px;color:#6b7280;">{weather['impact']}</div>
          <div style="margin-top:8px;font-size:11px;font-weight:700;color:{rain_color};">DLS Risk: {weather['dls_risk']}</div>
        </div>
        """, unsafe_allow_html=True)

    toss = get_toss_impact(venue)
    team1 = sel_match.get("home", "Team A")
    team2 = sel_match.get("away", "Team B")
    h2h = get_h2h_record(team1, team2)
    with c3:
        st.markdown(f"""
        <div class="sgp-card">
          <div style="font-size:12px;color:#6b7280;font-weight:700;letter-spacing:1px;text-transform:uppercase;">Toss Impact</div>
          <div style="font-size:1.1rem;font-weight:800;color:#00ff88;margin:8px 0;">{toss['recommended_choice']}</div>
          <div style="font-size:12px;color:#6b7280;margin-bottom:10px;">{toss['reason']}</div>
          <div style="display:flex;gap:8px;margin-bottom:10px;">
            <div style="flex:1;background:#0a0e1a;border-radius:8px;padding:8px;text-align:center;">
              <div style="color:#6b7280;font-size:10px;">Bat First Win%</div>
              <div style="color:#fbbf24;font-weight:700;">{toss['bat_first_win_pct']}%</div>
            </div>
            <div style="flex:1;background:#0a0e1a;border-radius:8px;padding:8px;text-align:center;">
              <div style="color:#6b7280;font-size:10px;">Field First Win%</div>
              <div style="color:#38bdf8;font-weight:700;">{toss['field_first_win_pct']}%</div>
            </div>
          </div>
          <div style="font-size:12px;color:#6b7280;font-weight:700;">H2H: {h2h['team1']} vs {h2h['team2']}</div>
          <div style="font-size:12px;color:#6b7280;">{h2h['team1']}: {h2h['team1_wins']}W · {h2h['team2']}: {h2h['team2_wins']}W · {h2h['total']} played</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown(f"""
    <div style="background:#111827;border:1px solid #1f2937;border-radius:12px;padding:12px 16px;font-size:13px;color:#6b7280;">
      📍 <strong style="color:#f0f4ff;">{venue}</strong> · Format: <strong style="color:#00ff88;">{sel_match.get('format','T20')}</strong> · {sel_match.get('date','?')} at {sel_match.get('time','?')}
    </div>
    """, unsafe_allow_html=True)

# ── TAB 2: Batting Props ──────────────────────────────────────────────────────
with tab2:
    st.markdown('<div class="section-header">2026 IPL Batting Props</div>', unsafe_allow_html=True)

    prop_cols_b = st.columns(3)
    for i, batter in enumerate(BATTERS[:9]):
        rates = get_prop_hit_rates(batter["name"])
        avg_runs = batter.get("avg_runs", 28)
        hit30 = batter.get("hit30", 0.5)
        hit50 = batter.get("hit50", 0.25)
        streak_icon = " 🔥" if hit30 >= 0.65 else " 🧊" if hit30 <= 0.35 else ""

        with prop_cols_b[i % 3]:
            st.markdown(f"""
            <div class="player-card">
              <div style="font-size:15px;font-weight:800;color:#f0f4ff;margin-bottom:2px;">{batter['name']}{streak_icon}</div>
              <div style="font-size:11px;color:#6b7280;margin-bottom:10px;">{batter['team']} · {batter.get('role','Batsman')} · SR {batter.get('strike_rate',145)}</div>
              <div style="display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-bottom:10px;font-size:12px;">
                <div style="background:#0a0e1a;border-radius:8px;padding:8px;text-align:center;">
                  <div style="color:#6b7280;font-size:10px;">Avg Runs</div>
                  <div style="color:#00ff88;font-weight:800;font-size:16px;">{avg_runs}</div>
                </div>
                <div style="background:#0a0e1a;border-radius:8px;padding:8px;text-align:center;">
                  <div style="color:#6b7280;font-size:10px;">30+ Rate</div>
                  <div style="color:#fbbf24;font-weight:700;">{int(hit30*100)}%</div>
                </div>
              </div>
              <div style="font-size:11px;font-weight:700;color:#6b7280;margin-bottom:6px;">Prop Hit Rates:</div>
              <div style="display:grid;grid-template-columns:1fr 1fr;gap:4px;font-size:11px;">
                <div style="display:flex;justify-content:space-between;background:#0a0e1a;padding:5px 8px;border-radius:6px;">
                  <span style="color:#6b7280;">20+ Runs</span>
                  <span style="color:{_prob_color(rates.get('runs_25+',0.5))};font-weight:700;">{int(rates.get('runs_15+',0.6)*100)}%</span>
                </div>
                <div style="display:flex;justify-content:space-between;background:#0a0e1a;padding:5px 8px;border-radius:6px;">
                  <span style="color:#6b7280;">30+ Runs</span>
                  <span style="color:{_prob_color(hit30)};font-weight:700;">{int(hit30*100)}%</span>
                </div>
                <div style="display:flex;justify-content:space-between;background:#0a0e1a;padding:5px 8px;border-radius:6px;">
                  <span style="color:#6b7280;">50+ Runs</span>
                  <span style="color:{_prob_color(hit50)};font-weight:700;">{int(hit50*100)}%</span>
                </div>
                <div style="display:flex;justify-content:space-between;background:#0a0e1a;padding:5px 8px;border-radius:6px;">
                  <span style="color:#6b7280;">1+ Six</span>
                  <span style="color:{_prob_color(rates.get('6s_1+',0.6))};font-weight:700;">{int(rates.get('6s_1+',0.65)*100)}%</span>
                </div>
              </div>
            </div>
            """, unsafe_allow_html=True)

            with st.expander("📊 Last 10 innings"):
                hist = get_player_batting_history(batter["name"], 10)
                st.dataframe(hist[["Match #","Opponent","Runs","Balls","SR","6s"]].style.background_gradient(
                    subset=["Runs"], cmap="RdYlGn"), use_container_width=True, hide_index=True)

# ── TAB 3: Bowling Props ──────────────────────────────────────────────────────
with tab3:
    st.markdown('<div class="section-header">2026 IPL Bowling Props</div>', unsafe_allow_html=True)

    prop_cols_w = st.columns(3)
    for i, bowler in enumerate(BOWLERS[:8]):
        rates = get_bowling_prop_hit_rates(bowler["name"])
        with prop_cols_w[i % 3]:
            wkts2_rate = bowler.get("hit2wkts", 0.5)
            avg_wkts   = bowler.get("avg_wickets", 2.0)
            avg_eco    = bowler.get("avg_economy", 8.0)

            st.markdown(f"""
            <div class="player-card">
              <div style="font-size:15px;font-weight:800;color:#f0f4ff;margin-bottom:2px;">{bowler['name']}</div>
              <div style="font-size:11px;color:#6b7280;margin-bottom:10px;">{bowler['team']} · {bowler.get('bowling_style','RF')}</div>
              <div style="display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-bottom:10px;">
                <div style="background:#0a0e1a;border-radius:8px;padding:8px;text-align:center;">
                  <div style="color:#6b7280;font-size:10px;">Avg Wkts</div>
                  <div style="color:#00ff88;font-weight:800;font-size:16px;">{avg_wkts}</div>
                </div>
                <div style="background:#0a0e1a;border-radius:8px;padding:8px;text-align:center;">
                  <div style="color:#6b7280;font-size:10px;">Avg Eco</div>
                  <div style="color:#fbbf24;font-weight:700;">{avg_eco}</div>
                </div>
              </div>
              <div style="font-size:11px;font-weight:700;color:#6b7280;margin-bottom:6px;">Wicket Props:</div>
              <div style="display:grid;grid-template-columns:1fr 1fr;gap:4px;font-size:11px;">
                <div style="display:flex;justify-content:space-between;background:#0a0e1a;padding:5px 8px;border-radius:6px;">
                  <span style="color:#6b7280;">1+ Wickets</span>
                  <span style="color:{_prob_color(rates.get('wkts_1+',0.7))};font-weight:700;">{int(rates.get('wkts_1+',0.75)*100)}%</span>
                </div>
                <div style="display:flex;justify-content:space-between;background:#0a0e1a;padding:5px 8px;border-radius:6px;">
                  <span style="color:#6b7280;">2+ Wickets</span>
                  <span style="color:{_prob_color(wkts2_rate)};font-weight:700;">{int(wkts2_rate*100)}%</span>
                </div>
                <div style="display:flex;justify-content:space-between;background:#0a0e1a;padding:5px 8px;border-radius:6px;">
                  <span style="color:#6b7280;">3+ Wickets</span>
                  <span style="color:{_prob_color(max(0,wkts2_rate-0.25))};font-weight:700;">{int(max(0,wkts2_rate-0.25)*100)}%</span>
                </div>
                <div style="display:flex;justify-content:space-between;background:#0a0e1a;padding:5px 8px;border-radius:6px;">
                  <span style="color:#6b7280;">Eco &lt; 8.5</span>
                  <span style="color:{_prob_color(rates.get('eco_<8.5',0.5))};font-weight:700;">{int(rates.get('eco_<8.5',0.5)*100)}%</span>
                </div>
              </div>
            </div>
            """, unsafe_allow_html=True)

# ── TAB 4: Fantasy ────────────────────────────────────────────────────────────
with tab4:
    st.markdown('<div class="section-header">Fantasy Cricket Projections</div>', unsafe_allow_html=True)

    team1 = sel_match.get("home", list(IPL_TEAMS.keys())[0])
    team2 = sel_match.get("away", list(IPL_TEAMS.keys())[1])

    col1, col2 = st.columns(2)
    for team, col in [(team1, col1), (team2, col2)]:
        lineup = get_fantasy_lineup(team)
        with col:
            st.markdown(f"**{team}**")
            for p in lineup[:6]:
                pts = p.get("expected_pts", 45)
                credits = p.get("credits", 9.0)
                sel_pct = p.get("sel_pct", "50%")
                pts_color = "#00ff88" if pts >= 65 else "#fbbf24" if pts >= 45 else "#ff4444"
                st.markdown(f"""
                <div style="background:#111827;border:1px solid #1f2937;border-radius:10px;padding:10px;margin-bottom:6px;display:flex;align-items:center;justify-content:space-between;">
                  <div>
                    <div style="font-size:13px;font-weight:700;color:#f0f4ff;">{p['name']}</div>
                    <div style="font-size:11px;color:#6b7280;">{p.get('role','?')} · {credits} credits · {sel_pct} sel</div>
                  </div>
                  <div style="text-align:right;">
                    <div style="font-size:16px;font-weight:800;color:{pts_color};">{pts:.0f}pts</div>
                    <div style="font-size:10px;color:#6b7280;">projected</div>
                  </div>
                </div>
                """, unsafe_allow_html=True)

# ── TAB 5: Standings ─────────────────────────────────────────────────────────
with tab5:
    st.markdown('<div class="section-header">2026 IPL Standings</div>', unsafe_allow_html=True)
    standings = get_ipl_standings()
    st.dataframe(standings.style.background_gradient(subset=["Pts"], cmap="RdYlGn"),
                 use_container_width=True, hide_index=False)
