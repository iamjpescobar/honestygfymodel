"""
NBA alt-line helper (12-11; engines/alt_lines is the game-line module) —
the "go 3-4 under the projection" way Izzy researches, priced: for each player, the alternate line that far under his
projection, how often such lines have cleared, and what your book's price
says (12-26: a cheaper-than-usual price is a warning — see read()). Shown
on NBA Props.

Measured 12-11 on the graded record (DraftKings main lines from 10-27, our
UNPULLED projection, once per player-game): a line 3.5 under our projection
cleared 70.9% for points (fair -244), 70.1% points+assists (-235), 68.0%
PRA (-212), 67.8% points+rebounds (-210) — but 91.2% rebounds (-1,033) and
94.1% assists (-1,609): 3-4 under is too far for the small stats, which is
why the defaults below go 1.5 under for them.

The chance on each row is the model's own (nba_view.chance on the pulled
projection), not the record's average; the record line is context for how
such lines have gone. A price is only worth taking when it beats the
chance's fair price — a 71% leg at -300 loses money.

Pure — no streamlit.
"""
import math

DEFAULT_UNDER = {"pts": 3.5, "pra": 3.5, "pr": 3.5, "pa": 3.5,
                 "reb": 1.5, "ast": 1.5, "ra": 1.5, "tpm": 1.0}


def alt_line(mu, under):
    """The half-point line `under` below the projection (0.5 at least)."""
    if mu is None:
        return None
    return max(0.5, math.floor(mu - under) + 0.5)


def implied(price):
    if price is None:
        return None
    p = float(price)
    if -100 < p < 100:
        return None
    return 100.0 / (p + 100.0) if p > 0 else -p / (-p + 100.0)


def verdict(chance, price):
    """("Worth it" | "Too expensive" | None, edge in points)."""
    be = implied(price)
    if chance is None or be is None:
        return None, None
    edge = chance - be
    return ("Worth it" if edge > 0 else "Too expensive"), round(100 * edge, 1)


# 12-26: what a typed price SAYS — never "worth it". Measured on
# DraftKings' saved alt ladders (data/props/nba, 12-13..12-25, one price
# per player-game-stat at the default cushion and one rung further, 6,769
# legs): at DK's own price every stat lost (threes -1.0%, assists -2.0%,
# points -4.7%, R+A -4.4%, P+A -9.2%, rebounds 1.5 under -11.1%; PRA
# +1.3% on 194). And taking only the prices that BEAT the record's fair
# price, walk-forward (the record from earlier nights only): 2,102 legs
# hit 63.7% against 75.0% expected, -5.2%; at 6+ points cheaper, 1,004
# hit 55.8%, -7.4%. A cheap alt price is the book pricing news the
# projection hasn't seen (minutes, a rest night, an injury), not a gift.
CHEAP_BY = 0.02      # this much under the record's hit rate = "cheaper than usual"


def read(record_hit, price):
    """("cheap" | "usual" | None, points the price sits under the record's
    hit rate). "cheap" is a WARNING (check the news), "usual" is DK's
    normal price with its cut in it — there is no "worth it"."""
    be = implied(price)
    if record_hit is None or be is None:
        return None, None
    gap = round(100 * (record_hit - be), 1)
    return ("cheap" if record_hit - be > CHEAP_BY else "usual"), gap


def record(graded, stat, under, since="2026-10-27"):
    """(hit rate, n) of 'over the line `under` below our projection' on the
    graded record — once per player-game, main lines, unpulled projection."""
    seen, hits, n = set(), 0, 0
    for r in graded or []:
        if len(r) < 13 or r[3] != stat or r[11] is None or r[12] is None:
            continue
        if since and str(r[0]) < since:
            continue
        k = (r[1], r[2])
        if k in seen:
            continue
        seen.add(k)
        ln = alt_line(float(r[11]), under)
        n += 1
        hits += 1 if float(r[12]) > ln else 0
    return (hits / n if n else None), n
