"""
Page 4: Bet Tracker
Log bets, ROI chart over time, win rate by sport, best/worst bets.
"""
import streamlit as st
import sys, os
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from utils.styles import apply_dark_theme
from utils.database import (
    init_database, add_bet, settle_bet, get_all_bets,
    get_portfolio_summary, get_bets_by_sport, get_bankroll_history, get_pending_bets
)

st.set_page_config(page_title="Bet Tracker · SportsBet AI", page_icon="📈", layout="wide")
apply_dark_theme()
init_database()

BOOKS  = ["DraftKings", "FanDuel", "BetMGM", "Caesars", "bet365", "PointsBet", "Pinnacle"]
SPORTS = ["NBA", "NFL", "Cricket", "Soccer", "NHL", "Tennis", "Golf", "UFC", "F1"]
BET_TYPES = ["moneyline", "spread", "total", "player_prop", "sgp", "parlay", "futures"]

PLOTLY_LAYOUT = dict(
    plot_bgcolor="#0d1117",
    paper_bgcolor="#161b22",
    font=dict(color="#e6edf3", size=12),
    margin=dict(l=40, r=20, t=30, b=40),
    xaxis=dict(gridcolor="#21262d", showgrid=True),
    yaxis=dict(gridcolor="#21262d", showgrid=True),
)


# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="logo-text">SportsBet AI</div>', unsafe_allow_html=True)
    st.divider()
    st.page_link("app.py", label="Home", icon="🏠")
    st.page_link("pages/1_My_Dashboard.py", label="My Dashboard", icon="📊")
    st.page_link("pages/2_Parlay_Optimizer.py", label="Parlay Optimizer", icon="🔗")
    st.page_link("pages/3_Smart_Picks.py", label="Smart Picks", icon="⚡")
    st.page_link("pages/4_Bet_Tracker.py", label="Bet Tracker", icon="📈")

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="margin-bottom:24px;">
  <div style="font-size:1.8rem;font-weight:800;color:#e6edf3;">📈 Bet Tracker</div>
  <div style="color:#8b949e;font-size:14px;margin-top:4px;">Log bets · track ROI · analyze performance by sport</div>
