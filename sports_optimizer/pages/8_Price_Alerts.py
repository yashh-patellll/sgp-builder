"""
Page 8: Price Alerts
Set odds targets and get notified when lines hit your price.
"""
import streamlit as st
import sys, os, random, time
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from utils.styles import apply_dark_theme
from utils.database import (
    init_database, add_price_alert, get_price_alerts,
    trigger_price_alert, delete_price_alert,
)

st.set_page_config(page_title="Price Alerts · SportsBet AI", page_icon="🔔", layout="wide")
apply_dark_theme()
init_database()

SPORTS   = ["NBA", "NFL", "Cricket", "Soccer", "NHL", "Tennis", "Golf", "UFC", "F1"]
ALL_BOOKS = ["DraftKings", "FanDuel", "BetMGM", "Caesars", "bet365", "PointsBet"]

# ── Pre-seeded example alerts so the page isn't empty on first load ───────────────
def seed_demo_alerts():
    df = get_price_alerts()
    if df.empty:
        examples = [
            ("Jalen Brunson", "NBA",     "25+ Points",      200, "above"),
            ("Virat Kohli",   "Cricket", "50+ Runs",        150, "above"),
            ("Erling Haaland","Soccer",  "Anytime Scorer",  -120, "below"),
        ]
        for player, sport, prop, odds, direction in examples:
            add_price_alert(player, sport, prop, odds, direction)

seed_demo_alerts()


