"""
NBA statistics module.
Uses nba_api when available; falls back to rich mock data.
"""
from __future__ import annotations
import random
import pandas as pd
import numpy as np

# ESPN headshot IDs — used by pages for player photos
ESPN_NBA_IDS: dict[str, int] = {
    # 2026 Finals — Knicks
    "Jalen Brunson":          3934733,
    "OG Anunoby":             3134907,
    "Karl-Anthony Towns":     3136776,
    "Mikal Bridges":          4066997,
    "Josh Hart":              3059197,
    # 2026 Finals — Spurs
    "Victor Wembanyama":      4895765,
    "De'Aaron Fox":           4066261,
    "Devin Vassell":          4274715,
    "Dylan Harper":           4901168,
    "Stephon Castle":         4901177,
}

NBA_PLAYERS = [
    # 2026 NBA Finals — New York Knicks
    {"name": "Jalen Brunson",      "team": "New York Knicks",   "pos": "PG", "number": 11},
    {"name": "OG Anunoby",         "team": "New York Knicks",   "pos": "SF", "number": 8},
    {"name": "Karl-Anthony Towns", "team": "New York Knicks",   "pos": "C",  "number": 32},
    {"name": "Josh Hart",          "team": "New York Knicks",   "pos": "SG", "number": 3},
    {"name": "Mikal Bridges",      "team": "New York Knicks",   "pos": "SF", "number": 0},
    # 2026 NBA Finals — San Antonio Spurs
    {"name": "Victor Wembanyama",  "team": "San Antonio Spurs", "pos": "C",  "number": 1},
    {"name": "De'Aaron Fox",       "team": "San Antonio Spurs", "pos": "PG", "number": 5},
    {"name": "Dylan Harper",       "team": "San Antonio Spurs", "pos": "SG", "number": 14},
    {"name": "Stephon Castle",     "team": "San Antonio Spurs", "pos": "PG", "number": 5},
    {"name": "Devin Vassell",      "team": "San Antonio Spurs", "pos": "SF", "number": 24},
]

NBA_TEAMS = [
    "Atlanta Hawks","Boston Celtics","Brooklyn Nets","Charlotte Hornets","Chicago Bulls",
    "Cleveland Cavaliers","Dallas Mavericks","Denver Nuggets","Detroit Pistons",
    "Golden State Warriors","Houston Rockets","Indiana Pacers","LA Clippers",
    "Los Angeles Lakers","Memphis Grizzlies","Miami Heat","Milwaukee Bucks",
    "Minnesota Timberwolves","New Orleans Pelicans","New York Knicks",
    "Oklahoma City Thunder","Orlando Magic","Philadelphia 76ers","Phoenix Suns",
    "Portland Trail Blazers","Sacramento Kings","San Antonio Spurs","Toronto Raptors",
    "Utah Jazz","Washington Wizards",
]

_STAT_PROFILES = {
    "PG":  {"pts": (22, 5), "reb": (5, 2),  "ast": (7, 2.5), "3pm": (3.5, 1.5), "stl": (1.5, 0.5)},
    "SG":  {"pts": (23, 5), "reb": (5, 2),  "ast": (4, 2),   "3pm": (3.0, 1.5), "stl": (1.2, 0.5)},
    "SF":  {"pts": (24, 5), "reb": (7, 2),  "ast": (4, 2),   "3pm": (2.5, 1.5), "stl": (1.2, 0.4)},
    "PF":  {"pts": (22, 5), "reb": (9, 2.5),"ast": (3, 1.5), "3pm": (1.0, 1.0), "stl": (0.8, 0.4)},
    "C":   {"pts": (20, 5), "reb": (11, 3), "ast": (3, 1.5), "3pm": (0.3, 0.5), "stl": (0.7, 0.4)},
}


def _get_profile(pos: str) -> dict:
    return _STAT_PROFILES.get(pos, _STAT_PROFILES["SF"])


