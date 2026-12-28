"""
Parlay of the Day (12-27) — engines/parlay_day + parlay_day_log.py.

Izzy: "14 legs with a low of -500 for a prop". Measured first (the
engine's docstring): every heavy DK leg loses a little, the stat decides
how much, our projection doesn't sort them — so legs are picked by stat
cost, one per player, 3 per game, -500..-800, logged before the first
game and graded off the box score.

Plain script — exits non-zero on failure. No network.

Negative controls, confirmed red by exit code when written (rule 4):
  - one-per-player check removed -> "one leg per player, the cheapest
    stat of his" fails
  - (12-28) the window opened past -500 -> "every rung -200 to -500 is a
    candidate; nothing heavier than -500" fails
  - the freeze removed -> "frozen once the first game starts" fails
  - grading without waiting for the games to be graded -> "a day waits
    for its games to be graded" fails
  - (12-28) no 16-leg cap -> "never more than 16 legs ..." fails
  - (12-28) cost left out of the ranking -> "the cheaper stat goes first
    at the same price" fails
  - (12-28) no per-team cap in NFL -> "NFL: one leg per team ..." fails
  - (12-28) unpriced NFL legs marked priced -> "NFL: no DK price -> ..."
    fails
"""
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
sys.path.insert(0, str(ROOT))
from engines import parlay_day as pdy  # noqa: E402
import parlay_day_log as pl  # noqa: E402

fails = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


def lad(name, rungs, total=None):
    t = {"lines": {float(k): {"over": v} for k, v in rungs.items()}}
    if total:
        t["lines"][float(total[0])] = {"over": total[1], "under": -total[1]}
    return {name: t}


bd = {
    # p1: assists ladder 2.5 at -480 (too light), 1.5 at -560, 0.5 at -900 (too heavy)
    # p1: assists 3.5 at -300 (light), 2.5 at -480 (heavy), 1.5 at -560 and
    # 0.5 at -900 (heavier than Izzy's -500: out)
    "p1": dict(**lad("assists milestones", {3.5: -300, 2.5: -480, 1.5: -560, 0.5: -900}),
               **lad("rebounds + assists milestones", {4.5: -470})),
    "p2": lad("rebounds milestones", {3.5: -450, 2.5: -520}),
    "p3": lad("points milestones", {9.5: -400}),
    "p4": lad("assists milestones", {1.5: -420}),        # hurt
    "p5": lad("assists milestones", {1.5: -410}),        # no projection for ast
    "p6": lad("steals milestones", {0.5: -400}),        # unmeasured stat
    "p7": lad("assists milestones", {1.5: -490}),        # other game
    "p8": lad("assists milestones", {1.5: -470}),        # started game
}
mu = {"ast": 4.0, "ra": 9.0, "reb": 6.0, "pts": 14.0, "stl": 1.2}
games = [
    {"event_id": "e1", "away_abbr": "POR", "home_abbr": "WAS", "start_et": "2026-12-27T19:00:00-05:00",
     "away_props": [{"pid": "p1", "name": "One", "mu": mu}, {"pid": "p2", "name": "Two", "mu": mu},
                    {"pid": "p3", "name": "Three", "mu": mu},
                    {"pid": "p4", "name": "Four", "mu": mu, "status": "Day-To-Day"},
                    {"pid": "p5", "name": "Five", "mu": {"reb": 3.0}},
                    {"pid": "p6", "name": "Six", "mu": mu}]},
    {"event_id": "e2", "away_abbr": "LAL", "home_abbr": "BOS", "start_et": "2026-12-27T20:00:00-05:00",
     "away_props": [{"pid": "p7", "name": "Seven", "mu": mu}]},
    {"event_id": "e3", "status": "in progress", "away_abbr": "A", "home_abbr": "B",
     "start_et": "2026-12-27T13:00:00-05:00",
     "away_props": [{"pid": "p8", "name": "Eight", "mu": mu}]},
]

c = pdy.candidates("nba", games, bd)
by = {(x["pid"], x["stat"]): x for x in c}
check("every rung -200 to -500 is a candidate; nothing heavier than -500",
      sorted(x["line"] for x in c if (x["pid"], x["stat"]) == ("p1", "ast")) == [2.5, 3.5]
      and min(x["price"] for x in c) >= -500
      and all(pdy.PRICE_SHORT <= x["price"] <= pdy.PRICE_LONG for x in c))
check("light legs carry the light cost, heavy legs the heavy one",
      next(x for x in c if x["pid"] == "p1" and x["line"] == 3.5)["cost"] == pdy.LIGHT_COST["nba"]["ast"]
      and next(x for x in c if x["pid"] == "p1" and x["line"] == 2.5)["cost"] == pdy.LEG_COST["nba"]["ast"])
check("hurt players, no projection, unmeasured stats and started games are left out",
      not any(x["pid"] in ("p4", "p5", "p6", "p8") for x in c))
