"""
Parlay of the Day (12-27) — Izzy's style of ticket (heavy legs, -500 or
shorter), picked by what the record says costs LEAST, logged before the
first game and graded the next night (parlay_day_log.py).

Izzy's rules: 14 legs, every leg -500 or shorter; NBA his combos
(P+R+A, R+A, P+R), NHL shots and points. Built in two sizes from the same
ranking — the 14-leg ticket he asked for and a 5-leg one — so the record
shows which does better.

MEASURED before setting anything (DraftKings' own saved ladders,
data/props/<league>/, 12-13..12-26, every over priced -450 to -800, one
per player-game-stat-line, against the box score):
  - every leg loses at DK's price: NBA 3,149 legs hit 81.3% where the
    price says 85.4% (-4.8% a leg); NHL shots 537, 83.1% vs 85.5% (-2.9%).
  - OUR PROJECTION DOES NOT SORT THEM. Quartiles of (projection - line):
    NBA hit 80.5 / 81.9 / 81.8 / 81.1%, every quartile -4% to -6%. So the
    projection gets NO say here — the picker ranks by stat cost only.
  - the stat does, both halves of the month (early | late): R+A -1.9 |
    +0.1%, assists -3.1 | +1.8%, rebounds -2.6 | -3.6%; anything with
    points in it -3 to -9% (PRA -6.2 | -9.2%, P+R -3.1 | -8.7%).
  - heavier is cheaper: -450..-550 -5.7%, -551..-650 -4.7%, -651..-800
    -3.6% a leg (and pays less).
At ~-4% a leg a 14-leg ticket returns about 0.96^14 = 56c on the dollar
over time; the picker can only make that less bad. The record decides.

12-28 (Izzy: "at least +2000, 16 legs max", and NFL in it):
  - no leg heavier than -500 (Izzy: "the worst odds on the parlay should
    be -500"), lighter down to -200 (beyond that is unmeasured). The
    12-27 tickets ran -630..-800 — the first version misread that rule.
    Light DK legs (-200..-449,
    measured the same way) cost about the same: NBA -5.2% overall,
    threes +0.6% (kept at 0), P+A -1.7%, assists -2.4%; NHL shots -1.3%.
  - pick_target adds legs by price bought per unit of cost until +2000,
    never past 16. On DK's boards that comes out at ~8 legs near -200
    (2+ threes / 1+ shots). Replayed 12-15..12-27 (in-sample costs): NBA
    0-12, legs 68/99; NHL 0-10, legs 53/81 — a +2000 ticket wins ~1 in
    25, so that says little; the build only sets the long-run cost
    (~8% for that ticket vs ~45% for 16 legs at -700).
  - the 5-leg comparison: the 5 cheapest legs at the heaviest allowed
    rung; the 12-27 "14" ticket stays in the log and the record as it was.
  - NFL: Izzy's markets at the 80% safe line (engines/nfl_grade), one leg
    per team. DK's saved NFL ladders carry NO prices in this feed, so a
    leg without a DK rung is the safe line at -400, priced=False ("check
    FanDuel"). Not ranked by an edge: starters first, markets in turn.

Not here yet, said on the page: alt spreads and the NHL +2.5 puck line
(no saved prices), FanDuel prices (fd_probe), NHL saves (62 legs).
"""
import math

from engines import book_props as bp
from engines import fd_props as fdp

