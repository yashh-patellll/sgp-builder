"""
Page 6: Arbitrage Finder
Guaranteed profit by backing both sides across sportsbooks.
"""
import streamlit as st
import sys, os, random, time
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from utils.styles import apply_dark_theme
from utils.database import init_database, log_affiliate_click, get_affiliate_stats
from utils.ev_calculator import american_to_decimal, decimal_to_american

st.set_page_config(page_title="Arbitrage Finder · SportsBet AI", page_icon="🎯", layout="wide")
apply_dark_theme()
init_database()

# ── Affiliate links — replace with your actual affiliate URLs ────────────────────
AFFILIATE_URLS: dict[str, str] = {
    "DraftKings": "#dk",    # → your DraftKings affiliate link
    "FanDuel":    "#fd",    # → your FanDuel affiliate link
    "BetMGM":     "#mgm",   # → your BetMGM affiliate link
    "Caesars":    "#cae",   # → your Caesars affiliate link
    "bet365":     "#b365",  # → your bet365 affiliate link
    "PointsBet":  "#pb",    # → your PointsBet affiliate link
}


def _fmt(o: int) -> str:
    return f"+{o}" if o > 0 else str(o)


def arb_stakes(total: float, dec_a: float, dec_b: float) -> tuple[float, float, float]:
    """Return (stake_a, stake_b, guaranteed_profit) for an equal-return arb."""
    stake_a = total * dec_b / (dec_a + dec_b)
    stake_b = total - stake_a
    profit  = stake_a * dec_a - total
    return round(stake_a, 2), round(stake_b, 2), round(profit, 2)