legs = pdy.pick(c, 14)
check("the 5-leg comparison takes the heaviest allowed rung (nearest -500)",
      [(x["pid"], x["line"], x["price"]) for x in legs if x["pid"] in ("p1", "p2")]
      == [("p1", 2.5, -480), ("p2", 3.5, -450)])
check("one leg per player, the cheapest stat of his",
      len({x["pid"] for x in legs}) == len(legs) and
      [(x["pid"], x["stat"]) for x in legs if x["pid"] == "p1"] == [("p1", "ast")])
check("cheapest stat first (assists before rebounds before points)",
      [x["stat"] for x in legs][:2] == ["ast", "ast"] and legs[-1]["stat"] == "pts")
check("at most 3 legs from one game; a short slate gives a short ticket",
      sum(x["eid"] == "e1" for x in legs) == 3 and len(legs) == 4
      and len(pdy.pick(c, 2)) == 2)
t = pdy.ticket(legs)
check("the honest chance sits under DK's, and the price is the legs multiplied",
      t["est"] < t["dk"] and t["ret"] < 1 and (t["american"] < 0) == (t["dec"] < 2)
      and abs(t["dec"] - __import__("math").prod(pdy._dec(x["price"]) for x in legs)) < 0.01)


# ---- the +2000 ticket ----
def cand(i, stat, price, cost, league="nba", game=None, team=None):
    return {"league": league, "eid": game or f"g{i}", "game": "", "start": "", "pid": f"x{i}",
            "name": f"N{i:02d}", "team": team or f"T{i}", "stat": stat, "line": 1.5,
            "price": price, "cost": cost}


light = [cand(i, "tpm", -200, 0.0) for i in range(20)]
t20 = pdy.pick_target(light)
check("+2000: legs are added only until the ticket pays +2000",
      len(t20) == 8 and pdy.ticket(t20)["american"] >= 2000
      and pdy.ticket(t20[:7])["american"] < 2000)
heavy = [cand(i, "ast", -500, -0.004) for i in range(30)]     # 16 at -500 = +1749
t16 = pdy.pick_target(heavy)
check("never more than 16 legs, even when 16 can't reach +2000",
      len(t16) == 16 and pdy.ticket(t16)["american"] < 2000)
mixed = [cand(i, "reb", -200, -0.096) for i in range(10)] + \
        [cand(i + 10, "tpm", -200, 0.0) for i in range(10)]
check("the cheaper stat goes first at the same price",
      [x["stat"] for x in pdy.pick_target(mixed)][:8] == ["tpm"] * 8)

# ---- NFL: the 80% safe line, one leg per team, unpriced until FanDuel ----
import engines.nfl_projection as _np  # noqa: E402
nfl_games = [{"event_id": "n1", "away_abbr": "DAL", "home_abbr": "JAX", "kickoff_et":
              "2026-12-27T20:20:00-05:00",
              "away_players": [{"pid": "q1", "name": "QB A"}, {"pid": "w1", "name": "WR A"}],
              "home_players": [{"pid": "r1", "name": "RB B"}]}]
_rows = {"Passing yards": [{"Player": "QB A", "Team": "DAL", "Proj": 257.2, "Status": "Active"}],
         "Receiving yards": [{"Player": "WR A", "Team": "DAL", "Proj": 87.0, "Status": "Active"}],
         "Rushing yards": [{"Player": "RB B", "Team": "JAX", "Proj": 76.5, "Status": ""}]}
_np.projection_rows = lambda games, league, mk: _rows.get(mk, [])
graded = [[m, 5, f"p{i}", "X", 100.0, 100.0 - d, None]
          for m in ("Passing yards", "Rushing yards", "Receiving yards", "Receptions",
                    "Rush + rec yards") for i, d in enumerate(range(-100, 100))]
nbd = {"r1": lad("rushing yards milestones", {39.5: -450, 44.5: -380, 59.5: -250})}
nc = pdy.nfl_candidates(nfl_games, {"_week": 16}, nbd, graded, {})
byn = {(x["pid"], x["line"]): x for x in nc}
check("NFL: a priced DK rung at or under the 80% safe line counts; above it doesn't",
      ("r1", 39.5) in byn and ("r1", 44.5) in byn and ("r1", 59.5) not in byn
      and byn[("r1", 44.5)]["priced"] and byn[("r1", 44.5)]["cost"] <= 0)
qb = [x for x in nc if x["pid"] == "q1"]
check("NFL: no DK price -> the safe line at -400, marked unpriced (check FanDuel)",
      len(qb) == 1 and not qb[0]["priced"] and qb[0]["price"] == -400
      and qb[0]["line"] == 188.5 and qb[0]["week"] == 16)
tk = pdy.build("nfl", nfl_games, nbd, {"league": {"_week": 16}, "graded": graded, "cushions": {}})
check("NFL: one leg per team (a QB and his receiver never ride together)",
      sorted(x["team"] for x in tk["2000"]) == ["DAL", "JAX"]
      and sorted(x["team"] for x in tk["5"]) == ["DAL", "JAX"])