</div>
""", unsafe_allow_html=True)

# ── Portfolio KPIs ────────────────────────────────────────────────────────────
port = get_portfolio_summary()
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Bankroll", f"${port['bankroll']:,.2f}")
k2.metric("Total Bets", port["total_bets"])
k3.metric("Win Rate", f"{port['win_rate']:.1f}%",
          delta=f"{port['win_rate'] - 50:.1f}% vs 50%")
k4.metric("Total P&L", f"${port['total_profit']:+,.2f}",
          delta=f"ROI {port['roi']:+.1f}%")
k5.metric("Wins / Losses", f"{port['wins']} / {port['losses']}")

st.divider()

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab_log, tab_history, tab_analytics, tab_settle = st.tabs(
    ["📝 Log New Bet", "📋 Bet History", "📊 Analytics", "✅ Settle Bets"]
)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 — Log new bet
# ══════════════════════════════════════════════════════════════════════════════
with tab_log:
    st.markdown('<div class="section-header">Log a New Bet</div>', unsafe_allow_html=True)

    with st.form("log_bet_form", clear_on_submit=True):
        r1c1, r1c2, r1c3 = st.columns(3)
        with r1c1:
            bet_sport = st.selectbox("Sport", SPORTS)
        with r1c2:
            bet_event = st.text_input("Event / Match", placeholder="Lakers vs Celtics")
        with r1c3:
            bet_type = st.selectbox("Bet Type", BET_TYPES)

        r2c1, r2c2, r2c3 = st.columns(3)
        with r2c1:
            bet_book = st.selectbox("Sportsbook", BOOKS)
        with r2c2:
            bet_odds = st.number_input("Odds (American)", value=-110, step=5)
        with r2c3:
            bet_stake = st.number_input("Stake ($)", min_value=1.0, max_value=100000.0,
                                        value=25.0, step=5.0)

        if bet_type in ("sgp", "parlay"):
            bet_legs = st.text_area("Parlay Legs",
                placeholder="Leg 1: LeBron 25+ pts\nLeg 2: Warriors ML\nLeg 3: Jokic 12+ reb")
        else:
            bet_legs = ""

        bet_notes = st.text_area("Notes (optional)", placeholder="E.g. injury report looked good, line value at DK")

        # EV preview
        from utils.ev_calculator import american_to_decimal, calculate_ev
        if bet_odds != 0:
            dec = american_to_decimal(float(bet_odds))
            implied = round(100 / dec, 1)
            pot_profit = round((dec - 1) * bet_stake, 2)
            st.markdown(f"""
            <div style="background:#0d1117;border:1px solid #21262d;border-radius:8px;padding:12px 16px;margin-top:4px;">
              <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px;font-size:13px;">
                <div><span style="color:#8b949e;">Implied Prob:</span> <strong style="color:#e6edf3;">{implied:.1f}%</strong></div>
                <div><span style="color:#8b949e;">Potential Profit:</span> <strong style="color:#3fb950;">${pot_profit:,.2f}</strong></div>
                <div><span style="color:#8b949e;">Decimal Odds:</span> <strong style="color:#e6edf3;">{dec:.3f}</strong></div>
              </div>
            </div>
            """, unsafe_allow_html=True)

        submitted = st.form_submit_button("Log Bet", type="primary", use_container_width=True)
        if submitted:
            if not bet_event.strip():
                st.error("Please enter the event / match name.")
            else:
                add_bet(
                    sport=bet_sport, event=bet_event.strip(), bet_type=bet_type,
                    legs=bet_legs, book=bet_book, odds=float(bet_odds),
                    stake=float(bet_stake), notes=bet_notes
                )
                st.success(f"Bet logged! {bet_sport} · {bet_event} · ${bet_stake} @ {bet_odds}")
                st.rerun()

# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 — Bet History
# ══════════════════════════════════════════════════════════════════════════════
with tab_history:
    st.markdown('<div class="section-header">Bet History</div>', unsafe_allow_html=True)

    all_bets = get_all_bets()
    if all_bets.empty:
        st.info("No bets logged yet. Use the 'Log New Bet' tab to add your first bet.")
    else:
        # Filters
        fc1, fc2, fc3, fc4 = st.columns(4)
        with fc1:
            hist_sports = ["All"] + sorted(all_bets["sport"].unique().tolist())
            h_sport = st.selectbox("Sport", hist_sports, key="h_sport")
        with fc2:
            hist_results = ["All", "win", "loss", "pending", "push"]
            h_result = st.selectbox("Result", hist_results, key="h_result")
        with fc3:
            hist_books = ["All"] + sorted(all_bets["book"].dropna().unique().tolist())
            h_book = st.selectbox("Book", hist_books, key="h_book")
        with fc4:
            h_rows = st.number_input("Rows", min_value=10, max_value=500, value=50, step=10)

        df = all_bets.copy()
        if h_sport != "All":
            df = df[df["sport"] == h_sport]
        if h_result != "All":
            df = df[df["result"] == h_result]
        if h_book != "All":
            df = df[df["book"] == h_book]
        df = df.head(int(h_rows))

        # Colour the profit column
        def color_profit(val):
            if isinstance(val, (int, float)):
                if val > 0:   return "color: #3fb950"
                if val < 0:   return "color: #f85149"
            return "color: #8b949e"

        display_cols = ["date", "sport", "event", "bet_type", "book", "odds", "stake", "result", "profit"]
        display_df = df[display_cols].rename(columns={"bet_type": "type"})
        st.dataframe(
            display_df.style.applymap(color_profit, subset=["profit"]),
            use_container_width=True, height=400,
        )

        total_shown = df["profit"].sum()
        color = "#3fb950" if total_shown >= 0 else "#f85149"
        st.markdown(f'<div style="text-align:right;font-size:13px;color:#8b949e;margin-top:6px;">Filtered P&L: <strong style="color:{color};">${total_shown:+,.2f}</strong></div>', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 3 — Analytics
# ══════════════════════════════════════════════════════════════════════════════
with tab_analytics:
    st.markdown('<div class="section-header">Performance Analytics</div>', unsafe_allow_html=True)

    # ── Bankroll over time ────────────────────────────────────────────────────
    bk_hist = get_bankroll_history()
    if not bk_hist.empty:
        fig_bk = go.Figure()
        fig_bk.add_trace(go.Scatter(
            x=bk_hist["date"], y=bk_hist["balance_after"],
            mode="lines+markers",
            line=dict(color="#00d4aa", width=2.5),
            marker=dict(size=4, color="#00d4aa"),
            fill="tozeroy",
            fillcolor="rgba(0,212,170,0.08)",
            name="Bankroll",
        ))
        # Mark $1000 starting line
        fig_bk.add_hline(y=1000, line_dash="dot", line_color="#30363d",
                         annotation_text="Starting bankroll", annotation_font_color="#8b949e")
        fig_bk.update_layout(**PLOTLY_LAYOUT, title=None, height=320,
                             yaxis_title="Balance ($)", xaxis_title="Date")
        st.markdown("**Bankroll Over Time**")
        st.plotly_chart(fig_bk, use_container_width=True)
    else:
        st.info("No bankroll history yet.")

    a1, a2 = st.columns(2)

    # ── Win rate by sport ─────────────────────────────────────────────────────
    with a1:
        st.markdown("**Win Rate by Sport**")
        sport_df = get_bets_by_sport()
        if not sport_df.empty:
            fig_sp = go.Figure(go.Bar(
                x=sport_df["sport"], y=sport_df["win_rate"],
                marker_color=[
                    "#3fb950" if r >= 55 else "#d29922" if r >= 45 else "#f85149"
                    for r in sport_df["win_rate"]
                ],
                text=[f"{r:.0f}%" for r in sport_df["win_rate"]],
                textposition="auto",
            ))
            fig_sp.add_hline(y=50, line_dash="dot", line_color="#8b949e",
                             annotation_text="Break-even", annotation_font_color="#8b949e")
            fig_sp.update_layout(**PLOTLY_LAYOUT, height=300,
                                 yaxis_title="Win Rate %", showlegend=False)
            st.plotly_chart(fig_sp, use_container_width=True)

    # ── ROI by sport ──────────────────────────────────────────────────────────
    with a2:
        st.markdown("**ROI by Sport**")
        if not sport_df.empty:
            fig_roi = go.Figure(go.Bar(
                x=sport_df["sport"], y=sport_df["roi"],
                marker_color=[
                    "#3fb950" if r > 0 else "#f85149"
                    for r in sport_df["roi"]
                ],
                text=[f"{r:+.1f}%" for r in sport_df["roi"]],
                textposition="auto",
            ))
            fig_roi.add_hline(y=0, line_color="#8b949e")
            fig_roi.update_layout(**PLOTLY_LAYOUT, height=300,
                                  yaxis_title="ROI %", showlegend=False)
            st.plotly_chart(fig_roi, use_container_width=True)

    # ── Sport table ───────────────────────────────────────────────────────────
    if not sport_df.empty:
        st.markdown("**Performance by Sport**")
        display_sport = sport_df[["sport","bets","wins","win_rate","profit","roi"]].copy()
        display_sport.columns = ["Sport","Bets","Wins","Win%","P&L ($)","ROI%"]
        display_sport["P&L ($)"] = display_sport["P&L ($)"].round(2)
        display_sport["ROI%"] = display_sport["ROI%"].round(1)

        def color_pnl(val):
            if isinstance(val, (int, float)):
                return "color: #3fb950" if val > 0 else "color: #f85149"
            return ""

        st.dataframe(
            display_sport.style.applymap(color_pnl, subset=["P&L ($)", "ROI%"]),
            use_container_width=True, hide_index=True,
        )

    # ── Best & Worst bets ─────────────────────────────────────────────────────
    all_bets_a = get_all_bets()
    if not all_bets_a.empty:
        settled = all_bets_a[all_bets_a["result"] != "pending"].copy()
        if not settled.empty:
            bw1, bw2 = st.columns(2)
            with bw1:
                st.markdown("**Best Bets**")
                top5 = settled.nlargest(5, "profit")[["date","sport","event","stake","profit","result"]]
                st.dataframe(
                    top5.style.applymap(lambda v: "color:#3fb950" if isinstance(v,(int,float)) and v>0 else "", subset=["profit"]),
                    use_container_width=True, hide_index=True,
                )
            with bw2:
                st.markdown("**Worst Bets**")
                bot5 = settled.nsmallest(5, "profit")[["date","sport","event","stake","profit","result"]]
                st.dataframe(
                    bot5.style.applymap(lambda v: "color:#f85149" if isinstance(v,(int,float)) and v<0 else "", subset=["profit"]),
                    use_container_width=True, hide_index=True,
                )

    # ── Bet type breakdown ────────────────────────────────────────────────────
    all_bets_b = get_all_bets()
    if not all_bets_b.empty and "bet_type" in all_bets_b.columns:
        bt_settled = all_bets_b[all_bets_b["result"] != "pending"]
        if not bt_settled.empty:
            bt_agg = bt_settled.groupby("bet_type").agg(
                bets=("id","count"),
                wins=("result", lambda x: (x=="win").sum()),
                profit=("profit","sum"),
            ).reset_index()
            bt_agg["win_rate"] = (bt_agg["wins"] / bt_agg["bets"] * 100).round(1)

            st.markdown("**Performance by Bet Type**")
            fig_bt = px.bar(bt_agg, x="bet_type", y="profit",
                            color="profit",
                            color_continuous_scale=["#f85149","#d29922","#3fb950"],
                            text=bt_agg["profit"].apply(lambda v: f"${v:+.0f}"))
            fig_bt.update_layout(**PLOTLY_LAYOUT, height=280,
                                 showlegend=False, coloraxis_showscale=False,
                                 xaxis_title="Bet Type", yaxis_title="P&L ($)")
            st.plotly_chart(fig_bt, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 4 — Settle Bets
# ══════════════════════════════════════════════════════════════════════════════
with tab_settle:
    st.markdown('<div class="section-header">Settle Pending Bets</div>', unsafe_allow_html=True)

    pending = get_pending_bets()
    if pending.empty:
        st.success("No pending bets! All settled.")
    else:
        st.markdown(f"**{len(pending)} pending bet{'s' if len(pending) > 1 else ''}**")

        for _, row in pending.iterrows():
            with st.expander(f"#{row['id']} · {row['sport']} · {row['event']} · ${row['stake']:.2f} @ {row['odds']:+.0f} ({row['date']})"):
                sc1, sc2, sc3 = st.columns(3)
                with sc1:
                    outcome = st.selectbox("Result", ["win", "loss", "push"],
                                           key=f"res_{row['id']}")
                with sc2:
                    from utils.ev_calculator import american_to_decimal
                    dec = american_to_decimal(float(row["odds"]))
                    default_profit = round((dec - 1) * float(row["stake"]), 2) if outcome == "win" else (-float(row["stake"]) if outcome == "loss" else 0.0)
                    profit_val = st.number_input("Actual Profit ($)", value=default_profit,
                                                 key=f"profit_{row['id']}", step=0.01)
                with sc3:
                    st.markdown("<br>", unsafe_allow_html=True)
                    if st.button("Settle", key=f"settle_{row['id']}", type="primary"):
                        settle_bet(int(row["id"]), outcome, float(profit_val))
                        st.success(f"Bet #{row['id']} settled as {outcome.upper()}! P&L: ${profit_val:+.2f}")
                        st.rerun()