# Measured cost per leg (ROI at DK's price, -450..-800, 12-13..12-26).
# A stat not listed is never picked: unmeasured is not cheap.
LEG_COST = {          # DK overs priced -450..-800 ("heavy")
    "nba": {"ast": -0.004, "ra": -0.008, "reb": -0.031, "pts": -0.053,
            "pr": -0.061, "pa": -0.062, "tpm": -0.063, "pra": -0.078},
    "nhl": {"sog": -0.029},
}
# 12-28: DK overs priced -200..-449 ("light"), same snapshots, one per
# player-game-stat-line: NBA 5,754 legs hit 70.5% vs 74.4% (-5.2%); NHL
# 799, 71.3% vs 73.2% (-2.6%). Threes measured +0.6% — kept at 0, never
# an edge (no false STRONG). NHL saves (62 legs) too few: left out.
# 01-01 RE-MEASURED on every saved night 12-18..12-31 (-200..-449, one per
# player-game-stat-line): NBA ast -0.3% (512 legs), tpm -0.8% (595), pa
# -3.4%, pts -5.3%, pr -5.8%, ra -6.1%, pra -7.2%, reb -8.4%. The 12-28
# table had assists at -2.4%, so threes (0.0) took EVERY NBA leg on the
# 12-29..12-31 tickets; assists and threes now tie at the -1% floor and
# the tickets mix them. The ranking of the rest held. NHL points NOT
# changed: -3.3% on the nights to 12-27, +8.4% after — not steady.
LIGHT_COST = {
    "nba": {"ast": -0.003, "tpm": -0.008, "pa": -0.034, "pts": -0.053, "pr": -0.058,
            "ra": -0.061, "pra": -0.072, "reb": -0.084},
    "nhl": {"sog": -0.013, "pts": -0.078},
}
STAT_LABEL = {"ast": "Assists", "ra": "Reb + Ast", "reb": "Rebounds", "pts": "Points",
              "pr": "Pts + Reb", "pa": "Pts + Ast", "tpm": "3-Pointers",
              "pra": "Pts + Reb + Ast", "sog": "Shots on goal",
              "pass_yds": "Passing yards", "rush_yds": "Rushing yards", "rec": "Receptions",
              "rec_yds": "Receiving yards", "scrim_yds": "Rush + rec yards"}
# 12-28, Izzy: "at least +2000, 16 legs max" and "-500 was the lowest —
# the worst odds on the parlay should be -500": no leg heavier than -500.
# Lighter than -200 is unmeasured, so the window is -500..-200.
PRICE_SHORT, PRICE_LONG = -500, -200
HEAVY_FROM = -450
TARGET_AMERICAN = 2000
MAX_LEGS = 16
SIZES = ("2000", "5")
MAX_PER_GAME = 3                          # legs from one game move together
# 01-01: no more than 4 legs of one stat a ticket. Not a measured edge:
# legs in different games are independent whatever the stat. It limits
# how much of a ticket rides on ONE stat's cost estimate — threes measured
# -0.8% over 12-18..12-31 but -2.9% on the newest nights alone; 8 of 9
# legs on that one number (the 12-29..12-31 tickets) is a bet on it.
MAX_PER_STAT = 4
MIN_COST = 0.01                           # a leg is never treated as cheaper than -1%
_OK_STATUS = {"", "active", "probable"}
# 12-30 (Izzy: "check if anything else works aside from just aiming for the
# price"). MEASURED on 7,402 graded DK overs priced -200..-500 (12-13..12-26
# snapshots x box scores), each split checked in both halves of the month.
# NOTHING picked winners against the price (biggest projection cushion
# -7.8%, smallest -5.8%; his full research check -6.9%) — the book prices
# what we see. Three things picked LOSERS, steady in both halves, so they
# are skipped:
#   NBA matchup grade D: 1,204 legs, 66.6% vs 75.4%, -11.5% (-5.3 | -16.3)
#       (A -2.0, B -6.0, C -2.0, F -5.4)
#   NBA 0-4 of his last 10 at that line: 471 legs, -8.4% (-3.4 | -12.1)
#   NHL our projection at or under the book's own line: 443 legs, -5.0%
#       (-0.7 | -8.5), against -1.6% (-1.4 | -1.8) above it
SKIP_GRADES = {"nba": ("D",)}
COLD_SHARE, COLD_MIN_GAMES = 0.5, 5        # under 5 of 10 at the line = cold


def _cold(p, st, line):
    """True when he cleared this line in under half of his last 10 games
    this season (5+ games needed; fewer is no evidence, not a skip)."""
    vals = [t.get(st) for t in (p.get("trend") or []) if t.get("tag") != "LAST"]
    vals = [v for v in vals if v is not None][-10:]
    return len(vals) >= COLD_MIN_GAMES and sum(v > line for v in vals) / len(vals) < COLD_SHARE
# NFL (12-28): Izzy's markets; the line must sit at or under the 80% safe
# line (engines/nfl_grade). DK's NFL ladders only started being saved the
# week of 12-28, so an NFL leg's cost is OUR graded record's chance at that
# line against DK's price — not yet measured against outcomes at DK.
NFL_STATS = {"pass_yds": "Passing yards", "rush_yds": "Rushing yards", "rec": "Receptions",
             "rec_yds": "Receiving yards", "scrim_yds": "Rush + rec yards"}
NFL_SAFE = 0.80
NFL_PER_TEAM = 1                          # "one leg per passing game"


