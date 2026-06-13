import sqlite3
import os
from pathlib import Path
from datetime import datetime, date
import pandas as pd

DB_PATH = Path(__file__).parent.parent / "data" / "sgp_builder.db"


def get_conn():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(str(DB_PATH), check_same_thread=False)


def init_database():
    conn = get_conn()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS bets (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            date        TEXT    NOT NULL,
            sport       TEXT    NOT NULL,
            event       TEXT    NOT NULL,
            bet_type    TEXT    DEFAULT 'straight',
            legs        TEXT,
            book        TEXT,
            odds        REAL,
            stake       REAL,
            result      TEXT    DEFAULT 'pending',
            profit      REAL    DEFAULT 0,
            notes       TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS bankroll (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            date            TEXT    NOT NULL,
            transaction_type TEXT   NOT NULL,
            amount          REAL    NOT NULL,
            balance_after   REAL    NOT NULL,
            note            TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS prop_results (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            date        TEXT    NOT NULL,
            sport       TEXT    NOT NULL,
            player      TEXT    NOT NULL,
            stat        TEXT    NOT NULL,
            line        REAL    NOT NULL,
            direction   TEXT    NOT NULL,
            result      TEXT,
            actual_val  REAL
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS price_alerts (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            player       TEXT    NOT NULL,
            sport        TEXT    NOT NULL,
            prop         TEXT    NOT NULL,
            target_odds  REAL    NOT NULL,
            direction    TEXT    NOT NULL DEFAULT 'above',
            created_at   TEXT    NOT NULL,
            triggered    INTEGER DEFAULT 0,
            triggered_at TEXT    DEFAULT NULL
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS affiliate_clicks (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            book       TEXT    NOT NULL,
            page       TEXT    NOT NULL,
            clicked_at TEXT    NOT NULL
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS watchlist (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            player     TEXT    NOT NULL,
            sport      TEXT    NOT NULL,
            prop       TEXT    NOT NULL,
            confidence INTEGER NOT NULL,
            added_at   TEXT    NOT NULL,
            notes      TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS user_settings (
            key   TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
    """)

    conn.commit()
    _seed_demo_data(conn)
    _seed_default_settings(conn)
    conn.close()


def _seed_default_settings(conn):
    c = conn.cursor()
    defaults = {
        "default_sport": "NBA",
        "default_budget": "100",
        "timezone": "ET",
        "dark_mode": "true",
        "preferred_books": "DraftKings,FanDuel,BetMGM,Caesars,bet365",
        "odds_api_key": "",
        "football_data_key": "",
    }
    for k, v in defaults.items():
        c.execute("INSERT OR IGNORE INTO user_settings (key, value) VALUES (?, ?)", (k, v))
    conn.commit()


def _seed_demo_data(conn):
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM bets")
    if c.fetchone()[0] > 0:
        return

    import random
    sports = ["NBA", "NFL", "Cricket", "Soccer", "NHL", "Tennis"]
    books  = ["DraftKings", "FanDuel", "BetMGM", "Caesars", "bet365"]
    events = {
        "NBA":     ["Knicks vs Spurs", "Warriors vs Lakers", "Nets vs Heat", "Bucks vs Suns"],
        "NFL":     ["Chiefs vs Eagles", "Cowboys vs 49ers", "Bills vs Ravens", "Dolphins vs Jets"],
        "Cricket": ["MI vs CSK", "India vs Pakistan", "RCB vs KKR", "Australia vs England"],
        "Soccer":  ["Man City vs Arsenal", "Real Madrid vs Barcelona", "Liverpool vs Chelsea"],
        "NHL":     ["Rangers vs Bruins", "Avalanche vs Oilers"],
        "Tennis":  ["Djokovic vs Alcaraz", "Swiatek vs Sabalenka"],
    }
    bet_types = ["moneyline", "spread", "total", "player_prop", "sgp"]
    results_pool = ["win", "win", "win", "loss", "win", "loss", "push", "win", "win", "loss"]

    bankroll = 1000.0
    c.execute("INSERT INTO bankroll (date, transaction_type, amount, balance_after, note) VALUES (?,?,?,?,?)",
              ("2025-01-01", "deposit", 1000.0, 1000.0, "Initial bankroll"))

    from datetime import timedelta
    start = date(2025, 1, 2)
    for i in range(80):
        d      = (start + timedelta(days=i)).isoformat()
        sport  = random.choice(sports)
        event  = random.choice(events[sport])
        btype  = random.choice(bet_types)
        book   = random.choice(books)
        odds   = random.choice([-110, -115, -105, +120, +140, +165, -120, +200, -130])
        stake  = round(random.uniform(10, 100), 2)
        result = random.choice(results_pool)

        if result == "win":
            if odds > 0:
                profit = round(stake * odds / 100, 2)
            else:
                profit = round(stake * 100 / abs(odds), 2)
        elif result == "loss":
            profit = -stake
        else:
            profit = 0.0

        bankroll += profit
        legs = f"Leg 1: {sport} prop | Leg 2: Moneyline" if btype == "sgp" else ""
        c.execute("""
            INSERT INTO bets (date,sport,event,bet_type,legs,book,odds,stake,result,profit)
            VALUES (?,?,?,?,?,?,?,?,?,?)
        """, (d, sport, event, btype, legs, book, odds, stake, result, profit))

        if profit != 0:
            c.execute("""
                INSERT INTO bankroll (date,transaction_type,amount,balance_after,note)
                VALUES (?,?,?,?,?)
            """, (d, result, profit, round(bankroll, 2), f"{event} — {btype}"))

    conn.commit()


def get_all_bets() -> pd.DataFrame:
    conn = get_conn()
    df = pd.read_sql("SELECT * FROM bets ORDER BY date DESC", conn)
    conn.close()
    return df


def get_portfolio_summary() -> dict:
    conn = get_conn()
    c = conn.cursor()

    c.execute("SELECT COUNT(*) FROM bets WHERE result != 'pending'")
    total = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM bets WHERE result = 'win'")
    wins = c.fetchone()[0]

    c.execute("SELECT SUM(profit) FROM bets")
    total_profit = c.fetchone()[0] or 0

    c.execute("SELECT SUM(stake) FROM bets WHERE result != 'pending'")
    total_stake = c.fetchone()[0] or 1

    c.execute("SELECT balance_after FROM bankroll ORDER BY id DESC LIMIT 1")
    row = c.fetchone()
    balance = row[0] if row else 1000.0

    conn.close()
    win_rate = (wins / total * 100) if total else 0
    roi      = (total_profit / total_stake * 100) if total_stake else 0
    return {
        "total_bets":    total,
        "wins":          wins,
        "losses":        total - wins,
        "win_rate":      round(win_rate, 1),
        "total_profit":  round(total_profit, 2),
        "roi":           round(roi, 1),
        "bankroll":      round(balance, 2),
    }


def get_bets_by_sport() -> pd.DataFrame:
    conn = get_conn()
    df = pd.read_sql("""
        SELECT sport,
               COUNT(*) as bets,
               SUM(CASE WHEN result='win' THEN 1 ELSE 0 END) as wins,
               SUM(profit) as profit,
               SUM(stake)  as staked
        FROM bets
        WHERE result != 'pending'
        GROUP BY sport
        ORDER BY bets DESC
    """, conn)
    conn.close()
    df["win_rate"] = (df["wins"] / df["bets"] * 100).round(1)
    df["roi"]      = (df["profit"] / df["staked"].replace(0, 1) * 100).round(1)
    return df


def get_bankroll_history() -> pd.DataFrame:
    conn = get_conn()
    df = pd.read_sql("SELECT * FROM bankroll ORDER BY id", conn)
    conn.close()
    return df


def add_bet(sport, event, bet_type, legs, book, odds, stake, notes=""):
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        INSERT INTO bets (date,sport,event,bet_type,legs,book,odds,stake,result,notes)
        VALUES (?,?,?,?,?,?,?,?,'pending',?)
    """, (date.today().isoformat(), sport, event, bet_type, legs, book, odds, stake, notes))
    conn.commit()
    conn.close()


def settle_bet(bet_id: int, result: str, actual_profit: float):
    conn = get_conn()
    c = conn.cursor()
    c.execute("UPDATE bets SET result=?, profit=? WHERE id=?", (result, actual_profit, bet_id))
    c.execute("SELECT balance_after FROM bankroll ORDER BY id DESC LIMIT 1")
    row = c.fetchone()
    balance = (row[0] if row else 1000.0) + actual_profit
    c.execute("INSERT INTO bankroll (date,transaction_type,amount,balance_after) VALUES (?,?,?,?)",
              (date.today().isoformat(), result, actual_profit, round(balance, 2)))
    conn.commit()
    conn.close()


def get_pending_bets() -> pd.DataFrame:
    conn = get_conn()
    df = pd.read_sql("SELECT * FROM bets WHERE result='pending' ORDER BY date DESC", conn)
    conn.close()
    return df


# ── Price alerts ───────────────────────────────────────────────────────────────

def add_price_alert(player: str, sport: str, prop: str, target_odds: float, direction: str):
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        INSERT INTO price_alerts (player, sport, prop, target_odds, direction, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (player, sport, prop, target_odds, direction, datetime.now().isoformat()))
    conn.commit()
    conn.close()


def get_price_alerts(include_triggered: bool = True) -> pd.DataFrame:
    conn = get_conn()
    query = "SELECT * FROM price_alerts ORDER BY id DESC"
    if not include_triggered:
        query = "SELECT * FROM price_alerts WHERE triggered = 0 ORDER BY id DESC"
    try:
        df = pd.read_sql(query, conn)
    except Exception:
        df = pd.DataFrame(columns=["id", "player", "sport", "prop", "target_odds",
                                    "direction", "created_at", "triggered", "triggered_at"])
    conn.close()
    return df


def trigger_price_alert(alert_id: int):
    conn = get_conn()
    c = conn.cursor()
    c.execute("UPDATE price_alerts SET triggered=1, triggered_at=? WHERE id=?",
              (datetime.now().isoformat(), alert_id))
    conn.commit()
    conn.close()


def delete_price_alert(alert_id: int):
    conn = get_conn()
    c = conn.cursor()
    c.execute("DELETE FROM price_alerts WHERE id=?", (alert_id,))
    conn.commit()
    conn.close()


# ── Affiliate click tracking ───────────────────────────────────────────────────

def log_affiliate_click(book: str, page: str):
    conn = get_conn()
    c = conn.cursor()
    c.execute("INSERT INTO affiliate_clicks (book, page, clicked_at) VALUES (?, ?, ?)",
              (book, page, datetime.now().isoformat()))
    conn.commit()
    conn.close()


def get_affiliate_stats() -> pd.DataFrame:
    conn = get_conn()
    try:
        df = pd.read_sql("""
            SELECT book, COUNT(*) as clicks,
                   MAX(clicked_at) as last_click
            FROM affiliate_clicks
            GROUP BY book ORDER BY clicks DESC
        """, conn)
    except Exception:
        df = pd.DataFrame(columns=["book", "clicks", "last_click"])
    conn.close()
    return df


# ── Watchlist ────────────────────────────────────────────────────────────────

def add_to_watchlist(player: str, sport: str, prop: str, confidence: int, notes: str = ""):
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        INSERT INTO watchlist (player, sport, prop, confidence, added_at, notes)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (player, sport, prop, confidence, datetime.now().isoformat(), notes))
    conn.commit()
    conn.close()


def get_watchlist() -> pd.DataFrame:
    conn = get_conn()
    try:
        df = pd.read_sql("SELECT * FROM watchlist ORDER BY added_at DESC", conn)
    except Exception:
        df = pd.DataFrame(columns=["id", "player", "sport", "prop", "confidence", "added_at", "notes"])
    conn.close()
    return df


def remove_from_watchlist(wid: int):
    conn = get_conn()
    c = conn.cursor()
    c.execute("DELETE FROM watchlist WHERE id=?", (wid,))
    conn.commit()
    conn.close()


# ── User settings ────────────────────────────────────────────────────────────

def get_setting(key: str, default: str = "") -> str:
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT value FROM user_settings WHERE key=?", (key,))
    row = c.fetchone()
    conn.close()
    return row[0] if row else default


def set_setting(key: str, value: str):
    conn = get_conn()
    c = conn.cursor()
    c.execute("INSERT OR REPLACE INTO user_settings (key, value) VALUES (?, ?)", (key, value))
    conn.commit()
    conn.close()


def get_all_settings() -> dict:
    conn = get_conn()
    try:
        df = pd.read_sql("SELECT key, value FROM user_settings", conn)
        result = dict(zip(df["key"], df["value"]))
    except Exception:
        result = {}
    conn.close()
    return result
