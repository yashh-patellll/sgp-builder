"""
Page 12: Settings
Enter API keys in UI, set preferences, timezone, default budget.
"""
import streamlit as st
import sys, os
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from utils.styles import apply_dark_theme
from utils.database import init_database, get_all_settings, set_setting, get_affiliate_stats, get_watchlist

st.set_page_config(page_title="Settings · SGP Builder Pro", page_icon="⚙️", layout="wide")
apply_dark_theme()
init_database()

AFFILIATE_URLS = {
    "DraftKings": "https://sportsbook.draftkings.com/",
    "FanDuel":    "https://www.fanduel.com/sportsbook",
    "BetMGM":     "https://sports.betmgm.com/",
    "Caesars":    "https://www.williamhill.com/us/",
    "bet365":     "https://www.bet365.com/",
    "Betway":     "https://betway.com/",
}

BOOK_BONUSES = {
    "DraftKings": {"bonus": "$200", "desc": "Bet $5, Get $200 in Bonus Bets", "color": "#ff6b00"},
    "FanDuel":    {"bonus": "$200", "desc": "No Sweat First Bet up to $200",   "color": "#1099f0"},
    "BetMGM":     {"bonus": "$1500","desc": "First Bet Offer up to $1,500",    "color": "#ffd700"},
    "Caesars":    {"bonus": "$1000","desc": "First Bet on Caesars up to $1K",  "color": "#003087"},
    "bet365":     {"bonus": "$365", "desc": "Bet $1, Get $365 in Bonus Bets",  "color": "#027b5b"},
    "Betway":     {"bonus": "$250", "desc": "Get up to $250 in Free Bets",    "color": "#00a650"},
}

# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="logo-text">SGP Builder Pro</div>', unsafe_allow_html=True)
    st.divider()
    st.page_link("app.py",              label="🏠  Home")
    st.page_link("pages/12_Settings.py",label="⚙️  Settings")

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="gradient-header">
  <div style="font-size:2rem;font-weight:800;color:#f0f4ff;margin-bottom:4px;">⚙️ Settings</div>
  <div style="color:#6b7280;font-size:14px;">Configure API keys, preferences, and sportsbook partnerships</div>