def mock_book_odds(player: str, prop: str) -> dict[str, int]:
    """Stable-ish current odds that change every 5 minutes."""
    random.seed(hash(f"{player}_{prop}") % 99999 + int(time.time()) // 300)
    base = random.choice([-130, -120, -115, -110, -105, +100, +108, +115, +125, +140])
    return {book: base + random.randint(-12, 12) for book in ALL_BOOKS}


def fmt_o(o) -> str:
    try:
        o = int(o)
        return f"+{o}" if o > 0 else str(o)
    except Exception:
        return str(o)


def check_and_fire_alerts(df):
    """Return list of freshly triggered alert dicts; side-effect: marks them in DB."""
    fired = []
    for _, row in df.iterrows():
        if int(row.get("triggered", 0)):
            continue
        book_odds = mock_book_odds(row["player"], row["prop"])
        best      = max(book_odds.values())
        direction = str(row.get("direction", "above"))
        target    = float(row.get("target_odds", 100))
        hit       = (direction == "above" and best >= target) or (direction == "below" and best <= target)
        if hit:
            trigger_price_alert(int(row["id"]))
            fired.append({
                "player":  row["player"],
                "prop":    row["prop"],
                "target":  target,
                "current": best,
                "book":    max(book_odds, key=book_odds.get),
                "direction": direction,
            })
    return fired


# ── Load + fire ──────────────────────────────────────────────────────────────────
alerts_df    = get_price_alerts()
fired_alerts = check_and_fire_alerts(alerts_df) if not alerts_df.empty else []
if fired_alerts:
    alerts_df = get_price_alerts()  # Refresh after triggering

# ── Triggered banners ─────────────────────────────────────────────────────────────
for t in fired_alerts:
    st.markdown(f"""
    <div style="background:rgba(63,185,80,0.12);border:1px solid rgba(63,185,80,0.5);
                border-radius:12px;padding:14px 20px;margin-bottom:10px;
                display:flex;align-items:center;gap:14px;">
      <div style="font-size:2rem;">🔔</div>
      <div style="flex:1;">
        <div style="font-size:14px;font-weight:700;color:#3fb950;">
          Alert Triggered! {t['player']} — {t['prop']}
        </div>
        <div style="font-size:12px;color:#8b949e;margin-top:3px;">
          Target: <strong>{fmt_o(t['target'])}</strong> ·
          Current best: <strong style="color:#3fb950;">{fmt_o(t['current'])}</strong>
          on {t['book']}
        </div>
      </div>
      <span class="badge badge-value" style="font-size:12px;">✓ HIT</span>
    </div>
    """, unsafe_allow_html=True)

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
    auto_check = st.toggle("Auto-check (60s)", value=True)
    st.caption(f"{len(alerts_df[alerts_df['triggered']==0]) if not alerts_df.empty else 0} active alerts")

# ── Header ───────────────────────────────────────────────────────────────────────
active_count  = int((alerts_df["triggered"] == 0).sum()) if not alerts_df.empty else 0
fired_count   = int((alerts_df["triggered"] == 1).sum()) if not alerts_df.empty else 0

st.markdown(f"""
<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:20px;">
  <div>
    <div style="font-size:1.8rem;font-weight:800;color:#e6edf3;">🔔 Price Alerts</div>
    <div style="color:#8b949e;font-size:14px;margin-top:4px;">
      Set a target · monitor lines · get notified the moment odds hit your price
    </div>
  </div>
  <div style="text-align:right;">
    <div style="font-size:1.4rem;font-weight:800;color:#00d4aa;">{active_count}</div>
    <div style="font-size:11px;color:#8b949e;">active alerts</div>
  </div>
</div>
""", unsafe_allow_html=True)

tab_new, tab_active, tab_history = st.tabs(["➕ New Alert", "📋 Active Alerts", "✅ Triggered History"])

# ══ TAB 1: Create ════════════════════════════════════════════════════════════════
with tab_new:
    st.markdown('<div class="section-header">Set a New Price Alert</div>', unsafe_allow_html=True)

    with st.form("alert_form", clear_on_submit=True):
        r1c1, r1c2, r1c3 = st.columns(3)
        with r1c1:
            a_player = st.text_input("Player Name", placeholder="e.g. Jalen Brunson")
            a_sport  = st.selectbox("Sport", SPORTS)
        with r1c2:
            a_prop   = st.text_input("Prop / Market", placeholder="e.g. 25+ Points")
            a_dir    = st.selectbox("Alert When Odds Go", ["above", "below"],
                                    help="'above' = notify when odds reach or exceed your target (good for underdogs getting better)\n'below' = notify when odds fall to or below your target (good for favourites getting cheaper)")
        with r1c3:
            a_odds   = st.number_input("Target Odds (American)",
                                       min_value=-1000, max_value=5000, value=200, step=5)
            st.markdown("<br>", unsafe_allow_html=True)
            submitted = st.form_submit_button("🔔 Create Alert", use_container_width=True)

        direction_word = "reach" if a_dir == "above" else "drop to"
        st.markdown(f"""
        <div style="background:#161b22;border:1px solid #30363d;border-radius:10px;
                    padding:10px 14px;font-size:12px;color:#8b949e;margin-top:6px;">
          Preview: Notify me when <strong style="color:#e6edf3;">{a_player or '[Player]'}</strong>
          <em>{a_prop or '[Prop]'}</em> odds {direction_word}
          <strong style="color:#00d4aa;">{fmt_o(a_odds)}</strong> on any book
        </div>
        """, unsafe_allow_html=True)

    if submitted:
        if a_player.strip() and a_prop.strip():
            add_price_alert(a_player.strip(), a_sport, a_prop.strip(), a_odds, a_dir)
            st.success(f"Alert created for {a_player} — {a_prop} goes {a_dir} {fmt_o(a_odds)}")
            time.sleep(0.5)
            st.rerun()
        else:
            st.error("Please enter both player name and prop/market.")

# ══ TAB 2: Active Alerts ═════════════════════════════════════════════════════════
with tab_active:
    active_df = alerts_df[alerts_df["triggered"] == 0] if not alerts_df.empty else alerts_df

    if active_df.empty:
        st.markdown("""
        <div style="background:#161b22;border:1px dashed #30363d;border-radius:12px;
                    padding:30px;text-align:center;margin-top:10px;">
          <div style="font-size:2rem;margin-bottom:8px;">🔔</div>
          <div style="color:#8b949e;font-size:13px;">No active alerts. Create one in the 'New Alert' tab.</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        for _, row in active_df.iterrows():
            book_odds = mock_book_odds(row["player"], row["prop"])
            best      = max(book_odds.values())
            best_book = max(book_odds, key=book_odds.get)
            target    = float(row.get("target_odds", 100))
            direction = str(row.get("direction", "above"))

            distance = best - target if direction == "above" else target - best
            dist_col = "#3fb950" if distance >= 0 else ("#d29922" if distance > -20 else "#8b949e")
            dist_txt = "✅ Triggered!" if distance >= 0 else f"{abs(int(distance))} pts away"
            bar_pct  = max(0, min(100, int(100 - abs(distance) / max(abs(target), 1) * 100)))

            with st.container():
                hdr, odds_col, del_col = st.columns([4, 2, 1])
                with hdr:
                    created = str(row.get("created_at", ""))[:10]
                    st.markdown(f"""
                    <div style="padding:10px 0;">
                      <div style="font-size:13px;font-weight:700;color:#e6edf3;">
                        {row['player']}
                        <span style="font-size:11px;color:#8b949e;font-weight:400;">
                          · {row.get('sport','')}
                        </span>
                      </div>
                      <div style="font-size:12px;color:#8b949e;margin-top:2px;">{row['prop']}</div>
                      <div style="font-size:11px;color:#8b949e;margin-top:2px;">
                        Alert: odds go {direction} <strong style="color:#58a6ff;">{fmt_o(int(target))}</strong>
                        &nbsp;·&nbsp; Set {created}
                      </div>
                    </div>
                    """, unsafe_allow_html=True)
                with odds_col:
                    st.markdown(f"""
                    <div style="padding:10px 0;text-align:right;">
                      <div style="font-size:1.4rem;font-weight:800;color:#58a6ff;">{fmt_o(best)}</div>
                      <div style="font-size:11px;color:#8b949e;">{best_book}</div>
                      <div style="font-size:11px;font-weight:600;color:{dist_col};margin-top:3px;">{dist_txt}</div>
                    </div>
                    """, unsafe_allow_html=True)
                with del_col:
                    st.markdown("<br>", unsafe_allow_html=True)
                    if st.button("🗑️", key=f"del_{row['id']}", help="Delete this alert"):
                        delete_price_alert(int(row["id"]))
                        st.rerun()

            # Progress bar toward target
            st.markdown(f"""
            <div style="background:#21262d;border-radius:4px;height:3px;margin:-6px 0 4px 0;">
              <div style="background:{dist_col};height:3px;border-radius:4px;width:{bar_pct}%;
                          transition:width 0.3s;"></div>
            </div>
            """, unsafe_allow_html=True)

            # Mini book comparison expander
            with st.expander(f"All books — {row['player']} {row['prop']}", expanded=False):
                sorted_books = sorted(book_odds.items(), key=lambda x: x[1], reverse=True)
                for book, odds in sorted_books:
                    is_best = book == best_book
                    hit     = (direction == "above" and odds >= target) or (direction == "below" and odds <= target)
                    bg      = "rgba(63,185,80,0.08)" if is_best else "transparent"
                    c       = "#3fb950" if hit else ("#8b949e" if not is_best else "#e6edf3")
                    st.markdown(f"""
                    <div style="display:flex;justify-content:space-between;padding:6px 8px;
                                background:{bg};border-radius:6px;font-size:12px;margin:2px 0;">
                      <span style="color:{c};">{book}{'  ✓' if is_best else ''}</span>
                      <span style="color:{c};font-weight:700;">{fmt_o(odds)}</span>
                    </div>
                    """, unsafe_allow_html=True)

            st.divider()

# ══ TAB 3: History ════════════════════════════════════════════════════════════════
with tab_history:
    hist_df = alerts_df[alerts_df["triggered"] == 1] if not alerts_df.empty else alerts_df

    if hist_df.empty:
        st.markdown("""
        <div style="background:#161b22;border:1px dashed #30363d;border-radius:12px;
                    padding:30px;text-align:center;margin-top:10px;">
          <div style="font-size:2rem;margin-bottom:8px;">✅</div>
          <div style="color:#8b949e;font-size:13px;">No triggered alerts yet.</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        for _, row in hist_df.iterrows():
            target    = float(row.get("target_odds", 100))
            trig_time = str(row.get("triggered_at", ""))[:16].replace("T", " ")
            st.markdown(f"""
            <div style="background:#161b22;border:1px solid #30363d;border-radius:10px;
                        padding:12px 16px;margin-bottom:8px;
                        display:flex;align-items:center;justify-content:space-between;">
              <div>
                <div style="font-size:13px;font-weight:700;color:#e6edf3;">
                  {row['player']} — {row['prop']}
                </div>
                <div style="font-size:11px;color:#8b949e;margin-top:2px;">
                  {row.get('sport','')} · Target: {fmt_o(int(target))} {row.get('direction','above')}
                </div>
              </div>
              <div style="text-align:right;">
                <div style="font-size:11px;font-weight:600;color:#3fb950;">✅ Triggered</div>
                <div style="font-size:11px;color:#8b949e;">{trig_time}</div>
              </div>
            </div>
            """, unsafe_allow_html=True)

# ── Auto-check countdown ──────────────────────────────────────────────────────────
if auto_check:
    st.markdown("---")
    ph = st.empty()
    for i in range(60, 0, -1):
        ph.markdown(
            f'<div style="text-align:center;font-size:11px;color:#8b949e;">Checking prices in {i}s…</div>',
            unsafe_allow_html=True,
        )
        time.sleep(1)
    ph.empty()
    st.rerun()