def _dec(a):
    return 1 + (a / 100 if a > 0 else 100 / abs(a))


def _american(dec):
    if dec is None or dec <= 1:
        return None
    return round((dec - 1) * 100) if dec >= 2 else round(-100 / (dec - 1))


def leg_cost(league, stat, price):
    """Measured cost of a DK over at this price, or None (unmeasured)."""
    band = LEG_COST if price <= HEAVY_FROM else LIGHT_COST
    return (band.get(league) or {}).get(stat)


def _rungs(bk):
    rungs = dict(bk.get("ladder") or {})
    if bk.get("line") is not None and bk.get("over") is not None:
        rungs[float(bk["line"])] = bk["over"]
    return [(float(ln), int(pr)) for ln, pr in rungs.items()
            if pr is not None and PRICE_SHORT <= pr <= PRICE_LONG]


def candidates(league, games, bd, fd_bd=None):
    """Every leg the tickets may use (NBA / NHL): a player on tonight's
    slate, not hurt, with our projection for the stat (so the leg is
    graded), and EVERY DK over rung priced PRICE_SHORT..PRICE_LONG whose
    stat x price band has a measured cost. Started or finished games are
    skipped."""
    stats = set(LEG_COST.get(league) or {}) | set(LIGHT_COST.get(league) or {})
    out = []
    for g in games or []:
        if (g.get("status") or "").lower() in ("in progress", "final"):
            continue
        eid = str(g.get("event_id") or "")
        game = f'{g.get("away_abbr") or ""} @ {g.get("home_abbr") or ""}'
        for side in ("away", "home"):
            for p in g.get(f"{side}_props") or []:
                if str(p.get("status") or "").strip().lower() not in _OK_STATUS:
                    continue
                pid, mu = str(p.get("pid") or ""), p.get("mu") or {}
                for st in stats:
                    if mu.get(st) is None:
                        continue
                    # 12-29: FanDuel's ladder when it has this player-stat
                    # (Izzy bets FanDuel), else DraftKings'. The costs were
                    # measured on DK's prices and are applied to both.
                    fbk = fdp.lookup(fd_bd, p.get("name"), st) if fd_bd else None
                    book, bk = ("FD", fbk) if fbk else ("DK", bp.lookup(bd, league, pid, st))
                    if not bk:
                        continue
                    grade = str((p.get("grade") or {}).get(st) or "")[:1]
                    if grade and grade in SKIP_GRADES.get(league, ()):
                        continue
                    if league == "nhl" and bk.get("line") is not None \
                            and float(mu[st]) <= float(bk["line"]):
                        continue
                    for ln, pr in _rungs(bk):
                        cost = leg_cost(league, st, pr)
                        if cost is None:
                            continue
                        if league == "nba" and _cold(p, st, ln):
                            continue
                        out.append({"league": league, "eid": eid, "game": game,
                                    "start": g.get("start_et") or "",
                                    "pid": pid, "name": p.get("name") or pid,
                                    "team": p.get("abbr") or g.get(f"{side}_abbr") or "",
                                    "stat": st, "line": ln, "price": pr, "cost": cost,
                                    "book": book})
    return out


