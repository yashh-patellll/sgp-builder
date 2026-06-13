"""
Cricket statistics module — 2026 IPL season realistic mock data.
"""
from __future__ import annotations
import random
import pandas as pd
import numpy as np

IPL_TEAMS = {
    "Mumbai Indians":               {"abbr": "MI",   "color": "#004BA0"},
    "Chennai Super Kings":          {"abbr": "CSK",  "color": "#FFCC00"},
    "Royal Challengers Bangalore":  {"abbr": "RCB",  "color": "#EC1C24"},
    "Kolkata Knight Riders":        {"abbr": "KKR",  "color": "#3A225D"},
    "Delhi Capitals":               {"abbr": "DC",   "color": "#004C93"},
    "Rajasthan Royals":             {"abbr": "RR",   "color": "#EA1A85"},
    "Sunrisers Hyderabad":          {"abbr": "SRH",  "color": "#F7A721"},
    "Punjab Kings":                 {"abbr": "PBKS", "color": "#DCDDDF"},
    "Gujarat Titans":               {"abbr": "GT",   "color": "#1C1C1C"},
    "Lucknow Super Giants":         {"abbr": "LSG",  "color": "#A72056"},
}

VENUES = {
    "Wankhede Stadium, Mumbai":          {"avg_score": 178, "batting_friendly": True,  "spin_assist": False, "dew_factor": True},
    "M. Chinnaswamy Stadium, Bangalore": {"avg_score": 185, "batting_friendly": True,  "spin_assist": False, "dew_factor": False},
    "Eden Gardens, Kolkata":             {"avg_score": 165, "batting_friendly": False, "spin_assist": True,  "dew_factor": True},
    "MA Chidambaram Stadium, Chennai":   {"avg_score": 155, "batting_friendly": False, "spin_assist": True,  "dew_factor": False},
    "Narendra Modi Stadium, Ahmedabad":  {"avg_score": 170, "batting_friendly": True,  "spin_assist": False, "dew_factor": False},
    "Rajiv Gandhi Stadium, Hyderabad":   {"avg_score": 168, "batting_friendly": True,  "spin_assist": False, "dew_factor": True},
    "Arun Jaitley Stadium, Delhi":       {"avg_score": 172, "batting_friendly": True,  "spin_assist": False, "dew_factor": False},
    "PCA Stadium, Mohali":               {"avg_score": 175, "batting_friendly": True,  "spin_assist": False, "dew_factor": True},
    "Sawai Mansingh Stadium, Jaipur":    {"avg_score": 162, "batting_friendly": False, "spin_assist": True,  "dew_factor": False},
    "BRSABV Ekana Stadium, Lucknow":     {"avg_score": 169, "batting_friendly": True,  "spin_assist": False, "dew_factor": True},
}

# 2026 IPL season realistic stats (avg_runs = season avg, hit30/hit50 = fraction of innings)
BATTERS = [
    {"name": "Virat Kohli",      "team": "Royal Challengers Bangalore", "role": "Batsman",     "batting_style": "RHB", "avg_runs": 52, "hit30": 0.7, "hit50": 0.4, "strike_rate": 148},
    {"name": "Rohit Sharma",     "team": "Mumbai Indians",              "role": "Batsman",     "batting_style": "RHB", "avg_runs": 38, "hit30": 0.5, "hit50": 0.25, "strike_rate": 142},
    {"name": "Yashasvi Jaiswal", "team": "Rajasthan Royals",           "role": "Batsman",     "batting_style": "LHB", "avg_runs": 61, "hit30": 0.72, "hit50": 0.5, "strike_rate": 165},
    {"name": "Suryakumar Yadav", "team": "Mumbai Indians",             "role": "Batsman",     "batting_style": "RHB", "avg_runs": 44, "hit30": 0.68, "hit50": 0.32, "strike_rate": 175},
    {"name": "Hardik Pandya",    "team": "Mumbai Indians",             "role": "All-rounder", "batting_style": "RHB", "avg_runs": 28, "hit30": 0.45, "hit50": 0.15, "strike_rate": 155},
    {"name": "Shubman Gill",     "team": "Gujarat Titans",             "role": "Batsman",     "batting_style": "RHB", "avg_runs": 42, "hit30": 0.62, "hit50": 0.3, "strike_rate": 143},
    {"name": "KL Rahul",         "team": "Lucknow Super Giants",       "role": "WK-Batsman",  "batting_style": "RHB", "avg_runs": 36, "hit30": 0.55, "hit50": 0.22, "strike_rate": 138},
    {"name": "Jos Buttler",      "team": "Rajasthan Royals",           "role": "WK-Batsman",  "batting_style": "RHB", "avg_runs": 41, "hit30": 0.58, "hit50": 0.28, "strike_rate": 152},
    {"name": "Rishabh Pant",     "team": "Delhi Capitals",             "role": "WK-Batsman",  "batting_style": "LHB", "avg_runs": 33, "hit30": 0.5, "hit50": 0.2, "strike_rate": 160},
    {"name": "MS Dhoni",         "team": "Chennai Super Kings",        "role": "WK-Batsman",  "batting_style": "RHB", "avg_runs": 22, "hit30": 0.3, "hit50": 0.1, "strike_rate": 162},
]

