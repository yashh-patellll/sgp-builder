"""
EV, Kelly Criterion, vig removal, and odds conversion utilities.
All functions are pure — no side effects.
"""
from __future__ import annotations
import math


# ── Odds conversions ───────────────────────────────────────────────────────

def american_to_decimal(american: float) -> float:
    if american > 0:
        return round(american / 100 + 1, 4)
    else:
        return round(100 / abs(american) + 1, 4)


def decimal_to_american(decimal: float) -> int:
    if decimal >= 2.0:
        return int(round((decimal - 1) * 100))
    else:
        return int(round(-100 / (decimal - 1)))


def american_to_implied_prob(american: float) -> float:
    if american > 0:
        return round(100 / (american + 100), 4)
    else:
        return round(abs(american) / (abs(american) + 100), 4)


def decimal_to_implied_prob(decimal: float) -> float:
    return round(1 / decimal, 4) if decimal > 0 else 0.0


def implied_prob_to_american(prob: float) -> int:
    if prob <= 0 or prob >= 1:
        return 0
    if prob < 0.5:
        return int(round((1 - prob) / prob * 100))
    else:
        return int(round(-prob / (1 - prob) * 100))


# ── Vig / juice ────────────────────────────────────────────────────────────

def calculate_vig(odds_a: float, odds_b: float) -> float:
    """Return vig as a percentage (e.g. 4.76 for a standard -110/-110 line)."""
    pa = american_to_implied_prob(odds_a)
    pb = american_to_implied_prob(odds_b)
    total = pa + pb
    vig = (total - 1) * 100
    return round(vig, 2)


def remove_vig(odds_a: float, odds_b: float) -> tuple[float, float]:
    """Return vig-free (true) probabilities for a two-way market."""
    pa = american_to_implied_prob(odds_a)
    pb = american_to_implied_prob(odds_b)
    total = pa + pb
    return round(pa / total, 4), round(pb / total, 4)


def remove_vig_three_way(o1: float, o2: float, o3: float) -> tuple[float, float, float]:
    p1, p2, p3 = (american_to_implied_prob(o) for o in (o1, o2, o3))
    total = p1 + p2 + p3
    return round(p1/total, 4), round(p2/total, 4), round(p3/total, 4)


# ── Expected Value ─────────────────────────────────────────────────────────

def calculate_ev(true_prob: float, decimal_odds: float) -> float:
    """
    Expected value as a percentage of stake.
    Positive EV = +edge over the book.
    """
    ev = (true_prob * (decimal_odds - 1)) - (1 - true_prob)
    return round(ev * 100, 2)


def ev_from_american(true_prob: float, american_odds: float) -> float:
    return calculate_ev(true_prob, american_to_decimal(american_odds))


def edge_from_lines(our_line: float, book_line: float) -> float:
    """
    Edge in % when we think the true odds are `our_line` and the book offers `book_line`.
    Both in American format.
    """
    true_prob  = american_to_implied_prob(our_line)
    book_dec   = american_to_decimal(book_line)
    return calculate_ev(true_prob, book_dec)


# ── Kelly Criterion ────────────────────────────────────────────────────────

def kelly(bankroll: float, true_prob: float, decimal_odds: float,
          fraction: float = 0.25) -> dict:
    """
    fractional Kelly.
    Returns recommended stake in dollars and as a % of bankroll.
    """
    b = decimal_odds - 1
    q = 1 - true_prob
    full_kelly_frac = (b * true_prob - q) / b
    frac_kelly = max(0, full_kelly_frac * fraction)
    stake = round(bankroll * frac_kelly, 2)
    return {
        "full_kelly_pct":  round(full_kelly_frac * 100, 2),
        "frac_kelly_pct":  round(frac_kelly * 100, 2),
        "recommended_stake": stake,
        "edge_pct": round(full_kelly_frac * 100, 2),
    }


# ── Parlay math ────────────────────────────────────────────────────────────

def parlay_decimal(leg_decimal_odds: list[float]) -> float:
    result = 1.0
    for o in leg_decimal_odds:
        result *= o
    return round(result, 4)


def parlay_american(leg_american_odds: list[float]) -> int:
    decimals = [american_to_decimal(o) for o in leg_american_odds]
    combo    = parlay_decimal(decimals)
    return decimal_to_american(combo)


def parlay_true_prob(leg_true_probs: list[float]) -> float:
    result = 1.0
    for p in leg_true_probs:
        result *= p
    return round(result, 6)


def parlay_ev(leg_american_odds: list[float], leg_true_probs: list[float]) -> float:
    total_dec  = parlay_decimal([american_to_decimal(o) for o in leg_american_odds])
    true_p     = parlay_true_prob(leg_true_probs)
    return calculate_ev(true_p, total_dec)


# ── Book comparison ────────────────────────────────────────────────────────

def best_book(odds_dict: dict[str, float]) -> tuple[str, float]:
    """Return (book_name, american_odds) for the best available line."""
    return max(odds_dict.items(), key=lambda kv: american_to_decimal(kv[1]))


def profit_difference(best_odds: float, worst_odds: float, stake: float = 100) -> float:
    """How much more profit you'd make on best vs worst book for a given stake."""
    best_profit  = (american_to_decimal(best_odds) - 1) * stake
    worst_profit = (american_to_decimal(worst_odds) - 1) * stake
    return round(best_profit - worst_profit, 2)


# ── Hit-rate helpers ───────────────────────────────────────────────────────

def hit_rate_color(rate: float) -> str:
    if rate >= 0.70:
        return "green"
    elif rate >= 0.50:
        return "yellow"
    else:
        return "red"


def hit_rate_emoji(rate: float) -> str:
    if rate >= 0.70:
        return "✅"
    elif rate >= 0.50:
        return "⚠️"
    else:
        return "❌"


# ── Formatting helpers ─────────────────────────────────────────────────────

def fmt_american(odds: float) -> str:
    return f"+{int(odds)}" if odds > 0 else str(int(odds))


def fmt_pct(p: float) -> str:
    return f"{p:.1f}%"


def fmt_dollar(v: float) -> str:
    sign = "+" if v >= 0 else ""
    return f"{sign}${v:,.2f}"
