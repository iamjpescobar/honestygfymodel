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

Not here yet, said on the page: alt spreads and the NHL +2.5 puck line
(no saved DK prices), NFL props (DK saved since 12-26, nothing graded).
"""
from engines import book_props as bp

# Measured cost per leg (ROI at DK's price, -450..-800, 12-13..12-26).
# A stat not listed is never picked: unmeasured is not cheap.
LEG_COST = {
    "nba": {"ast": -0.004, "ra": -0.008, "reb": -0.031, "pts": -0.053,
            "pr": -0.061, "pa": -0.062, "tpm": -0.063, "pra": -0.078},
    "nhl": {"sog": -0.029},
}
STAT_LABEL = {"ast": "Assists", "ra": "Reb + Ast", "reb": "Rebounds", "pts": "Points",
              "pr": "Pts + Reb", "pa": "Pts + Ast", "tpm": "3-Pointers",
              "pra": "Pts + Reb + Ast", "sog": "Shots on goal"}
PRICE_SHORT, PRICE_LONG = -800, -500     # Izzy: "a low of -500"
SIZES = (14, 5)
MAX_PER_GAME = 3                          # legs from one game move together
_OK_STATUS = {"", "active", "probable"}


def _dec(a):
    return 1 + (a / 100 if a > 0 else 100 / abs(a))


def _american(dec):
    if dec is None or dec <= 1:
        return None
    return round((dec - 1) * 100) if dec >= 2 else round(-100 / (dec - 1))


def candidates(league, games, bd):
    """Every leg the ticket may use: a player on tonight's slate, not
    hurt, with our projection for the stat (so the leg is graded), and a
    DK over priced PRICE_SHORT..PRICE_LONG. One rung per player-stat:
    the one nearest -500 (Izzy's price), heavier only when that's all
    DK posts. Started or finished games are skipped."""
    costs = LEG_COST.get(league) or {}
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
                for st, cost in costs.items():
                    if mu.get(st) is None:
                        continue
                    bk = bp.lookup(bd, league, pid, st)
                    if not bk:
                        continue
                    rungs = dict(bk.get("ladder") or {})
                    if bk.get("line") is not None and bk.get("over") is not None:
                        rungs[float(bk["line"])] = bk["over"]
                    ok = [(float(ln), pr) for ln, pr in rungs.items()
                          if pr is not None and PRICE_SHORT <= pr <= PRICE_LONG]
                    if not ok:
                        continue
                    ln, pr = max(ok, key=lambda x: x[1])      # nearest -500
                    out.append({"league": league, "eid": eid, "game": game,
                                "start": g.get("start_et") or "",
                                "pid": pid, "name": p.get("name") or pid,
                                "team": p.get("abbr") or g.get(f"{side}_abbr") or "",
                                "stat": st, "line": ln, "price": int(pr), "cost": cost})
    return out


def pick(cands, n, max_per_game=MAX_PER_GAME):
    """The n cheapest legs: by measured stat cost, then the heavier price
    (cheaper a leg, measured), one leg per player, at most max_per_game
    from one game. When the cheap stats run out it goes on to costlier
    MEASURED ones; an unmeasured stat is never used, and the ticket is
    shorter than n when the slate runs out."""
    out, players, per_game = [], set(), {}
    for c in sorted(cands, key=lambda c: (-c["cost"], c["price"], c["name"], c["stat"])):
        if len(out) >= n:
            break
        if c["pid"] in players or per_game.get(c["eid"], 0) >= max_per_game:
            continue
        out.append(c)
        players.add(c["pid"])
        per_game[c["eid"]] = per_game.get(c["eid"], 0) + 1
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
        est *= min(1.0, (1 + x["cost"]) * imp)
    return {"n": len(legs), "dec": round(dec, 3), "american": _american(dec),
            "dk": round(dk, 4), "est": round(est, 4), "ret": round(est * dec, 3)}


def build(league, games, bd):
    """{"14": legs, "5": legs} — the same ranking, two sizes."""
    c = candidates(league, games, bd)
    return {str(n): pick(c, n) for n in SIZES}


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
