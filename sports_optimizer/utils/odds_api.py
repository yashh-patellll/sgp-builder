"""
The Odds API wrapper with comprehensive mock-data fallback.
Uses live data when ODDS_API_KEY is set, otherwise returns realistic mock data.
"""
from __future__ import annotations
import os
import random
import requests
from dotenv import load_dotenv

load_dotenv(dotenv_path=str(__import__("pathlib").Path(__file__).parent.parent / ".env"))

ODDS_API_KEY  = os.getenv("ODDS_API_KEY", "").strip()
BASE_URL      = "https://api.the-odds-api.com/v4"

BOOKS_US          = ["draftkings", "fanduel", "betmgm", "caesars", "pointsbet"]
BOOKS_INTL        = ["bet365", "betway", "williamhill", "betfair", "1xbet"]
ALL_BOOKS         = BOOKS_US + BOOKS_INTL
BOOK_DISPLAY_NAMES = {
    "draftkings":  "DraftKings",
    "fanduel":     "FanDuel",
    "betmgm":      "BetMGM",
    "caesars":     "Caesars",
    "pointsbet":   "PointsBet",
    "bet365":      "bet365",
    "betway":      "Betway",
    "williamhill": "William Hill",
    "betfair":     "Betfair",
    "1xbet":       "1xBet",
    "bet9ja":      "Bet9ja",
    "superdraft":  "SuperDraft",
}

ALL_SPORTS = {
    "🏀 Basketball": {
        "NBA":   "basketball_nba",
        "NCAAB": "basketball_ncaab",
        "WNBA":  "basketball_wnba",
    },
    "🏈 Football": {
        "NFL":   "americanfootball_nfl",
        "NCAAF": "americanfootball_ncaaf",
    },
    "⚾ Baseball": {
        "MLB":   "baseball_mlb",
    },
    "🏒 Hockey": {
        "NHL":   "icehockey_nhl",
    },
    "⚽ Soccer": {
        "EPL":             "soccer_epl",
        "La Liga":         "soccer_spain_la_liga",
        "Serie A":         "soccer_italy_serie_a",
        "Bundesliga":      "soccer_germany_bundesliga",
        "Ligue 1":         "soccer_france_ligue_one",
        "Champions League":"soccer_uefa_champs_league",
        "MLS":             "soccer_usa_mls",
        "ISL":             "soccer_india_isl",
    },
    "🏏 Cricket": {
        "IPL":             "cricket_ipl",
        "Test Cricket":    "cricket_test",
        "T20 World Cup":   "cricket_t20_world_cup",
        "BBL":             "cricket_bbl",
        "CPL":             "cricket_cpl",
        "PSL":             "cricket_psl",
    },
    "🎾 Tennis": {
        "ATP":  "tennis_atp",
        "WTA":  "tennis_wta",
    },
    "🏉 Rugby": {
        "Six Nations":       "rugbyunion_six_nations",
        "Super Rugby":       "rugbyunion_super_rugby",
        "Rugby World Cup":   "rugbyunion_world_cup",
    },
    "⛳ Golf": {
        "PGA Tour":      "golf_pga",
        "LIV Golf":      "golf_liv",
        "European Tour": "golf_european",
    },
    "🥊 Combat Sports": {
        "UFC/MMA": "mma_mixed_martial_arts",
        "Boxing":  "boxing",
    },
    "🏎️ Motorsport": {
        "Formula 1": "motorsport_f1",
    },
    "🤼 Kabaddi": {
        "Pro Kabaddi League (PKL)": "kabaddi_pkl",
    },
}


# ── Live API ───────────────────────────────────────────────────────────────

def _live_get(endpoint: str, params: dict) -> list | dict | None:
    if not ODDS_API_KEY:
        return None
    try:
        params["apiKey"] = ODDS_API_KEY
        r = requests.get(f"{BASE_URL}/{endpoint}", params=params, timeout=8)
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return None


# ── Mock data ──────────────────────────────────────────────────────────────