def nfl_candidates(games, league, bd, graded_rows, cushions=None, fd_bd=None):
    """NFL legs: each player's DK over rungs (-200..-800) at or under his
    80% safe line. Cost = our graded record's chance at that line x DK's
    price - 1, never above 0. One entry per rung."""
    from engines import nfl_grade as ng
    from engines.nfl_projection import projection_rows
    pid_of, eid_of, game_of, week_of = {}, {}, {}, {}
    for g in games or []:
        if (g.get("status") or "").lower() in ("in progress", "final"):
            continue
        eid = str(g.get("event_id") or "")
        for side in ("away", "home"):
            ab = g.get(f"{side}_abbr") or ""
            eid_of[ab] = eid
            game_of[ab] = f'{g.get("away_abbr") or ""} @ {g.get("home_abbr") or ""}'
            week_of[ab] = g.get("week") or (league or {}).get("_week")
            for p in g.get(f"{side}_players") or []:
                pid_of[(p.get("name"), ab)] = str(p.get("pid") or "")
    spread = {}
    for r in graded_rows or []:
        spread.setdefault(r[0], []).append(r[4] - r[5])
    for v in spread.values():
        v.sort()
    out = []
    for st, mk in NFL_STATS.items():
        d = spread.get(mk) or []
        cush = ng.need(cushions or {}, mk, NFL_SAFE)[0]
        if len(d) < ng.MIN_N or cush is None:
            continue
        for r in projection_rows(games, league, mk):
            if r.get("_final") or r.get("Proj") is None:
                continue
            if str(r.get("Status") or "").strip().lower() not in _OK_STATUS:
                continue
            team, proj = r.get("Team"), float(r["Proj"])
            pid = pid_of.get((r.get("Player"), team))
            safe = ng.safe_line(cushions or {}, mk, NFL_SAFE, proj)[0]
            # 12-31: under 3 earlier games the safe line cleared 55-68%
            if r.get("GP") is not None and float(r.get("GP") or 0) < ng.MIN_GAMES:
                continue
            if not pid or team not in eid_of or safe is None:
                continue
            base = {"league": "nfl", "eid": eid_of[team], "game": game_of[team], "start": "",
                    "pid": pid, "name": r.get("Player") or pid, "team": team,
                    "week": week_of.get(team), "stat": st, "proj": round(proj, 1)}
            fbk = fdp.lookup(fd_bd, r.get("Player"), st) if fd_bd else None
            book, bk = ("FD", fbk) if fbk else ("DK", bp.lookup(bd, "nfl", pid, st))
            rungs = [(ln, pr) for ln, pr in (_rungs(bk) if bk else []) if ln <= safe]
            # 01-01: FanDuel prices this player-stat but no rung at or under
            # the safe line is -500 or shorter (12-31: Burrow's went on the
            # ticket "unpriced at -400" while FanDuel priced it heavier).
            # The book's own price breaks Izzy's -500 rule: no leg.
            if fbk and not rungs:
                continue
            for ln, pr in rungs:
                gap = proj - ln
                p_hit = sum(1 for x in d if x < gap) / len(d)
                out.append(dict(base, line=ln, price=pr, p=round(p_hit, 3), priced=True,
                                book=book, cost=round(min(0.0, p_hit * _dec(pr) - 1), 4)))
            if not rungs:
                # 12-28: DK lists its NFL ladders with NO prices in this feed —
                # the leg is the 80% safe line at what it's worth (-400),
                # marked unpriced: Izzy checks FanDuel's price.
                out.append(dict(base, line=safe, price=fair_80(), p=NFL_SAFE, priced=False,
                                book=None, cost=-MIN_COST))
    # Not ranked by an edge (none is measured for NFL): starters first —
    # the biggest projection in each market, the markets taken in turn.
    for st in NFL_STATS:
        mine = sorted((c for c in out if c["stat"] == st), key=lambda c: -c["proj"])
        for i, c in enumerate(mine):
            c["order"] = i * len(NFL_STATS) + list(NFL_STATS).index(st)
    return out


def fair_80():
    from engines import nfl_grade as ng
    return ng.fair_american(NFL_SAFE)


def _caps_ok(c, players, per_game, per_team):
    if c["pid"] in players or per_game.get(c["eid"], 0) >= MAX_PER_GAME:
        return False
    if per_team.get(("stat", c["stat"]), 0) >= MAX_PER_STAT:
        return False
    return not (c["league"] == "nfl" and per_team.get(c["team"], 0) >= NFL_PER_TEAM)


def _take(c, out, players, per_game, per_team):
    out.append(c)
    players.add(c["pid"])
    per_game[c["eid"]] = per_game.get(c["eid"], 0) + 1
    per_team[c["team"]] = per_team.get(c["team"], 0) + 1
    per_team[("stat", c["stat"])] = per_team.get(("stat", c["stat"]), 0) + 1


def pick(cands, n):
    """The n cheapest legs (the 5-leg comparison): one rung per player-stat
    — the heaviest allowed (nearest -500, the cheapest a leg, measured) —
    by measured cost, then the heavier price; one leg per player,
    MAX_PER_GAME a game."""
    best = {}
    for c in cands:
        k = (c["pid"], c["stat"])
        if k not in best or c["price"] < best[k]["price"]:
            best[k] = c
    out, players, per_game, per_team = [], set(), {}, {}
    for c in sorted(best.values(), key=lambda c: (-c["cost"], c["price"], c["name"], c["stat"])):
        if len(out) >= n:
            break
        if _caps_ok(c, players, per_game, per_team):
            _take(c, out, players, per_game, per_team)
    return out


