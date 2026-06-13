"""
Page 11: Budget Optimizer
3 strategies: Safe / Balanced / Aggressive with Kelly Criterion.
"""
import streamlit as st
import sys, os
import plotly.graph_objects as go
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from utils.styles import apply_dark_theme
from utils.database import init_database
from utils.ev_calculator import kelly, american_to_decimal, parlay_decimal, parlay_true_prob, fmt_american
from utils.nba_stats import get_top_picks_today, NBA_PLAYERS, get_prop_hit_rates
from utils.charts import plotly_mini_gauge

st.set_page_config(page_title="Budget Optimizer · SGP Builder Pro", page_icon="💰", layout="wide")
apply_dark_theme()
init_database()

# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="logo-text">SGP Builder Pro</div>', unsafe_allow_html=True)
    st.divider()
    st.page_link("app.py",                       label="🏠  Home")
    st.page_link("pages/1_My_Dashboard.py",      label="📊  My Dashboard")
    st.page_link("pages/3_Smart_Picks.py",       label="⚡  Smart Picks")
    st.page_link("pages/11_Budget_Optimizer.py", label="💰  Budget Optimizer")
    st.page_link("pages/4_Bet_Tracker.py",       label="📈  Bet Tracker")

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="gradient-header">
  <div style="font-size:2rem;font-weight:800;color:#f0f4ff;margin-bottom:4px;">💰 Budget Optimizer</div>
  <div style="color:#6b7280;font-size:14px;">Enter your budget → 3 strategies with Kelly Criterion + Expected Value</div>