_MOCK_EVENTS = {
    "basketball_nba": [
        ("2026 NBA Finals Game 6 — Knicks vs Spurs", "New York Knicks", "San Antonio Spurs"),
        ("2026 NBA Finals Game 5 — Spurs vs Knicks", "San Antonio Spurs", "New York Knicks"),
        ("2026 NBA Finals Game 4 — Knicks vs Spurs", "New York Knicks", "San Antonio Spurs"),
        ("2026 NBA Finals Game 3 — Spurs vs Knicks", "San Antonio Spurs", "New York Knicks"),
        ("2026 NBA Finals Game 2 — Knicks vs Spurs", "New York Knicks", "San Antonio Spurs"),
    ],
    "americanfootball_nfl": [
        ("Chiefs vs Eagles",           "Kansas City Chiefs", "Philadelphia Eagles"),
        ("Cowboys vs 49ers",           "Dallas Cowboys", "San Francisco 49ers"),
        ("Bills vs Ravens",            "Buffalo Bills", "Baltimore Ravens"),
        ("Dolphins vs Jets",           "Miami Dolphins", "New York Jets"),
    ],
    "soccer_epl": [
        ("Man City vs Arsenal",        "Manchester City", "Arsenal"),
        ("Liverpool vs Chelsea",       "Liverpool", "Chelsea"),
        ("Tottenham vs Man United",    "Tottenham Hotspur", "Manchester United"),
        ("Aston Villa vs Newcastle",   "Aston Villa", "Newcastle United"),
    ],
    "soccer_spain_la_liga": [
        ("Real Madrid vs Barcelona",   "Real Madrid", "Barcelona"),
        ("Atletico vs Villarreal",     "Atletico Madrid", "Villarreal"),
    ],
    "cricket_ipl": [
        ("MI vs CSK",                  "Mumbai Indians", "Chennai Super Kings"),
        ("RCB vs KKR",                 "Royal Challengers Bangalore", "Kolkata Knight Riders"),
        ("GT vs SRH",                  "Gujarat Titans", "Sunrisers Hyderabad"),
        ("DC vs RR",                   "Delhi Capitals", "Rajasthan Royals"),
        ("PBKS vs LSG",                "Punjab Kings", "Lucknow Super Giants"),
    ],
    "cricket_test": [
        ("India vs England",           "India", "England"),
        ("Australia vs Pakistan",      "Australia", "Pakistan"),
        ("New Zealand vs South Africa","New Zealand", "South Africa"),
    ],
    "cricket_t20_world_cup": [
        ("India vs Pakistan",          "India", "Pakistan"),
        ("Australia vs England",       "Australia", "England"),
        ("West Indies vs South Africa","West Indies", "South Africa"),
    ],
    "tennis_atp": [
        ("Djokovic vs Alcaraz",        "Novak Djokovic", "Carlos Alcaraz"),
        ("Sinner vs Medvedev",         "Jannik Sinner", "Daniil Medvedev"),
        ("Zverev vs Rune",             "Alexander Zverev", "Holger Rune"),
    ],
    "tennis_wta": [
        ("Swiatek vs Sabalenka",       "Iga Swiatek", "Aryna Sabalenka"),
        ("Gauff vs Rybakina",          "Coco Gauff", "Elena Rybakina"),
    ],
    "mma_mixed_martial_arts": [
        ("Jones vs Aspinall",          "Jon Jones", "Tom Aspinall"),
        ("Poirier vs Islam",           "Dustin Poirier", "Islam Makhachev"),
        ("Peña vs Nunes",              "Julianna Peña", "Amanda Nunes"),
    ],
    "motorsport_f1": [
        ("Monaco Grand Prix",          "Max Verstappen", "Lewis Hamilton"),
        ("British Grand Prix",         "Charles Leclerc", "Carlos Sainz"),
    ],
    "kabaddi_pkl": [
        ("Jaipur Pink Panthers vs Patna Pirates", "Jaipur Pink Panthers", "Patna Pirates"),
        ("Bengaluru Bulls vs U Mumba",            "Bengaluru Bulls", "U Mumba"),
        ("Dabang Delhi vs Telugu Titans",         "Dabang Delhi", "Telugu Titans"),
        ("Puneri Paltan vs Tamil Thalaivas",      "Puneri Paltan", "Tamil Thalaivas"),
    ],
}


def _mock_odds_row(home_fav: bool = True) -> dict[str, float]:
    """Return a dict of {book: american_odds} for home team moneyline."""
    base = random.choice([-130, -145, -160, -120, -175, +110, +105, -105])
    rows = {}
    for book in ALL_BOOKS:
        noise = random.randint(-10, 10)
        rows[book] = base + noise
    return rows