def pick_target(cands, target=TARGET_AMERICAN, max_legs=MAX_LEGS):
    """The cheapest ticket that pays at least +target in max_legs or fewer.
    Each leg is ranked by payout per unit of measured cost
    (log price / -log(1 + cost), cost floored at MIN_COST), so it adds the
    legs that buy the most price for the least long-run loss, until the
    ticket reaches +target. If 16 legs can't get there, it returns what it
    has and ticket() shows the price — never a 17th leg."""
    goal = math.log(1 + target / 100)
    def ratio(c):
        return math.log(_dec(c["price"])) / -math.log(1 + min(c["cost"], -MIN_COST))
    out, players, per_game, per_team, got = [], set(), {}, {}, 0.0
    for c in sorted(cands, key=lambda c: (-ratio(c), c.get("order", 0), c["name"], c["stat"],
                                          c["line"])):
        if got >= goal - 1e-9 or len(out) >= max_legs:
            break
        if _caps_ok(c, players, per_game, per_team):
            _take(c, out, players, per_game, per_team)
            got += math.log(_dec(c["price"]))
    return out


def ticket(legs):
    """Price and honest chance of the whole ticket. "dk" is the chance the
    price implies; "est" corrects each leg by its measured cost
    (hit = (1 + cost) x implied), so est < dk by design."""
    if not legs:
        return {"n": 0, "dec": None, "american": None, "dk": None, "est": None, "ret": None}
    dec, dk, est = 1.0, 1.0, 1.0
    for x in legs:
        imp = bp.implied(x["price"])
        dec *= _dec(x["price"])
        dk *= imp
        # the same floor the picker ranks with: no leg counts as cheaper
        # than -1% (threes measured +0.6% on one month — not an edge)
        est *= min(1.0, (1 + min(x["cost"], -MIN_COST)) * imp)
    return {"n": len(legs), "dec": round(dec, 3), "american": _american(dec),
            "dk": round(dk, 4), "est": round(est, 4), "ret": round(est * dec, 3)}


def build(league, games, bd, nfl=None, fd_bd=None):
    """{"2000": the +2000 ticket, "5": the 5-leg comparison}. For NFL pass
    nfl={"league": payload league, "graded": rows, "cushions": table}."""
    if league == "nfl":
        n = nfl or {}
        c = nfl_candidates(games, n.get("league"), bd, n.get("graded"), n.get("cushions"), fd_bd)
        five, players, per_game, per_team = [], set(), {}, {}
        for x in sorted(c, key=lambda c: (c.get("order", 0), c["name"])):
            if len(five) < 5 and _caps_ok(x, players, per_game, per_team):
                _take(x, five, players, per_game, per_team)
        return {"2000": pick_target(c), "5": five}
    else:
        c = candidates(league, games, bd, fd_bd)
    return {"2000": pick_target(c), "5": pick(c, 5)}


def grade(legs, actual):
    """("won" | "lost" | "void" | "open", units at 1u, legs graded).
    actual(eid, pid, stat) -> the box-score number, or None. A leg with no
    number after its game is final is void (DK voids a DNP leg) — the
    caller only grades days whose games are done. Lost the moment any leg
    loses; won when every non-void leg cleared."""
    dec, live, lost = 1.0, 0, False
    out = []
    for x in legs or []:
        a = actual(x["eid"], x["pid"], x["stat"])
        if a is None:
            out.append(dict(x, result="void"))
            continue
        hit = float(a) > float(x["line"])
        out.append(dict(x, result="hit" if hit else "miss", actual=a))
        live += 1
        if hit:
            dec *= _dec(x["price"])
        else:
            lost = True
    if lost:
        return "lost", -1.0, out
    if live == 0:
        return "void", 0.0, out
    return "won", round(dec - 1, 3), out


def record(log, size):
    """{"n", "won", "lost", "units", "legs", "leg_hits"} over graded days."""
    r = {"n": 0, "won": 0, "lost": 0, "units": 0.0, "legs": 0, "leg_hits": 0}
    for _day, by_lg in sorted((log or {}).items()):
        for _lg, e in (by_lg or {}).items():
            g = (e.get("graded") or {}).get(size)
            if not g or g.get("result") not in ("won", "lost"):
                continue
            r["n"] += 1
            r[g["result"]] += 1
            r["units"] = round(r["units"] + g["units"], 3)
            for x in g.get("legs") or []:
                if x.get("result") in ("hit", "miss"):
                    r["legs"] += 1
                    r["leg_hits"] += x["result"] == "hit"
    return r
