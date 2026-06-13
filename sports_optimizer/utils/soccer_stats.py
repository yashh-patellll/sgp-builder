"""
Soccer / football statistics module — 2025/26 season realistic mock data.
"""
from __future__ import annotations
import os
import random
import pandas as pd
import numpy as np

LEAGUES = {
    "Premier League":    {"code": "PL",  "country": "England",  "flag": "🏴󠁧󠁢󠁥󠁮󠁧󠁿"},
    "La Liga":           {"code": "PD",  "country": "Spain",    "flag": "🇪🇸"},
    "Serie A":           {"code": "SA",  "country": "Italy",    "flag": "🇮🇹"},
    "Bundesliga":        {"code": "BL1", "country": "Germany",  "flag": "🇩🇪"},
    "Ligue 1":           {"code": "FL1", "country": "France",   "flag": "🇫🇷"},
    "Champions League":  {"code": "CL",  "country": "Europe",   "flag": "🇪🇺"},
    "MLS":               {"code": "MLS", "country": "USA",      "flag": "🇺🇸"},
    "ISL":               {"code": "ISL", "country": "India",    "flag": "🇮🇳"},
}

EPL_TEAMS = [
    "Manchester City", "Arsenal", "Liverpool", "Chelsea", "Tottenham Hotspur",
    "Manchester United", "Newcastle United", "Aston Villa", "Brighton",
    "West Ham United", "Crystal Palace", "Wolverhampton", "Nottm Forest",
    "Everton", "Brentford", "Fulham", "Bournemouth", "Burnley", "Sheffield Utd", "Luton Town",
]
LA_LIGA_TEAMS  = ["Real Madrid","Barcelona","Atletico Madrid","Sevilla","Real Sociedad","Villarreal","Athletic Bilbao","Real Betis","Valencia","Celta Vigo"]
SERIE_A_TEAMS  = ["Inter Milan","AC Milan","Juventus","Napoli","Fiorentina","Lazio","AS Roma","Atalanta","Torino","Bologna"]
BUNDESLIGA_TEAMS = ["Bayern Munich","Borussia Dortmund","RB Leipzig","Bayer Leverkusen","Union Berlin","Freiburg","Wolfsburg","Frankfurt","Mainz","Hoffenheim"]
LIGUE1_TEAMS   = ["PSG","Marseille","Lyon","Monaco","Lens","Lille","Nice","Rennes","Strasbourg","Montpellier"]
ISL_TEAMS      = ["Mumbai City FC","ATK Mohun Bagan","Bengaluru FC","Kerala Blasters","Hyderabad FC","Chennaiyin FC","FC Goa","Jamshedpur FC","NorthEast United","Odisha FC"]

TEAMS_BY_LEAGUE = {
    "Premier League": EPL_TEAMS, "La Liga": LA_LIGA_TEAMS, "Serie A": SERIE_A_TEAMS,
    "Bundesliga": BUNDESLIGA_TEAMS, "Ligue 1": LIGUE1_TEAMS, "ISL": ISL_TEAMS,
}