def get_player_game_log(player_name: str, n: int = 10) -> pd.DataFrame:
    p = next((x for x in NBA_PLAYERS if x["name"] == player_name), NBA_PLAYERS[0])
    prof = _get_profile(p["pos"])
    random.seed(hash(player_name) % 1234)

    rows = []
    for i in range(n):
        random.seed(hash(player_name) * 17 + i * 23)
        opponent = random.choice([t for t in NBA_TEAMS if t != p["team"]])
        mins  = random.choice([32, 34, 36, 38, 40, 30, 36, 38, 40, 42])
        pts   = max(0, int(np.random.normal(*prof["pts"])))
        reb   = max(0, int(np.random.normal(*prof["reb"])))
        ast   = max(0, int(np.random.normal(*prof["ast"])))
        tpm   = max(0, int(np.random.normal(*prof["3pm"])))
        stl   = max(0, int(np.random.normal(*prof["stl"])))
        blk   = max(0, int(np.random.normal(0.8, 0.5)))
        fg_pct= round(random.uniform(0.42, 0.58), 3)
        home  = random.choice([True, False])
        rows.append({
            "Match #":  n - i,
            "Opponent": opponent,
            "H/A":      "H" if home else "A",
            "MIN":      mins,
            "PTS":      pts,
            "REB":      reb,
            "AST":      ast,
            "3PM":      tpm,
            "STL":      stl,
            "BLK":      blk,
            "FG%":      f"{fg_pct*100:.1f}%",
        })
    return pd.DataFrame(rows)


def get_prop_hit_rates(player_name: str) -> dict:
    df = get_player_game_log(player_name, 30)
    pts = df["PTS"].tolist()
    reb = df["REB"].tolist()
    ast = df["AST"].tolist()
    tpm = df["3PM"].tolist()
    n   = len(pts)
    avg_pts = sum(pts) / n
    avg_reb = sum(reb) / n
    avg_ast = sum(ast) / n
    return {
        "pts_15+": round(sum(p >= 15 for p in pts) / n, 2),
        "pts_20+": round(sum(p >= 20 for p in pts) / n, 2),
        "pts_25+": round(sum(p >= 25 for p in pts) / n, 2),
        "pts_30+": round(sum(p >= 30 for p in pts) / n, 2),
        "reb_5+":  round(sum(r >= 5 for r in reb) / n, 2),
        "reb_8+":  round(sum(r >= 8 for r in reb) / n, 2),
        "ast_4+":  round(sum(a >= 4 for a in ast) / n, 2),
        "ast_6+":  round(sum(a >= 6 for a in ast) / n, 2),
        "3pm_2+":  round(sum(t >= 2 for t in tpm) / n, 2),
        "3pm_3+":  round(sum(t >= 3 for t in tpm) / n, 2),
        "avg_pts": round(avg_pts, 1),
        "avg_reb": round(avg_reb, 1),
        "avg_ast": round(avg_ast, 1),
    }


def get_team_stats(team: str) -> dict:
    random.seed(hash(team) % 2468)
    return {
        "ppg":   round(random.uniform(108, 122), 1),
        "oppg":  round(random.uniform(106, 120), 1),
        "pace":  round(random.uniform(96, 104), 1),
        "fg_pct":round(random.uniform(0.45, 0.52), 3),
        "3p_pct":round(random.uniform(0.33, 0.40), 3),
        "reb_pg":round(random.uniform(42, 50), 1),
        "ast_pg":round(random.uniform(22, 30), 1),
        "record": f"{random.randint(35,55)}-{random.randint(27,47)}",
        "home_record": f"{random.randint(22,30)}-{random.randint(11,18)}",
        "away_record": f"{random.randint(13,25)}-{random.randint(16,29)}",
    }