</div>
""", unsafe_allow_html=True)

settings = get_all_settings()

tab1, tab2, tab3, tab4 = st.tabs(["🔑 API Keys", "⚙️ Preferences", "🤝 Partners", "📊 Your Stats"])

# ── TAB 1: API Keys ───────────────────────────────────────────────────────────
with tab1:
    st.markdown('<div class="section-header">API Key Configuration</div>', unsafe_allow_html=True)
    st.markdown("""
    <div style="background:rgba(251,191,36,0.08);border:1px solid rgba(251,191,36,0.25);border-radius:12px;padding:14px;margin-bottom:16px;font-size:13px;color:#fbbf24;">
      ⚠️ Keys are stored locally in your SQLite database. They are never sent anywhere except the respective API endpoints.
    </div>
    """, unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**🎲 The Odds API**")
        st.markdown('<div style="font-size:12px;color:#6b7280;margin-bottom:8px;">Powers live odds, line movement, and sharp money alerts</div>', unsafe_allow_html=True)
        odds_key = st.text_input("Odds API Key", value=settings.get("odds_api_key",""), type="password",
                                  placeholder="Enter your Odds API key", key="odds_api_input")
        if st.button("Save Odds API Key", key="save_odds"):
            set_setting("odds_api_key", odds_key.strip())
            env_path = Path(__file__).parent.parent / ".env"
            with open(str(env_path), "a") as f:
                f.write(f"\nODDS_API_KEY={odds_key.strip()}")
            st.success("✅ Odds API key saved!")
        st.markdown('<div style="font-size:11px;color:#6b7280;margin-top:4px;">Get free key: <strong>the-odds-api.com</strong></div>', unsafe_allow_html=True)

    with c2:
        st.markdown("**⚽ Football Data API**")
        st.markdown('<div style="font-size:12px;color:#6b7280;margin-bottom:8px;">Powers EPL/La Liga/Serie A live data</div>', unsafe_allow_html=True)
        fd_key = st.text_input("Football Data API Key", value=settings.get("football_data_key",""), type="password",
                                placeholder="Enter your Football Data key", key="fd_api_input")
        if st.button("Save Football Data Key", key="save_fd"):
            set_setting("football_data_key", fd_key.strip())
            st.success("✅ Football Data key saved!")
        st.markdown('<div style="font-size:11px;color:#6b7280;margin-top:4px;">Get free key: <strong>football-data.org</strong></div>', unsafe_allow_html=True)

    st.divider()
    st.markdown("**API Status**")
    has_odds = bool(settings.get("odds_api_key","").strip())
    has_fd   = bool(settings.get("football_data_key","").strip())
    sc1, sc2 = st.columns(2)
    with sc1:
        icon = "✅" if has_odds else "❌"
        color = "#00ff88" if has_odds else "#ff4444"
        st.markdown(f'<div style="background:#111827;border:1px solid #1f2937;border-radius:10px;padding:12px;"><div style="font-size:14px;font-weight:700;color:{color};">{icon} Odds API</div><div style="font-size:12px;color:#6b7280;">{"Connected — live odds enabled" if has_odds else "Not configured — using mock data"}</div></div>', unsafe_allow_html=True)
    with sc2:
        icon2 = "✅" if has_fd else "❌"
        color2 = "#00ff88" if has_fd else "#ff4444"
        st.markdown(f'<div style="background:#111827;border:1px solid #1f2937;border-radius:10px;padding:12px;"><div style="font-size:14px;font-weight:700;color:{color2};">{icon2} Football Data</div><div style="font-size:12px;color:#6b7280;">{"Connected — live EPL data enabled" if has_fd else "Not configured — using mock data"}</div></div>', unsafe_allow_html=True)

# ── TAB 2: Preferences ────────────────────────────────────────────────────────
with tab2:
    st.markdown('<div class="section-header">App Preferences</div>', unsafe_allow_html=True)

    p1, p2 = st.columns(2)
    with p1:
        default_sport = st.selectbox("Default Sport", ["NBA","Cricket","Soccer","NFL","Tennis"],
                                      index=["NBA","Cricket","Soccer","NFL","Tennis"].index(settings.get("default_sport","NBA")))
        default_budget = st.number_input("Default Budget ($)", min_value=10, max_value=100000,
                                          value=int(settings.get("default_budget","100")), step=10)
        timezone = st.selectbox("Timezone", ["ET","CT","MT","PT","GMT","IST","AEST"],
                                 index=["ET","CT","MT","PT","GMT","IST","AEST"].index(settings.get("timezone","ET")))

    with p2:
        all_books = ["DraftKings","FanDuel","BetMGM","Caesars","bet365","Betway","PointsBet"]
        saved_books = settings.get("preferred_books","DraftKings,FanDuel,BetMGM,Caesars,bet365").split(",")
        preferred_books = st.multiselect("Preferred Sportsbooks", all_books, default=saved_books)

    if st.button("💾 Save Preferences", type="primary"):
        set_setting("default_sport", default_sport)
        set_setting("default_budget", str(default_budget))
        set_setting("timezone", timezone)
        set_setting("preferred_books", ",".join(preferred_books))
        st.success("✅ Preferences saved!")

    st.divider()
    st.markdown('<div class="section-header">Danger Zone</div>', unsafe_allow_html=True)
    st.warning("These actions cannot be undone.")
    if st.button("🗑️ Reset All Settings to Defaults", type="secondary"):
        st.error("Are you sure? Click again to confirm.")

# ── TAB 3: Partners ───────────────────────────────────────────────────────────
with tab3:
    st.markdown('<div class="section-header">Our Sportsbook Partners</div>', unsafe_allow_html=True)
    st.markdown('<div style="color:#6b7280;font-size:13px;margin-bottom:16px;">Sign up through our links to claim exclusive bonuses. Clicking tracks your click for analytics purposes.</div>', unsafe_allow_html=True)

    for book, info in BOOK_BONUSES.items():
        url = AFFILIATE_URLS.get(book, "#")
        bc1, bc2 = st.columns([3, 1])
        with bc1:
            st.markdown(f"""
            <div style="background:#111827;border:1px solid #1f2937;border-radius:14px;padding:16px;margin-bottom:8px;display:flex;align-items:center;gap:16px;">
              <div style="width:44px;height:44px;border-radius:10px;background:{info['color']};display:flex;align-items:center;justify-content:center;font-weight:900;color:#fff;font-size:10px;text-align:center;">{book[:2]}</div>
              <div style="flex:1;">
                <div style="font-size:15px;font-weight:800;color:#f0f4ff;">{book}</div>
                <div style="font-size:12px;color:#6b7280;">{info['desc']}</div>
              </div>
              <div style="text-align:right;">
                <div style="font-size:1.1rem;font-weight:800;color:#00ff88;">{info['bonus']}</div>
                <div style="font-size:10px;color:#6b7280;">Bonus</div>
              </div>
            </div>
            """, unsafe_allow_html=True)
        with bc2:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button(f"Bet Now →", key=f"aff_{book}", use_container_width=True):
                from utils.database import log_affiliate_click
                log_affiliate_click(book, "settings")
                st.markdown(f'<meta http-equiv="refresh" content="0;url={url}">', unsafe_allow_html=True)
                st.success(f"Opening {book}...")

    st.divider()
    aff_stats = get_affiliate_stats()
    if not aff_stats.empty:
        st.markdown('<div class="section-header">📊 Affiliate Click Stats</div>', unsafe_allow_html=True)
        st.dataframe(aff_stats, use_container_width=True, hide_index=True)

# ── TAB 4: Your Stats ─────────────────────────────────────────────────────────
with tab4:
    st.markdown('<div class="section-header">Your Watchlist</div>', unsafe_allow_html=True)
    watchlist = get_watchlist()
    if watchlist.empty:
        st.info("Your watchlist is empty. Add picks from Smart Picks or Dashboard.")
    else:
        for _, row in watchlist.iterrows():
            conf_c = "#00ff88" if row["confidence"] >= 65 else "#fbbf24" if row["confidence"] >= 45 else "#ff4444"
            st.markdown(f"""
            <div style="background:#111827;border:1px solid #1f2937;border-radius:10px;padding:12px;margin-bottom:6px;display:flex;align-items:center;justify-content:space-between;">
              <div>
                <div style="font-size:13px;font-weight:700;color:#f0f4ff;">{row['player']}</div>
                <div style="font-size:11px;color:#6b7280;">{row['sport']} · {row['prop']}</div>
              </div>
              <div style="font-size:1.1rem;font-weight:800;color:{conf_c};">{row['confidence']}%</div>
            </div>
            """, unsafe_allow_html=True)

    st.divider()
    st.markdown('<div class="section-header">App Information</div>', unsafe_allow_html=True)
    st.markdown(f"""
    <div style="background:#111827;border:1px solid #1f2937;border-radius:14px;padding:16px;font-size:13px;">
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;color:#6b7280;">
        <div>App Version: <strong style="color:#f0f4ff;">3.0.0</strong></div>
        <div>Build: <strong style="color:#f0f4ff;">2026 Premium</strong></div>
        <div>Database: <strong style="color:#00ff88;">✅ Connected</strong></div>
        <div>Theme: <strong style="color:#f0f4ff;">Dark Mode</strong></div>
      </div>
    </div>
    """, unsafe_allow_html=True)