BOWLERS = [
    {"name": "Jasprit Bumrah",      "team": "Mumbai Indians",              "role": "Bowler",     "bowling_style": "RF",    "avg_wickets": 2.8, "hit2wkts": 0.6, "avg_economy": 7.2},
    {"name": "Ravindra Jadeja",     "team": "Chennai Super Kings",         "role": "All-rounder","bowling_style": "LSpin", "avg_wickets": 1.8, "hit2wkts": 0.4, "avg_economy": 7.8},
    {"name": "Yuzvendra Chahal",    "team": "Rajasthan Royals",           "role": "Bowler",     "bowling_style": "LBG",   "avg_wickets": 2.2, "hit2wkts": 0.52, "avg_economy": 8.1},
    {"name": "Pat Cummins",         "team": "Kolkata Knight Riders",       "role": "Bowler",     "bowling_style": "RF",    "avg_wickets": 2.0, "hit2wkts": 0.48, "avg_economy": 8.4},
    {"name": "Rashid Khan",         "team": "Gujarat Titans",             "role": "Bowler",     "bowling_style": "LBG",   "avg_wickets": 2.4, "hit2wkts": 0.55, "avg_economy": 7.5},
    {"name": "Mohammed Shami",      "team": "Gujarat Titans",             "role": "Bowler",     "bowling_style": "RF",    "avg_wickets": 2.1, "hit2wkts": 0.5, "avg_economy": 8.0},
    {"name": "Arshdeep Singh",      "team": "Punjab Kings",               "role": "Bowler",     "bowling_style": "LF",    "avg_wickets": 1.9, "hit2wkts": 0.45, "avg_economy": 8.3},
    {"name": "Kuldeep Yadav",       "team": "Delhi Capitals",             "role": "Bowler",     "bowling_style": "LSpin", "avg_wickets": 2.0, "hit2wkts": 0.47, "avg_economy": 8.2},
]