# 2025/26 season realistic xG and scoring stats
TOP_PLAYERS = [
    {"name": "Erling Haaland",  "team": "Manchester City", "position": "FW", "country": "Norway",  "xg_per90": 0.91, "score_rate": 0.7,  "assist_rate": 0.2},
    {"name": "Mohamed Salah",   "team": "Liverpool",       "position": "FW", "country": "Egypt",   "xg_per90": 0.72, "score_rate": 0.6,  "assist_rate": 0.35},
    {"name": "Cole Palmer",     "team": "Chelsea",         "position": "FW", "country": "England", "xg_per90": 0.58, "score_rate": 0.5,  "assist_rate": 0.45},
    {"name": "Harry Kane",      "team": "Bayern Munich",   "position": "FW", "country": "England", "xg_per90": 0.83, "score_rate": 0.6,  "assist_rate": 0.25},
    {"name": "Bukayo Saka",     "team": "Arsenal",         "position": "FW", "country": "England", "xg_per90": 0.52, "score_rate": 0.48, "assist_rate": 0.42},
    {"name": "Phil Foden",      "team": "Manchester City", "position": "FW", "country": "England", "xg_per90": 0.55, "score_rate": 0.5,  "assist_rate": 0.38},
    {"name": "Vinicius Jr.",    "team": "Real Madrid",     "position": "FW", "country": "Brazil",  "xg_per90": 0.65, "score_rate": 0.55, "assist_rate": 0.3},
    {"name": "Kylian Mbappé",   "team": "Real Madrid",     "position": "FW", "country": "France",  "xg_per90": 0.78, "score_rate": 0.62, "assist_rate": 0.28},
    {"name": "Jude Bellingham", "team": "Real Madrid",     "position": "MF", "country": "England", "xg_per90": 0.48, "score_rate": 0.42, "assist_rate": 0.35},
    {"name": "Lautaro Martínez","team": "Inter Milan",     "position": "FW", "country": "Argentina","xg_per90": 0.76,"score_rate": 0.58, "assist_rate": 0.2},
    {"name": "Pedri",           "team": "Barcelona",       "position": "MF", "country": "Spain",   "xg_per90": 0.22, "score_rate": 0.3,  "assist_rate": 0.5},
    {"name": "Martin Odegaard", "team": "Arsenal",         "position": "MF", "country": "Norway",  "xg_per90": 0.38, "score_rate": 0.38, "assist_rate": 0.48},
    {"name": "Kevin De Bruyne", "team": "Manchester City", "position": "MF", "country": "Belgium", "xg_per90": 0.35, "score_rate": 0.3,  "assist_rate": 0.55},
    {"name": "Leandro Trossard","team": "Arsenal",         "position": "FW", "country": "Belgium", "xg_per90": 0.44, "score_rate": 0.42, "assist_rate": 0.3},
    {"name": "Son Heung-min",   "team": "Tottenham Hotspur","position": "FW","country": "South Korea","xg_per90": 0.51,"score_rate": 0.46,"assist_rate": 0.32},
]


def get_league_table(league: str) -> pd.DataFrame:
    teams = TEAMS_BY_LEAGUE.get(league, EPL_TEAMS)
    rows  = []
    for i, team in enumerate(teams):
        random.seed(hash(team + league) % 9999)
        played = random.randint(30, 38)
        w = random.randint(8, played - 4)
        d = random.randint(2, played - w - 2)
        l = played - w - d
        gf = w * random.randint(2, 3) + d
        ga = l * random.randint(1, 2) + d
        rows.append({
            "Pos": i+1, "Team": team,
            "P": played, "W": w, "D": d, "L": l,
            "GF": gf, "GA": ga, "GD": gf-ga,
            "Pts": w*3+d,
            "Form": "".join(random.choices(["W","D","L"], weights=[50,20,30], k=5)),
        })
    df = pd.DataFrame(rows).sort_values("Pts", ascending=False).reset_index(drop=True)
    df["Pos"] = range(1, len(df)+1)
    return df


def get_player_stats(player_name: str, n: int = 10) -> pd.DataFrame:
    p = next((pl for pl in TOP_PLAYERS if pl["name"] == player_name), None)
    xg_base  = p["xg_per90"] if p else 0.4
    sr_base  = p["score_rate"] if p else 0.4
    ast_base = p["assist_rate"] if p else 0.3
    rows = []
    for i in range(n):
        random.seed(hash(player_name) * 13 + i * 7)
        np.random.seed(hash(player_name) * 5 + i)
        goals   = 1 if random.random() < sr_base else 0
        xg      = round(max(0, np.random.normal(xg_base, 0.25)), 2)
        shots   = max(0, int(np.random.normal(xg_base * 5, 1.5)))
        assists = 1 if random.random() < ast_base else 0
        rows.append({
            "Match #":    n - i,
            "Opponent":   random.choice(EPL_TEAMS),
            "Goals":      goals,
            "xG":         xg,
            "Shots":      shots,
            "SoT":        max(0, min(shots, int(np.random.normal(shots * 0.45, 0.8)))),
            "Assists":    assists,
            "Key Passes": max(0, int(np.random.normal(2.2, 1))),
            "Mins":       random.choice([90, 90, 90, 75, 82, 65]),
        })
    return pd.DataFrame(rows)