def get_events(sport_key: str) -> list[dict]:
    """Return list of events for a sport. Falls back to mock data."""
    live = _live_get(f"sports/{sport_key}/events", {"dateFormat": "iso"})
    if live:
        return live

    mock_rows = _MOCK_EVENTS.get(sport_key) or _MOCK_EVENTS.get("basketball_nba")
    events = []
    for i, row in enumerate(mock_rows):
        name, home, away = row
        events.append({
            "id":            f"mock_{sport_key}_{i}",
            "sport_key":     sport_key,
            "commence_time": "2026-06-13T19:00:00Z",
            "home_team":     home,
            "away_team":     away,
            "name":          name,
        })
    return events


def get_odds(event_id: str, sport_key: str, market: str = "h2h") -> dict:
    """
    Return structured odds dict with per-book lines for home / away / draw.
    Falls back to mock data when API key absent.
    """
    # Try live first
    live = _live_get(f"sports/{sport_key}/odds", {
        "eventIds": event_id,
        "markets":  market,
        "regions":  "us,uk,eu,au",
        "oddsFormat": "american",
    })
    if live:
        return _parse_live_odds(live, market)

    # Mock
    return _generate_mock_odds(sport_key)


def _parse_live_odds(data: list, market: str) -> dict:
    if not data:
        return {}
    event = data[0]
    result = {"home_team": event.get("home_team"), "away_team": event.get("away_team"), "books": {}}
    for book in event.get("bookmakers", []):
        name = book["key"]
        for mkt in book.get("markets", []):
            if mkt["key"] == market:
                prices = {o["name"]: o["price"] for o in mkt.get("outcomes", [])}
                result["books"][name] = prices
    return result


def _generate_mock_odds(sport_key: str) -> dict:
    events = _MOCK_EVENTS.get(sport_key, _MOCK_EVENTS["basketball_nba"])
    ev     = random.choice(events)
    name, home, away = ev
    home_base = random.choice([-130, -150, -120, -105, +100, +110])
    draw_base = +260 if "soccer" in sport_key else None

    books_data = {}
    for book in ALL_BOOKS:
        n         = random.randint(-8, 8)
        home_ml   = home_base + n
        away_ml   = _mirror_line(home_ml)
        entry     = {home: home_ml, away: away_ml}
        if draw_base:
            entry["Draw"] = draw_base + random.randint(-15, 15)
        books_data[book] = entry

    return {"home_team": home, "away_team": away, "name": name, "books": books_data}


def _mirror_line(ml: int) -> int:
    """Approximate the opposite side of a two-way market (with vig)."""
    if ml < 0:
        return abs(ml) - random.randint(5, 15)
    else:
        return -(ml + random.randint(5, 15))


def get_nba_today() -> list[dict]:
    """Today's NBA games with moneylines. Returns [] on failure → caller uses mock."""
    data = _live_get("sports/basketball_nba/odds", {
        "regions": "us", "markets": "h2h,spreads,totals",
        "oddsFormat": "american", "dateFormat": "iso",
    })
    if not data:
        return []
    games = []
    for ev in data:
        row = {
            "id":   ev["id"],
            "home": ev["home_team"],
            "away": ev["away_team"],
            "time": ev["commence_time"][:16].replace("T", " ") + " UTC",
            "home_ml": -110, "away_ml": +100,
            "spread": -3.5, "total": 220.5,
        }
        for bm in ev.get("bookmakers", []):
            for mkt in bm.get("markets", []):
                if mkt["key"] == "h2h":
                    for o in mkt["outcomes"]:
                        if o["name"] == ev["home_team"]:
                            row["home_ml"] = o["price"]
                        else:
                            row["away_ml"] = o["price"]
                    break
            break
        games.append(row)
    return games


def get_nba_live() -> list[dict]:
    """In-progress NBA games. Falls back to [] silently."""
    data = _live_get("sports/basketball_nba/scores", {"daysFrom": 1})
    return [g for g in (data or []) if g.get("completed") is False]


def get_all_sports_list() -> list[dict]:
    """Flat list of all sport categories for UI display."""
    sports = []
    for category, items in ALL_SPORTS.items():
        for name, key in items.items():
            sports.append({"category": category, "name": name, "key": key})
    return sports


def api_key_status() -> dict:
    if ODDS_API_KEY:
        try:
            r = requests.get(f"{BASE_URL}/sports", params={"apiKey": ODDS_API_KEY}, timeout=5)
            remaining = r.headers.get("x-requests-remaining", "?")
            used      = r.headers.get("x-requests-used", "?")
            return {"active": True, "remaining": remaining, "used": used}
        except Exception:
            pass
    return {"active": False, "remaining": "N/A", "used": "N/A"}