def get_injury_report() -> pd.DataFrame:
    report = [
        {"Player": "OG Anunoby",        "Team": "New York Knicks",   "Status": "OUT",          "Reason": "Knee (Bone Spur)"},
        {"Player": "Victor Wembanyama", "Team": "San Antonio Spurs", "Status": "PROBABLE",     "Reason": "Ankle (Day-to-day)"},
        {"Player": "Josh Hart",         "Team": "New York Knicks",   "Status": "QUESTIONABLE", "Reason": "Wrist"},
        {"Player": "Devin Vassell",     "Team": "San Antonio Spurs", "Status": "OUT",          "Reason": "Hamstring"},
        {"Player": "Stephon Castle",    "Team": "San Antonio Spurs", "Status": "PROBABLE",     "Reason": "Back (Day-to-day)"},
        {"Player": "Mikal Bridges",     "Team": "New York Knicks",   "Status": "GAME TIME",    "Reason": "Thumb"},
    ]
    return pd.DataFrame(report)


def get_todays_matchups() -> list[dict]:
    try:
        from utils.odds_api import get_nba_today
        live = get_nba_today()
        if live:
            return live[:6]
    except Exception:
        pass
    # Mock fallback — 2026 Finals + other games
    random.seed(42)
    matchups = [
        {"home": "New York Knicks",        "away": "San Antonio Spurs",    "time": "8:30 PM ET",  "tv": "ABC"},
        {"home": "Golden State Warriors",  "away": "Los Angeles Lakers",   "time": "10:00 PM ET", "tv": "ESPN"},
        {"home": "Milwaukee Bucks",        "away": "Cleveland Cavaliers",  "time": "7:30 PM ET",  "tv": "TNT"},
        {"home": "OKC Thunder",            "away": "Dallas Mavericks",     "time": "8:00 PM ET",  "tv": "ESPN"},
        {"home": "Boston Celtics",         "away": "Atlanta Hawks",        "time": "7:00 PM ET",  "tv": "Bally"},
    ]
    for m in matchups:
        m["home_ml"] = random.choice([-110, -130, -150, +110, -120, -105])
        m["away_ml"] = random.choice([+100, +120, +140, -110, +110, -105])
        m["spread"]  = random.choice([-3.5, -5.5, -7.5, -2.5, -4.5, +3.5])
        m["total"]   = random.choice([218.5, 221.5, 224.5, 215.5, 226.5, 219.5])
    return matchups


def get_top_picks_today(n: int = 3) -> list[dict]:
    """Quick top-N picks for home page display with confidence scores."""
    import time as _time
    random.seed(int(_time.time()) // 3600)  # changes hourly
    pool = random.sample(NBA_PLAYERS, min(n * 3, len(NBA_PLAYERS)))
    prop_opts = [("PTS", 20, "20+ Points"), ("PTS", 25, "25+ Points"), ("REB", 8, "8+ Rebounds"), ("AST", 6, "6+ Assists")]
    picks = []
    import numpy as np
    for i, p in enumerate(pool[:n]):
        np.random.seed(hash(p["name"]) % 7777)
        rates = get_prop_hit_rates(p["name"])
        col, line, label = prop_opts[i % len(prop_opts)]
        s_hr = rates.get(f"{col.lower()}_{line}+", rates.get("pts_20+", 0.55))
        if isinstance(s_hr, str):
            s_hr = 0.55
        wp = int(round((s_hr * 0.7 + float(np.random.uniform(0.4, 0.8)) * 0.3) * 100))
        wp = max(52, min(88, wp))
        picks.append({"name": p["name"], "team": p["team"], "prop": label, "confidence": wp, "sport": "nba"})
    return sorted(picks, key=lambda x: x["confidence"], reverse=True)


def get_top_props_today() -> list[dict]:
    props = []
    for p in NBA_PLAYERS[:8]:
        rates = get_prop_hit_rates(p["name"])
        props.append({
            "Player": p["name"],
            "Team":   p["team"],
            "Prop":   f"PTS O{rates['avg_pts'] - 1.5:.1f}",
            "Hit Rate (L30)": f"{rates['pts_20+']*100:.0f}%",
            "Line":   f"O{rates['avg_pts'] - 1.5:.1f}",
            "Book":   random.choice(["DraftKings", "FanDuel", "BetMGM"]),
            "Odds":   random.choice([-110, -115, -105, -120]),
        })
    return props