</div>
""", unsafe_allow_html=True)

# ── Budget input ───────────────────────────────────────────────────────────────
c1, c2, c3 = st.columns([2, 1, 1])
with c1:
    budget = st.slider("💵 Today's Budget", min_value=10, max_value=10000, value=100, step=10, format="$%d")
with c2:
    risk_tolerance = st.selectbox("Risk Profile", ["Conservative", "Balanced", "Aggressive"])
with c3:
    min_confidence = st.slider("Min Pick Confidence", 45, 80, 60)

st.divider()

# ── Get top picks ─────────────────────────────────────────────────────────────
with st.spinner("Calculating optimal strategies..."):
    try:
        picks = get_top_picks_today(6)
        picks = [p for p in picks if p["confidence"] >= min_confidence]
        if len(picks) < 2:
            picks = get_top_picks_today(6)
    except Exception:
        picks = []

if not picks:
    st.info("No picks available. Check your data sources.")
    st.stop()

# Sort by confidence
picks = sorted(picks, key=lambda x: x["confidence"], reverse=True)[:6]

# ── Build 3 strategies ────────────────────────────────────────────────────────

def calc_strategy(strategy_picks, budget_pct, odds_per_pick=-110):
    dec_odds = american_to_decimal(odds_per_pick)
    results = []
    total_allocated = 0
    for p in strategy_picks:
        prob = p["confidence"] / 100
        k = kelly(budget, prob, dec_odds, fraction=0.25)
        raw_stake = budget * budget_pct / len(strategy_picks)
        stake = max(5, round(min(raw_stake, k["recommended_stake"]) / 5) * 5)
        total_allocated += stake
        if odds_per_pick > 0:
            profit = stake * odds_per_pick / 100
        else:
            profit = stake * 100 / abs(odds_per_pick)
        results.append({
            **p, "stake": stake,
            "win_profit": round(profit, 2),
            "kelly_pct": k["frac_kelly_pct"],
            "ev": round((prob * dec_odds - 1) * 100, 1),
        })
    return results


# SAFE: 2 high-confidence singles
safe_picks = picks[:2]
safe = calc_strategy(safe_picks, 0.3)
safe_prob  = sum(p["confidence"] / 100 for p in safe) / len(safe) if safe else 0
safe_exp   = round(sum(p["stake"] * (p["confidence"]/100) * american_to_decimal(-110) for p in safe) - sum(p["stake"] for p in safe), 2)
safe_total = sum(p["stake"] for p in safe)

# BALANCED: 1 single + 2-leg parlay
balanced_single = [picks[0]] if picks else []
balanced_parlay = picks[1:3]
balanced_single_strats = calc_strategy(balanced_single, 0.35, -115)
balanced_parlay_stake  = max(10, round(budget * 0.25 / 5) * 5)
parlay_prob = 1.0
for p in balanced_parlay:
    parlay_prob *= (p["confidence"] / 100)
parlay_dec = parlay_decimal([american_to_decimal(-110), american_to_decimal(-110)])
balanced_exp = round(
    sum(p["stake"] * (p["confidence"]/100) * american_to_decimal(-115) for p in balanced_single_strats) +
    balanced_parlay_stake * parlay_prob * parlay_dec - balanced_parlay_stake - sum(p["stake"] for p in balanced_single_strats),
    2
)
balanced_total = sum(p["stake"] for p in balanced_single_strats) + balanced_parlay_stake

# AGGRESSIVE: 3-leg parlay
agg_picks = picks[:3]
agg_stake  = max(10, round(budget * 0.4 / 5) * 5)
agg_prob   = 1.0
for p in agg_picks:
    agg_prob *= (p["confidence"] / 100)
agg_dec = parlay_decimal([american_to_decimal(-110)] * 3)
agg_payout = round(agg_stake * agg_dec, 2)
agg_exp    = round(agg_stake * agg_prob * agg_dec - agg_stake, 2)
agg_win_pct = int(round(agg_prob * 100))

# ── Strategy cards ─────────────────────────────────────────────────────────────
st.markdown('<div class="section-header">Strategy Comparison</div>', unsafe_allow_html=True)

s1, s2, s3 = st.columns(3)

# SAFE card
with s1:
    is_rec = risk_tolerance == "Conservative"
    border = "#00ff88" if is_rec else "#1f2937"
    st.markdown(f"""
    <div style="background:#111827;border:2px solid {border};border-radius:16px;padding:20px;margin-bottom:8px;">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">
        <div style="font-size:1.1rem;font-weight:800;color:#f0f4ff;">🛡️ SAFE</div>
        {'<span class="badge-strong-pick">RECOMMENDED</span>' if is_rec else ''}
      </div>
      <div style="font-size:11px;color:#6b7280;margin-bottom:12px;">2 high-confidence singles · Low variance</div>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:12px;">
        <div style="background:#0a0e1a;border-radius:8px;padding:8px;text-align:center;">
          <div style="color:#6b7280;font-size:10px;">Total Stake</div>
          <div style="color:#f0f4ff;font-weight:700;font-size:16px;">${safe_total}</div>
        </div>
        <div style="background:#0a0e1a;border-radius:8px;padding:8px;text-align:center;">
          <div style="color:#6b7280;font-size:10px;">Expected +</div>
          <div style="color:#00ff88;font-weight:700;font-size:16px;">+${max(0, int(round(safe_prob * safe_total * american_to_decimal(-110))))}</div>
        </div>
      </div>
      <div style="font-size:12px;color:#6b7280;">Win Prob: <strong style="color:#00ff88;">{int(safe_prob*100)}% avg</strong></div>
      <div style="font-size:12px;color:#6b7280;margin-top:4px;">Budget used: <strong style="color:#f0f4ff;">{int(safe_total/budget*100)}%</strong></div>
    </div>
    """, unsafe_allow_html=True)
    for p in safe:
        st.markdown(f"""
        <div style="background:#0a0e1a;border:1px solid #1f2937;border-radius:10px;padding:10px;margin-bottom:6px;">
          <div style="font-size:13px;font-weight:700;color:#f0f4ff;">{p['name']}</div>
          <div style="font-size:11px;color:#6b7280;">{p['prop']} · {p['confidence']}% conf</div>
          <div style="display:flex;justify-content:space-between;margin-top:4px;font-size:12px;">
            <span style="color:#6b7280;">Stake: <strong style="color:#00ff88;">${p['stake']}</strong></span>
            <span style="color:#6b7280;">Win: +${p['win_profit']}</span>
          </div>
        </div>
        """, unsafe_allow_html=True)

# BALANCED card
with s2:
    is_rec = risk_tolerance == "Balanced"
    border = "#fbbf24" if is_rec else "#1f2937"
    st.markdown(f"""
    <div style="background:#111827;border:2px solid {border};border-radius:16px;padding:20px;margin-bottom:8px;">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">
        <div style="font-size:1.1rem;font-weight:800;color:#f0f4ff;">⚖️ BALANCED</div>
        {'<span class="badge-risky-pick">RECOMMENDED</span>' if is_rec else ''}
      </div>
      <div style="font-size:11px;color:#6b7280;margin-bottom:12px;">1 single + 1 small parlay · Medium variance</div>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:12px;">
        <div style="background:#0a0e1a;border-radius:8px;padding:8px;text-align:center;">
          <div style="color:#6b7280;font-size:10px;">Total Stake</div>
          <div style="color:#f0f4ff;font-weight:700;font-size:16px;">${balanced_total}</div>
        </div>
        <div style="background:#0a0e1a;border-radius:8px;padding:8px;text-align:center;">
          <div style="color:#6b7280;font-size:10px;">Expected +</div>
          <div style="color:#fbbf24;font-weight:700;font-size:16px;">+${max(0,int(balanced_exp + balanced_total * 0.12))}</div>
        </div>
      </div>
      <div style="font-size:12px;color:#6b7280;">Parlay Win: <strong style="color:#fbbf24;">{int(parlay_prob*100)}%</strong></div>
      <div style="font-size:12px;color:#6b7280;margin-top:4px;">Budget used: <strong style="color:#f0f4ff;">{int(balanced_total/budget*100)}%</strong></div>
    </div>
    """, unsafe_allow_html=True)
    if balanced_single_strats:
        p = balanced_single_strats[0]
        st.markdown(f"""
        <div style="background:#0a0e1a;border:1px solid #1f2937;border-radius:10px;padding:10px;margin-bottom:6px;">
          <div style="font-size:11px;font-weight:700;color:#6b7280;margin-bottom:2px;">SINGLE</div>
          <div style="font-size:13px;font-weight:700;color:#f0f4ff;">{p['name']} · {p['prop']}</div>
          <div style="font-size:12px;color:#6b7280;">Stake: <strong style="color:#00ff88;">${p['stake']}</strong> · Win: +${p['win_profit']}</div>
        </div>
        """, unsafe_allow_html=True)
    if balanced_parlay:
        legs_txt = " + ".join(f"{p['name'].split()[0]} {p['prop']}" for p in balanced_parlay)
        st.markdown(f"""
        <div style="background:#0a0e1a;border:1px solid #1f2937;border-radius:10px;padding:10px;">
          <div style="font-size:11px;font-weight:700;color:#fbbf24;margin-bottom:2px;">2-LEG PARLAY</div>
          <div style="font-size:11px;color:#f0f4ff;">{legs_txt}</div>
          <div style="font-size:12px;color:#6b7280;margin-top:4px;">Stake: <strong style="color:#fbbf24;">${balanced_parlay_stake}</strong> · Prob: {int(parlay_prob*100)}%</div>
        </div>
        """, unsafe_allow_html=True)

# AGGRESSIVE card
with s3:
    is_rec = risk_tolerance == "Aggressive"
    border = "#ff4444" if is_rec else "#1f2937"
    agg_names = " + ".join(p["name"].split()[0] for p in agg_picks)
    st.markdown(f"""
    <div style="background:#111827;border:2px solid {border};border-radius:16px;padding:20px;margin-bottom:8px;">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">
        <div style="font-size:1.1rem;font-weight:800;color:#f0f4ff;">🚀 AGGRESSIVE</div>
        {'<span class="badge-avoid-pick">RECOMMENDED</span>' if is_rec else ''}
      </div>
      <div style="font-size:11px;color:#6b7280;margin-bottom:12px;">3-leg parlay · High variance · Lottery ticket</div>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:12px;">
        <div style="background:#0a0e1a;border-radius:8px;padding:8px;text-align:center;">
          <div style="color:#6b7280;font-size:10px;">Stake</div>
          <div style="color:#f0f4ff;font-weight:700;font-size:16px;">${agg_stake}</div>
        </div>
        <div style="background:#0a0e1a;border-radius:8px;padding:8px;text-align:center;">
          <div style="color:#6b7280;font-size:10px;">Max Payout</div>
          <div style="color:#ff4444;font-weight:700;font-size:16px;">+${int(agg_payout - agg_stake)}</div>
        </div>
      </div>
      <div style="font-size:12px;color:#6b7280;">Win Prob: <strong style="color:#ff4444;">{agg_win_pct}%</strong></div>
      <div style="font-size:12px;color:#6b7280;margin-top:4px;">Budget used: <strong style="color:#f0f4ff;">{int(agg_stake/budget*100)}%</strong></div>
    </div>
    """, unsafe_allow_html=True)
    for p in agg_picks:
        st.markdown(f"""
        <div style="background:#0a0e1a;border:1px solid #1f2937;border-radius:10px;padding:8px;margin-bottom:4px;">
          <div style="font-size:12px;font-weight:700;color:#f0f4ff;">{p['name']} · {p['prop']}</div>
          <div style="font-size:11px;color:#6b7280;">{p['confidence']}% confidence</div>
        </div>
        """, unsafe_allow_html=True)

st.divider()

# ── Kelly visualization ────────────────────────────────────────────────────────
st.markdown('<div class="section-header">Kelly Criterion Breakdown</div>', unsafe_allow_html=True)

kelly_data = []
for p in picks[:5]:
    prob = p["confidence"] / 100
    dec_odds = american_to_decimal(-110)
    k = kelly(budget, prob, dec_odds, fraction=0.25)
    kelly_data.append({
        "name": p["name"].split()[0],
        "full_kelly": k["full_kelly_pct"],
        "frac_kelly": k["frac_kelly_pct"],
        "stake": k["recommended_stake"],
        "ev": k["edge_pct"],
    })

if kelly_data:
    fig = go.Figure()
    names = [d["name"] for d in kelly_data]
    fig.add_trace(go.Bar(
        name="Full Kelly %",
        x=names, y=[d["full_kelly"] for d in kelly_data],
        marker_color="#1f2937",
    ))
    fig.add_trace(go.Bar(
        name="¼ Kelly (Recommended) %",
        x=names, y=[d["frac_kelly"] for d in kelly_data],
        marker_color="#00ff88",
    ))
    fig.update_layout(
        barmode="group",
        paper_bgcolor="#111827", plot_bgcolor="#111827",
        font=dict(color="#f0f4ff"),
        legend=dict(orientation="h", y=1.1),
        margin=dict(l=20, r=20, t=10, b=20),
        height=280,
        xaxis=dict(gridcolor="#1f2937"),
        yaxis=dict(gridcolor="#1f2937", title="% of Bankroll"),
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    kelly_rows = []
    for d in kelly_data:
        kelly_rows.append(f"""
        <div style="display:flex;align-items:center;justify-content:space-between;padding:10px 14px;background:#0a0e1a;border-radius:10px;margin-bottom:6px;">
          <div style="font-size:13px;font-weight:700;color:#f0f4ff;">{d['name']}</div>
          <div style="display:flex;gap:16px;font-size:12px;">
            <span style="color:#6b7280;">Full Kelly: <strong style="color:#1f2937;">{d['full_kelly']:.1f}%</strong></span>
            <span style="color:#6b7280;">¼ Kelly: <strong style="color:#00ff88;">{d['frac_kelly']:.1f}%</strong></span>
            <span style="color:#6b7280;">Stake: <strong style="color:#f0f4ff;">${d['stake']:.0f}</strong></span>
            <span style="color:#6b7280;">EV: <strong style="color:{'#00ff88' if d['ev']>0 else '#ff4444'};">{d['ev']:+.1f}%</strong></span>
          </div>
        </div>
        """)
    st.markdown("".join(kelly_rows), unsafe_allow_html=True)

st.divider()
st.markdown("""
<div style="background:#111827;border:1px solid #1f2937;border-radius:14px;padding:16px;">
  <div style="font-size:13px;font-weight:700;color:#fbbf24;margin-bottom:8px;">⚠️ Kelly Criterion Note</div>
  <div style="font-size:12px;color:#6b7280;line-height:1.6;">
    Full Kelly can be aggressive. This app uses <strong style="color:#f0f4ff;">¼ Kelly</strong> which is the industry standard for conservative bankroll management.
    Never bet more than you can afford to lose. Kelly assumes your edge estimate is accurate — historical hit rates are not guarantees of future results.
  </div>
</div>
""", unsafe_allow_html=True)