act = {("e1", "p1", "ast"): 3, ("e1", "p2", "reb"): 4, ("e1", "p3", "pts"): 9,
       ("e2", "p7", "ast"): 2}
res, units, out = pdy.grade(legs, lambda e, p, s: act.get((e, p, s)))
check("one miss loses the ticket", res == "lost" and units == -1.0
      and [x["result"] for x in out].count("miss") == 1)
act[("e1", "p3", "pts")] = 12
del act[("e2", "p7", "ast")]
res, units, out = pdy.grade(legs, lambda e, p, s: act.get((e, p, s)))
check("a player who didn't play is void; the rest pay",
      res == "won" and [x["result"] for x in out].count("void") == 1
      and abs(units - (pdy._dec(-480) * pdy._dec(-450) * pdy._dec(-400) - 1)) < 0.01)

# ---- the log: frozen at the first game, graded once the games are ----
ET = ZoneInfo("America/New_York")
log = {}
payload = {"games": games[:2]}     # the 1 PM game is left out here
pl.log_today(log, "nba", "2026-12-27", "2026-12-27T10:35-05:00", payload, bd)
first = log["2026-12-27"]["nba"]
bd2 = dict(bd, p2=lad("rebounds milestones", {3.5: -420}))
pl.log_today(log, "nba", "2026-12-27", "2026-12-27T17:05-05:00", payload, bd2)
rebuilt = log["2026-12-27"]["nba"]["at"] == "2026-12-27T17:05-05:00"
msg = pl.log_today(log, "nba", "2026-12-27", "2026-12-27T19:05-05:00", payload, bd)
check("the freeze time is the day's first game",
      first["first_start"] == "2026-12-27T19:00:00-05:00")
check("frozen once the first game starts",
      rebuilt and msg.startswith("frozen") and log["2026-12-27"]["nba"]["at"] == "2026-12-27T17:05-05:00")
check("a ticket is only built from today's games",
      pl.log_today({}, "nba", "2026-12-28", "2026-12-28T10:35-05:00", payload, bd) == "no games today")
n0 = pl.grade_days(log, "nba", "2026-12-28", lambda *a: None, {"e1"})
n1 = pl.grade_days(log, "nba", "2026-12-28", lambda e, p, s: act.get((e, p, s)), {"e1", "e2"})
check("a day waits for its games to be graded",
      n0 == 0 and n1 == 1 and log["2026-12-27"]["nba"]["graded"]["2000"]["result"] in ("won", "lost"))
# NFL: graded off the game logs in tonight's slate, by the ticket's week
npay = {"games": [{"away_players": [{"pid": "q1", "log": [{"week": 16, "pass_yds": 240}]}],
                   "home_players": [{"pid": "r1", "log": [{"week": 15, "rush_yds": 90}]}]}]}
na, nweeks = pl._nfl_graded(npay)
na.weeks = nweeks
nlog = {"2026-12-27": {"nfl": {"tickets": {"2000": [dict(qb[0])]}}},
        "2026-12-26": {"nfl": {"tickets": {"2000": [dict(byn[("r1", 44.5)], eid="n2")]}}}}
pl.grade_days(nlog, "nfl", "2026-12-28", na, None)
check("NFL legs grade off the game log by week; a missing number waits",
      nlog["2026-12-27"]["nfl"]["graded"]["2000"]["result"] == "won"
      and "graded" not in nlog["2026-12-26"]["nfl"])
log2 = {"2026-12-20": {"nba": {"tickets": {"5": legs}}}}
check("after 3 days it grades with what it has (missing = void)",
      pl.grade_days(log2, "nba", "2026-12-23", lambda *a: None, set()) == 1
      and log2["2026-12-20"]["nba"]["graded"]["5"]["result"] == "void")
r = pdy.record(log, "5")
check("the record counts tickets, units and legs", r["n"] == 1 and r["legs"] >= 2)

# ---- wiring ----
app = (ROOT / "app" / "app.py").read_text()
wf = (ROOT / ".github" / "workflows" / "slate-picks.yml").read_text()
page = (ROOT / "app" / "views" / "Parlay_Of_The_Day.py").read_text()
check("the page is under NBA, NHL and NFL; the pick job runs the log and commits it",
      app.count('("Parlay of the Day", "views/Parlay_Of_The_Day.py")') == 3
      and "python parlay_day_log.py" in wf and 'PATHS="$PATHS data/parlay"' in wf
      and wf.index("python parlay_day_log.py") < wf.index("git add $PATHS"))
check("the page reads the log and fetches nothing",
      '"parlay" / "log.json"' in page and "requests" not in page and "urllib" not in page)

print(f"\n{len(fails)} failed" if fails else "\nall passed")
sys.exit(1 if fails else 0)
