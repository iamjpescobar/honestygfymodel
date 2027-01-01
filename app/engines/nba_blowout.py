"""
Blowout risk on NBA alt lines (01-01).

Izzy (01-01): "blowouts was the main reason why i lost today". The model
leaves the spread out of a projection. MEASURED on 2025-26
(blowout_probe.py: ESPN's pre-game spread for 979 of 1,235 games x every
player-game with 10+ earlier games; the alt line = his average so far
minus 3.5 for P+R / PRA), STARTERS (28+ minutes), against close games:

  12+ point UNDERDOG   P+R  -8 (first half, Oct-Jan, 127 games) / -10 (second half)
                       PRA  -4 / -10
  9-11.5 underdog      about 0 in the first half, -8 / -9 in the second
  12+ point favorite   minutes -2.6, alt lines -1 to -3, not steady

So this time of the season ONE warning has held in both halves: a starter
whose team is a 12+ point underdog, on P+R and PRA overs. The late-season
effects (bigger, and bench players GAINING +7 to +14) come from tanking
teams resting starters — the first half shows none of the bench gain, so
it is not used.

A label only (no false STRONG): the numbers, chances and prices do not
change. It is compared with his own average, not yet with the book's
price — this season's spreads are needed for that.
"""
WARN_SPREAD = 12.0      # his team is an underdog by this much or more
STARTER_MIN = 28.0      # projected minutes
STATS = ("pr", "pra")   # the two that held in both halves
LABEL = "BLOWOUT RISK"


def team_spreads(games):
    """{team abbr: its pre-game spread} — ESPN's spread is the home team's;
    the away team's is the same number flipped. Missing odds: no entry."""
    out = {}
    for g in games or []:
        sp = ((g.get("odds") or {}).get("spread"))
        if sp is None:
            continue
        try:
            sp = float(sp)
        except (TypeError, ValueError):
            continue
        if g.get("home_abbr"):
            out[g["home_abbr"]] = sp
        if g.get("away_abbr"):
            out[g["away_abbr"]] = -sp
    return out


def at_risk(row, stat, side, spreads, team=None):
    """True for an OVER on P+R / PRA by a starter (28+ projected minutes)
    whose team is a 12+ point underdog tonight."""
    if side != "Over" or stat not in STATS:
        return False
    sp = (spreads or {}).get(team or row.get("team"))
    try:
        mins = float(row.get("min") or 0)
    except (TypeError, ValueError):
        mins = 0.0
    return sp is not None and sp >= WARN_SPREAD and mins >= STARTER_MIN


def tag(row, stat, side, spreads, team=None):
    """' · BLOWOUT RISK' for a card's flags, or ''."""
    return f" · {LABEL}" if at_risk(row, stat, side, spreads, team) else ""


NOTE = ("BLOWOUT RISK = a starter whose team is a 12+ point underdog tonight, on a P+R or PRA "
        "over. Last season such starters cleared alt lines (his average minus 3.5) 8 points less "
        "often on P+R and 4 less on PRA than in close games, October to January, and about 10 "
        "less after. His projection doesn't include the spread, so take a deeper line or skip.")