def get_opportunities() -> list[dict]:
    """Return mock arb / near-arb opportunities with time-based variation."""
    random.seed(int(time.time()) // 600)  # Refreshes every 10 min

    base = [
        {
            "event": "Lakers vs Celtics", "sport": "🏀 NBA", "market": "Moneyline",
            "side_a": {"name": "Lakers",  "book": "FanDuel",    "odds": -105},
            "side_b": {"name": "Celtics", "book": "DraftKings", "odds": +110},
        },
        {
            "event": "Man City vs Arsenal", "sport": "⚽ Soccer", "market": "Moneyline",
            "side_a": {"name": "Man City", "book": "BetMGM",  "odds": +120},
            "side_b": {"name": "Arsenal",  "book": "Caesars", "odds": -102},
        },
        {
            "event": "Warriors vs Nuggets", "sport": "🏀 NBA", "market": "Spread -2.5",
            "side_a": {"name": "Warriors -2.5", "book": "bet365",    "odds": +100},
            "side_b": {"name": "Nuggets +2.5",  "book": "PointsBet", "odds": -104},
        },
        {
            "event": "India vs Australia", "sport": "🏏 Cricket", "market": "Match Winner",
            "side_a": {"name": "India",     "book": "bet365",  "odds": +115},
            "side_b": {"name": "Australia", "book": "BetMGM",  "odds": -108},
        },
        {
            "event": "Djokovic vs Alcaraz", "sport": "🎾 Tennis", "market": "Match Winner",
            "side_a": {"name": "Djokovic", "book": "FanDuel",    "odds": -120},
            "side_b": {"name": "Alcaraz",  "book": "DraftKings", "odds": +128},
        },
        {
            "event": "Chiefs vs Eagles", "sport": "🏈 NFL", "market": "Moneyline",
            "side_a": {"name": "Chiefs", "book": "Caesars", "odds": -110},
            "side_b": {"name": "Eagles", "book": "bet365",  "odds": +115},
        },
        {
            "event": "Curry 30+ Pts", "sport": "🏀 NBA", "market": "Player Prop",
            "side_a": {"name": "Over 29.5",  "book": "DraftKings", "odds": +105},
            "side_b": {"name": "Under 29.5", "book": "FanDuel",    "odds": -106},
        },
    ]

    results = []
    for opp in base:
        oa = opp["side_a"]["odds"] + random.choice([-10, -5, 0, 0, 5, 10])
        ob = opp["side_b"]["odds"] + random.choice([-10, -5, 0, 0, 5, 10])
        dec_a = american_to_decimal(oa)
        dec_b = american_to_decimal(ob)
        total_implied = 1 / dec_a + 1 / dec_b
        profit_pct = round((1 - total_implied) * 100, 2)

        r = dict(opp)
        r["side_a"] = dict(opp["side_a"]); r["side_a"]["odds"] = oa
        r["side_b"] = dict(opp["side_b"]); r["side_b"]["odds"] = ob
        r["profit_pct"] = profit_pct
        r["is_arb"]     = profit_pct > 0
        r["total_implied_pct"] = round(total_implied * 100, 2)
        results.append(r)

    results.sort(key=lambda x: x["profit_pct"], reverse=True)
    return results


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
    min_profit = st.slider("Min Profit %", -5.0, 5.0, -2.0, 0.5,
                           help="Set to 0 to show only true arbs; lower to see near-arbs")
    arb_stake  = st.number_input("Total Stake ($)", min_value=50, max_value=10000, value=200, step=50)
    sport_f    = st.selectbox("Sport Filter", ["All", "🏀 NBA", "⚽ Soccer", "🏏 Cricket", "🎾 Tennis", "🏈 NFL"])

# ── Header ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="margin-bottom:20px;">
  <div style="font-size:1.8rem;font-weight:800;color:#f0f4ff;">🎯 Arbitrage Finder</div>
  <div style="color:#6b7280;font-size:14px;margin-top:4px;">
    Guaranteed profit · Back both sides across books · Risk-free returns
  </div>
</div>
""", unsafe_allow_html=True)

with st.expander("ℹ️ How arbitrage betting works"):
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("""
        **What is it?**
        When the combined implied probabilities from two different books fall below 100%,
        you can stake specific amounts on each side and **profit regardless of outcome**.

        **Example:**
        - FanDuel: Lakers Win at **-105** → implied 51.2%
        - DraftKings: Celtics Win at **+110** → implied 47.6%
        - Total: **98.8%** (< 100%) → **1.2% guaranteed profit**
        """)
    with c2:
        st.markdown("""
        **On a $200 stake:**
        - Bet $97.56 on Lakers at -105 → if Lakers win: $93.00 profit
        - Bet $102.44 on Celtics at +110 → if Celtics win: $112.68 profit
        - Either way: net **~$2.40 profit** guaranteed

        **Key rules:**
        ✅ Act fast — lines move quickly
        ✅ Have accounts on multiple books
        ✅ Margins are small — size up for meaningful profit
        """)

st.divider()

# ── Opportunities ────────────────────────────────────────────────────────────────
opportunities = get_opportunities()
filtered      = [o for o in opportunities
                 if o["profit_pct"] >= min_profit
                 and (sport_f == "All" or o["sport"] == sport_f)]

arb_opps  = [o for o in filtered if o["is_arb"]]
near_opps = [o for o in filtered if not o["is_arb"]]

m1, m2, m3, m4 = st.columns(4)
m1.metric("True Arbs",        len(arb_opps))
m2.metric("Near-Arb Spots",   len(near_opps))
m3.metric("Best Margin",      f"+{max(o['profit_pct'] for o in opportunities):.2f}%" if opportunities else "—")
m4.metric("Worst Overround",  f"{min(o['total_implied_pct'] for o in opportunities):.1f}%" if opportunities else "—")

st.markdown("<br>", unsafe_allow_html=True)


def render_opportunity(opp: dict, stake: float):
    dec_a = american_to_decimal(opp["side_a"]["odds"])
    dec_b = american_to_decimal(opp["side_b"]["odds"])
    s_a, s_b, profit = arb_stakes(stake, dec_a, dec_b)

    pct      = opp["profit_pct"]
    is_arb   = opp["is_arb"]
    bg       = "rgba(63,185,80,0.06)"  if is_arb else "#111827"
    border   = "rgba(63,185,80,0.3)"   if is_arb else "#30363d"
    pct_col  = "#00ff88" if pct > 0 else "#fbbf24" if pct > -2 else "#6b7280"
    pct_txt  = f"✅ +{pct:.2f}% guaranteed" if is_arb else f"⚠️ {pct:.2f}% (near-arb)"

    book_a = opp["side_a"]["book"]
    book_b = opp["side_b"]["book"]

    implied_display = opp["total_implied_pct"]
    savings_str = ""
    if is_arb:
        profit_on_100 = round((american_to_decimal(opp["side_a"]["odds"]) - 1) * (stake * dec_b / (dec_a + dec_b)) - 0, 2)
        savings_str = f"You'd leave ${abs(profit):.2f} on the table using the same book for both sides."

    st.markdown(f"""
    <div style="background:{bg};border:1px solid {border};border-radius:14px;
                padding:18px 20px;margin-bottom:14px;">
      <div style="display:flex;align-items:flex-start;justify-content:space-between;margin-bottom:14px;">
        <div>
          <div style="font-size:14px;font-weight:700;color:#f0f4ff;">{opp['sport']} · {opp['event']}</div>
          <div style="font-size:12px;color:#6b7280;margin-top:2px;">{opp['market']} · Overround: {implied_display:.1f}%</div>
        </div>
        <div style="text-align:right;">
          <div style="font-size:13px;font-weight:800;color:{pct_col};">{pct_txt}</div>
          <div style="font-size:11px;color:#6b7280;margin-top:2px;">on ${stake} total stake</div>
        </div>
      </div>

      <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:12px;">
        <div style="background:#0a0e1a;border:1px solid #30363d;border-radius:10px;padding:14px;">
          <div style="font-size:10px;color:#6b7280;font-weight:600;letter-spacing:1px;margin-bottom:6px;">SIDE A</div>
          <div style="font-size:13px;font-weight:700;color:#f0f4ff;">{opp['side_a']['name']}</div>
          <div style="margin-top:4px;">
            <span style="font-size:12px;color:#6b7280;">{book_a} · </span>
            <span style="font-size:14px;font-weight:700;color:#58a6ff;">{_fmt(opp['side_a']['odds'])}</span>
          </div>
          <div style="margin-top:8px;font-size:13px;font-weight:700;color:#00d4aa;">Stake: ${s_a}</div>
        </div>
        <div style="background:#0a0e1a;border:1px solid #30363d;border-radius:10px;padding:14px;">
          <div style="font-size:10px;color:#6b7280;font-weight:600;letter-spacing:1px;margin-bottom:6px;">SIDE B</div>
          <div style="font-size:13px;font-weight:700;color:#f0f4ff;">{opp['side_b']['name']}</div>
          <div style="margin-top:4px;">
            <span style="font-size:12px;color:#6b7280;">{book_b} · </span>
            <span style="font-size:14px;font-weight:700;color:#58a6ff;">{_fmt(opp['side_b']['odds'])}</span>
          </div>
          <div style="margin-top:8px;font-size:13px;font-weight:700;color:#00d4aa;">Stake: ${s_b}</div>
        </div>
      </div>

      <div style="background:#0a0e1a;border-radius:8px;padding:10px 14px;
                  display:flex;align-items:center;justify-content:space-between;">
        <div style="font-size:12px;color:#6b7280;">
          Total in: <strong style="color:#f0f4ff;">${stake}</strong>
          {'  ·  ' + savings_str if savings_str else ''}
        </div>
        <div style="font-size:14px;font-weight:800;color:{'#00ff88' if is_arb else '#fbbf24'};">
          {'✅' if is_arb else '⚠️'} ${abs(profit):.2f} {'profit' if is_arb else 'loss'}
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    if is_arb:
        ca, cb, _ = st.columns([1, 1, 2])
        url_a = AFFILIATE_URLS.get(book_a, "#")
        url_b = AFFILIATE_URLS.get(book_b, "#")
        with ca:
            if st.button(f"Bet on {book_a} →", key=f"aff_a_{opp['event']}_{book_a}",
                         use_container_width=True):
                log_affiliate_click(book_a, "arbitrage_finder")
                st.markdown(
                    f'<meta http-equiv="refresh" content="0; url={url_a}">',
                    unsafe_allow_html=True,
                )
        with cb:
            if st.button(f"Bet on {book_b} →", key=f"aff_b_{opp['event']}_{book_b}",
                         use_container_width=True):
                log_affiliate_click(book_b, "arbitrage_finder")
                st.markdown(
                    f'<meta http-equiv="refresh" content="0; url={url_b}">',
                    unsafe_allow_html=True,
                )


# ── True arbs ────────────────────────────────────────────────────────────────────
if arb_opps:
    st.markdown('<div class="section-header">🔥 Active Arbitrage Opportunities</div>',
                unsafe_allow_html=True)
    for opp in arb_opps:
        render_opportunity(opp, arb_stake)
else:
    st.markdown("""
    <div style="background:#111827;border:1px dashed #00ff88;border-radius:12px;
                padding:20px;text-align:center;margin-bottom:20px;">
      <div style="color:#00ff88;font-size:13px;font-weight:600;">
        No true arbs at the moment — lower the Min Profit % slider or check back soon
      </div>
    </div>
    """, unsafe_allow_html=True)

# ── Near-arbs ────────────────────────────────────────────────────────────────────
if near_opps:
    st.markdown('<div class="section-header">⚠️ Near-Arb — Monitor These Lines</div>',
                unsafe_allow_html=True)
    st.caption("These don't guarantee profit yet, but the overround is low. Watch for further movement.")
    for opp in near_opps:
        render_opportunity(opp, arb_stake)

# ── Affiliate click stats ─────────────────────────────────────────────────────────
st.divider()
with st.expander("📊 Affiliate Click Stats (internal)", expanded=False):
    stats = get_affiliate_stats()
    if stats.empty:
        st.caption("No clicks recorded yet.")
    else:
        st.dataframe(stats, use_container_width=True, hide_index=True)