def get_match_prediction(home_team: str, away_team: str) -> dict:
    random.seed(hash(f"{home_team}{away_team}") % 4444)
    home_xg  = round(random.uniform(1.1, 2.8), 2)
    away_xg  = round(random.uniform(0.7, 2.0), 2)
    diff     = home_xg - away_xg
    home_win = round(max(0.1, min(0.8, 0.45 + diff * 0.12)), 2)
    draw     = round(random.uniform(0.22, 0.32), 2)
    away_win = round(max(0.05, 1 - home_win - draw), 2)
    return {
        "home_team": home_team, "away_team": away_team,
        "home_xg": home_xg, "away_xg": away_xg,
        "home_win": home_win, "draw": draw, "away_win": away_win,
        "btts_prob": round(random.uniform(0.40, 0.70), 2),
        "over25_prob": round(random.uniform(0.50, 0.75), 2),
        "cs_home_prob": round(random.uniform(0.25, 0.50), 2),
        "cs_away_prob": round(random.uniform(0.15, 0.35), 2),
        "predicted_score": f"{round(home_xg):d}–{round(away_xg):d}",
        "confidence": "High" if abs(diff) > 0.7 else "Medium" if abs(diff) > 0.3 else "Low",
        "corners_over85_prob": round(random.uniform(0.45, 0.72), 2),
    }


def get_h2h(team1: str, team2: str) -> dict:
    random.seed(hash(f"{team1}{team2}") % 3333)
    total  = random.randint(12, 30)
    t1wins = random.randint(3, total - 3)
    draws  = random.randint(2, min(8, total - t1wins - 1))
    t2wins = total - t1wins - draws
    return {
        "team1": team1, "team2": team2, "total": total,
        "team1_wins": t1wins, "draws": draws, "team2_wins": t2wins,
        "avg_goals_per_match": round(random.uniform(2.2, 3.8), 1),
        "btts_pct": random.randint(45, 75),
        "over25_pct": random.randint(50, 80),
    }


def get_form_last5(team: str) -> list[str]:
    random.seed(hash(team) % 5555)
    return random.choices(["W", "D", "L"], weights=[50, 20, 30], k=5)


def get_clean_sheet_stats(team: str, n: int = 10) -> dict:
    random.seed(hash(team + "cs") % 8888)
    cs_count = random.randint(2, 6)
    return {
        "last_n": n, "clean_sheets": cs_count,
        "rate": round(cs_count / n, 2),
        "goals_conceded_avg": round(random.uniform(0.8, 1.8), 2),
    }


def get_upcoming_matches() -> list[dict]:
    return [
        {"match": "Man City vs Arsenal",  "home": "Man City",  "away": "Arsenal",    "league": "EPL",        "date": "Jun 14", "time": "17:30 BST"},
        {"match": "Real Madrid vs Barca", "home": "Real Madrid","away": "Barcelona", "league": "La Liga",    "date": "Jun 14", "time": "21:00 CET"},
        {"match": "Bayern vs Dortmund",   "home": "Bayern Munich","away": "B. Dortmund","league": "Bundesliga","date": "Jun 15", "time": "18:30 CET"},
        {"match": "PSG vs Marseille",     "home": "PSG",        "away": "Marseille",  "league": "Ligue 1",   "date": "Jun 15", "time": "21:00 CET"},
        {"match": "Inter vs Juventus",    "home": "Inter Milan","away": "Juventus",   "league": "Serie A",   "date": "Jun 16", "time": "20:45 CET"},
        {"match": "Liverpool vs Chelsea", "home": "Liverpool",  "away": "Chelsea",    "league": "EPL",       "date": "Jun 16", "time": "15:00 BST"},
    ]