def get_player_batting_history(player_name: str, n: int = 10) -> pd.DataFrame:
    p = next((b for b in BATTERS if b["name"] == player_name), BATTERS[0])
    avg = p["avg_runs"]
    rows = []
    for i in range(n):
        random.seed(hash(player_name) * 7 + i * 13)
        np.random.seed(hash(player_name) * 3 + i)
        runs  = max(0, int(np.random.normal(avg, avg * 0.45)))
        balls = max(1, int(runs / (p["strike_rate"] / 100) + np.random.normal(0, 5)))
        fours = max(0, runs // 14 + random.randint(-1, 2))
        sixes = max(0, runs // 28 + random.randint(0, 2))
        sr    = round(runs / balls * 100, 1) if balls else 0
        rows.append({
            "Match #":  n - i,
            "Opponent": random.choice(list(IPL_TEAMS.keys())),
            "Runs":     runs,
            "Balls":    balls,
            "4s":       fours,
            "6s":       sixes,
            "SR":       sr,
            "Dismissed": "Yes" if random.random() > 0.25 else "DNB",
        })
    return pd.DataFrame(rows)


def get_player_bowling_history(player_name: str, n: int = 10) -> pd.DataFrame:
    p = next((b for b in BOWLERS if b["name"] == player_name), BOWLERS[0])
    rows = []
    for i in range(n):
        random.seed(hash(player_name) * 11 + i * 17)
        np.random.seed(hash(player_name) * 5 + i)
        overs = random.choice([3, 4, 4, 4, 4])
        wkts  = max(0, int(np.random.poisson(p["avg_wickets"])))
        eco   = round(max(4.5, np.random.normal(p["avg_economy"], 1.2)), 2)
        runs_c = int(overs * eco)
        rows.append({
            "Match #":  n - i,
            "Opponent": random.choice(list(IPL_TEAMS.keys())),
            "Overs":    overs,
            "Runs":     runs_c,
            "Wickets":  wkts,
            "Economy":  eco,
            "Dots":     max(0, int(overs * 6 * 0.35 + random.randint(-3, 3))),
        })
    return pd.DataFrame(rows)


def get_ipl_standings() -> pd.DataFrame:
    rows = []
    for team in IPL_TEAMS:
        random.seed(hash(team) % 9999)
        played = random.randint(10, 14)
        won    = random.randint(3, played)
        rows.append({
            "Team": team, "Abbr": IPL_TEAMS[team]["abbr"],
            "P": played, "W": won, "L": played - won,
            "NRR": round(random.uniform(-0.8, 1.2), 3),
            "Pts": won * 2,
        })
    df = pd.DataFrame(rows).sort_values("Pts", ascending=False).reset_index(drop=True)
    df.index += 1
    return df


def get_h2h_record(team1: str, team2: str) -> dict:
    random.seed(hash(f"{team1}{team2}") % 9999)
    total = random.randint(15, 40)
    t1_wins = random.randint(5, total - 5)
    return {
        "team1": team1, "team2": team2, "total": total,
        "team1_wins": t1_wins, "team2_wins": total - t1_wins,
        "last_winner": random.choice([team1, team2]),
        "last_margin": f"{random.randint(4,50)} runs" if random.random() > 0.5 else f"{random.randint(1,9)} wickets",
    }


def get_venue_stats(venue: str) -> dict:
    return VENUES.get(venue, {"avg_score": 165, "batting_friendly": True, "spin_assist": False, "dew_factor": False})


def get_toss_impact(venue: str) -> dict:
    v = get_venue_stats(venue)
    bat_first_wins = 45 if v["dew_factor"] else 55
    return {
        "bat_first_win_pct":   bat_first_wins,
        "field_first_win_pct": 100 - bat_first_wins,
        "recommended_choice":  "Field First" if v["dew_factor"] else "Bat First",
        "reason": "Dew factor aids chasing team at night" if v["dew_factor"] else "Pitch deteriorates — batting first preferable",
    }


def get_pitch_report(venue: str) -> dict:
    v = get_venue_stats(venue)
    if v["batting_friendly"]:
        rating = "Batting Paradise"; desc = "Flat, true surface with good carry. Expect big scores."; color = "#00ff88"
        pred = f"Predicted total: {v['avg_score']-10}–{v['avg_score']+20}"
    elif v["spin_assist"]:
        rating = "Spin-Friendly"; desc = "Low, slow pitch with turn. Spinners will dominate."; color = "#fbbf24"
        pred = f"Predicted total: {v['avg_score']-15}–{v['avg_score']+5}"
    else:
        rating = "Balanced Track"; desc = "Good pitch for both bat and ball."; color = "#38bdf8"
        pred = f"Predicted total: {v['avg_score']-8}–{v['avg_score']+12}"
    return {"rating": rating, "description": desc, "prediction": pred, "color": color, **v}


def get_prop_hit_rates(player_name: str) -> dict:
    p = next((b for b in BATTERS if b["name"] == player_name), None)
    if p:
        avg = p["avg_runs"]
        return {
            "runs_15+": min(0.95, p["hit30"] + 0.15),
            "runs_25+": min(0.92, p["hit30"] + 0.08),
            "runs_30+": p["hit30"],
            "runs_50+": p["hit50"],
            "6s_1+":    round(random.uniform(0.55, 0.80), 2),
            "6s_2+":    round(random.uniform(0.35, 0.60), 2),
            "4s_2+":    round(random.uniform(0.60, 0.85), 2),
            "avg_runs": avg,
            "avg_6s":   round(avg / 28, 1),
        }
    hist = get_player_batting_history(player_name, 30)
    runs = hist["Runs"].tolist(); sixes = hist["6s"].tolist(); fours = hist["4s"].tolist()
    return {
        "runs_15+": round(sum(r >= 15 for r in runs) / len(runs), 2),
        "runs_25+": round(sum(r >= 25 for r in runs) / len(runs), 2),
        "runs_30+": round(sum(r >= 30 for r in runs) / len(runs), 2),
        "runs_50+": round(sum(r >= 50 for r in runs) / len(runs), 2),
        "6s_1+":    round(sum(s >= 1 for s in sixes) / len(sixes), 2),
        "6s_2+":    round(sum(s >= 2 for s in sixes) / len(sixes), 2),
        "4s_2+":    round(sum(f >= 2 for f in fours) / len(fours), 2),
        "avg_runs": round(sum(runs) / len(runs), 1),
        "avg_6s":   round(sum(sixes) / len(sixes), 1),
    }


def get_bowling_prop_hit_rates(player_name: str) -> dict:
    p = next((b for b in BOWLERS if b["name"] == player_name), None)
    if p:
        return {
            "wkts_1+": min(0.95, p["hit2wkts"] + 0.25),
            "wkts_2+": p["hit2wkts"],
            "wkts_3+": max(0.1, p["hit2wkts"] - 0.25),
            "eco_<8.5": round(1 - max(0, (p["avg_economy"] - 7.5) / 3), 2),
            "eco_<9.5": round(1 - max(0, (p["avg_economy"] - 8.5) / 3), 2),
            "avg_wkts": p["avg_wickets"],
            "avg_eco":  p["avg_economy"],
        }
    hist = get_player_bowling_history(player_name, 30)
    wkts = hist["Wickets"].tolist(); eco = hist["Economy"].tolist()
    return {
        "wkts_1+": round(sum(w >= 1 for w in wkts) / len(wkts), 2),
        "wkts_2+": round(sum(w >= 2 for w in wkts) / len(wkts), 2),
        "wkts_3+": round(sum(w >= 3 for w in wkts) / len(wkts), 2),
        "eco_<8.5": round(sum(e < 8.5 for e in eco) / len(eco), 2),
        "eco_<9.5": round(sum(e < 9.5 for e in eco) / len(eco), 2),
        "avg_wkts": round(sum(wkts) / len(wkts), 2),
        "avg_eco":  round(sum(eco) / len(eco), 2),
    }


def get_weather_impact(venue: str) -> dict:
    city_weather = {
        "Wankhede Stadium, Mumbai":          {"temp": 31, "humidity": 82, "rain_chance": 15, "wind": 12},
        "M. Chinnaswamy Stadium, Bangalore": {"temp": 24, "humidity": 70, "rain_chance": 20, "wind": 8},
        "Eden Gardens, Kolkata":             {"temp": 34, "humidity": 85, "rain_chance": 10, "wind": 10},
        "MA Chidambaram Stadium, Chennai":   {"temp": 35, "humidity": 80, "rain_chance":  5, "wind": 14},
        "Narendra Modi Stadium, Ahmedabad":  {"temp": 37, "humidity": 35, "rain_chance":  3, "wind": 18},
        "Rajiv Gandhi Stadium, Hyderabad":   {"temp": 33, "humidity": 65, "rain_chance": 12, "wind": 10},
        "Arun Jaitley Stadium, Delhi":       {"temp": 38, "humidity": 40, "rain_chance":  5, "wind": 16},
    }
    w = city_weather.get(venue, {"temp": 30, "humidity": 60, "rain_chance": 10, "wind": 12})
    w["dls_risk"] = "High" if w["rain_chance"] > 30 else "Medium" if w["rain_chance"] > 15 else "Low"
    w["impact"]   = "Dew will assist chasers" if w["humidity"] > 75 else "Normal conditions"
    return w


def get_fantasy_lineup(team: str) -> list[dict]:
    random.seed(hash(team) % 777)
    batters_pool = [b for b in BATTERS if b["team"] == team]
    bowlers_pool = [b for b in BOWLERS if b["team"] == team]
    if len(batters_pool) < 3: batters_pool = BATTERS[:5]
    if len(bowlers_pool) < 2: bowlers_pool = BOWLERS[:3]
    lineup = []
    for p in random.sample(batters_pool, min(5, len(batters_pool))):
        lineup.append({**p, "credits": round(random.uniform(8.0, 10.5), 1),
                       "sel_pct": f"{random.randint(40,95)}%",
                       "expected_pts": round(random.uniform(35, 90), 1)})
    for p in random.sample(bowlers_pool, min(4, len(bowlers_pool))):
        lineup.append({**p, "credits": round(random.uniform(7.5, 10.0), 1),
                       "sel_pct": f"{random.randint(25,80)}%",
                       "expected_pts": round(random.uniform(25, 75), 1)})
    return sorted(lineup, key=lambda x: x["expected_pts"], reverse=True)


def get_upcoming_matches() -> list[dict]:
    return [
        {"match": "MI vs CSK",  "home": "MI",  "away": "CSK",  "date": "Jun 14", "time": "19:30 IST", "venue": "Wankhede Stadium, Mumbai",        "format": "T20"},
        {"match": "RCB vs KKR", "home": "RCB", "away": "KKR",  "date": "Jun 15", "time": "15:30 IST", "venue": "M. Chinnaswamy Stadium, Bangalore","format": "T20"},
        {"match": "India vs England", "home": "India","away": "England","date": "Jun 18","time": "09:30 IST","venue": "Eden Gardens, Kolkata","format": "Test"},
        {"match": "GT vs SRH",  "home": "GT",  "away": "SRH",  "date": "Jun 16", "time": "19:30 IST", "venue": "Narendra Modi Stadium, Ahmedabad", "format": "T20"},
        {"match": "DC vs RR",   "home": "DC",  "away": "RR",   "date": "Jun 17", "time": "19:30 IST", "venue": "Arun Jaitley Stadium, Delhi",      "format": "T20"},
    ]
