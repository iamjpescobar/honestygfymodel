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
  - (12-30) the D skip, the cold skip and the NHL below-the-line skip
    each removed -> its check fails
  - (12-30) the live check skipped -> "a player ruled out since the
    nightly never makes the ticket ..." fails
  - (12-31) the started-games filter removed -> "an early slate: a build
    after the first game uses only the games not started" fails
  - (12-31) a nightly cron back on the hour -> "no nightly cron sits on
    the top of the hour" fails
  - (01-01) the 4-a-stat cap removed -> "no more than 4 legs of one stat
    a ticket" fails
  - (01-01) FanDuel pricing a player heavier than -500 still turned into
    an unpriced -400 leg -> "a player FanDuel prices only heavier than
    -500 is no leg" fails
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
_real_live = pl._live
pl._live = lambda league, games, payload: (games, [])     # no ESPN in tests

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


# ---- 12-30: the skip filters (measured: they pick losers, not winners) ----
tr_cold = [{"date": f"2026-12-{d:02d}", "ast": 1.0} for d in range(1, 11)]       # 0 of 10 over 1.5
tr_hot = [{"date": f"2026-12-{d:02d}", "ast": 4.0} for d in range(1, 11)]
tr_last = [{"date": f"2026-03-{d:02d}", "ast": 1.0, "tag": "LAST"} for d in range(1, 11)]
fg = [{"event_id": "f1", "away_abbr": "A", "home_abbr": "B", "away_props": [
    {"pid": "d1", "name": "Dee", "mu": {"ast": 5.0}, "grade": {"ast": "D+"}, "trend": tr_hot},
    {"pid": "c1", "name": "Cold", "mu": {"ast": 5.0}, "grade": {"ast": "B"}, "trend": tr_cold},
    {"pid": "h1", "name": "Hot", "mu": {"ast": 5.0}, "grade": {"ast": "F"}, "trend": tr_hot},
    {"pid": "n1", "name": "New", "mu": {"ast": 5.0}, "trend": tr_last + tr_cold[:3]}]}]
fbd = {k: lad("assists milestones", {1.5: -300}) for k in ("d1", "c1", "h1", "n1")}
kept = {x["pid"] for x in pdy.candidates("nba", fg, fbd)}
check("NBA: a D matchup is skipped; F, B and no grade are not",
      "d1" not in kept and "h1" in kept and "n1" in kept)
check("NBA: 0-4 of his last 10 at the line is skipped; last season and under 5 games don't count",
      "c1" not in kept and "n1" in kept)
hg = [{"event_id": "h1", "away_abbr": "A", "home_abbr": "B", "away_props": [
    {"pid": "s1", "name": "Above", "mu": {"sog": 3.2}},
    {"pid": "s2", "name": "Below", "mu": {"sog": 2.4}},
    {"pid": "s3", "name": "Same", "mu": {"sog": 2.5}}]}]
def sog(main):
    return {"total shots on goal": {"lines": {main: {"over": -120, "under": -110}}},
            "shots on goal milestones": {"lines": {1.5: {"over": -300}}}}
hbd = {"s1": sog(2.5), "s2": sog(2.5), "s3": sog(2.5)}
hk = {x["pid"] for x in pdy.candidates("nhl", hg, hbd)}
check("NHL: a leg is skipped when our projection is at or under the book's own line",
      hk == {"s1"})

# ---- the +2000 ticket ----
def cand(i, stat, price, cost, league="nba", game=None, team=None):
    return {"league": league, "eid": game or f"g{i}", "game": "", "start": "", "pid": f"x{i}",
            "name": f"N{i:02d}", "team": team or f"T{i}", "stat": stat, "line": 1.5,
            "price": price, "cost": cost}


_ST = ("tpm", "ast", "pa", "pts", "pr")                       # 01-01: 4-a-stat cap
light = [cand(i, _ST[i % 5], -200, 0.0) for i in range(20)]
t20 = pdy.pick_target(light)
check("+2000: legs are added only until the ticket pays +2000",
      len(t20) == 8 and pdy.ticket(t20)["american"] >= 2000
      and pdy.ticket(t20[:7])["american"] < 2000)
heavy = [cand(i, _ST[i % 5], -500, -0.004) for i in range(30)]  # 16 at -500 = +1749
t16 = pdy.pick_target(heavy)
check("never more than 16 legs, even when 16 can't reach +2000",
      len(t16) == 16 and pdy.ticket(t16)["american"] < 2000)
mixed = [cand(i, "reb", -200, -0.096) for i in range(10)] + \
        [cand(i + 10, "tpm", -200, 0.0) for i in range(10)]
_mx = [x["stat"] for x in pdy.pick_target(mixed)]
check("the cheaper stat goes first at the same price",
      _mx[:4] == ["tpm"] * 4 and _mx[4:8] == ["reb"] * 4)
check("no more than 4 legs of one stat a ticket (01-01)",
      max(_mx.count(s_) for s_ in set(_mx)) <= pdy.MAX_PER_STAT == 4
      and max([x["stat"] for x in pdy.pick(mixed, 5)].count(s_) for s_ in ("tpm", "reb")) <= 4)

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

# ---- 12-30: the live injury check runs before any leg is picked ----
from engines import live_injuries as _li  # noqa: E402
_li.feed = lambda league, now=None, _get=None: ({"by_id": {"p7": "Out"}, "by_name": {}}, True, 0)
pl._live = _real_live
lg_live = {}
pl.log_today(lg_live, "nba", "2026-12-27", "2026-12-27T10:35-05:00", payload, bd)
e_live = lg_live["2026-12-27"]["nba"]
check("a player ruled out since the nightly never makes the ticket, and the log says who",
      not any(x["pid"] == "p7" for t in e_live["tickets"].values() for x in t)
      and e_live["live_out"] == ["Seven (Out)"])
_li.feed = lambda league, now=None, _get=None: ({}, False, 0)
lg_fail = {}
pl.log_today(lg_fail, "nba", "2026-12-27", "2026-12-27T10:35-05:00", payload, bd)
check("an unreadable live list keeps the morning slate and says so",
      lg_fail["2026-12-27"]["nba"]["live_out"] is None
      and any(x["pid"] == "p7" for x in lg_fail["2026-12-27"]["nba"]["tickets"]["5"]))
pl._live = lambda league, games, payload: (games, [])

# ---- wiring ----
app = (ROOT / "app" / "app.py").read_text()
wf = (ROOT / ".github" / "workflows" / "slate-picks.yml").read_text()
page = (ROOT / "app" / "views" / "Parlay_Of_The_Day.py").read_text()
check("the page is under NBA, NHL and NFL; the pick job runs the log and commits it",
      app.count('("Parlay of the Day", "views/Parlay_Of_The_Day.py")') == 3
      and "python parlay_day_log.py" in wf and 'PATHS="$PATHS data/parlay"' in wf
      and wf.index("python parlay_day_log.py") < wf.index("git add $PATHS"))
check("the page reads the log, and flags a leg ruled out after the ticket froze",
      '"parlay" / "log.json"' in page and "requests" not in page and "urllib" not in page
      and "_now_out(legs, lgk)" in page and "⚠ OUT" in page
      and "Ruled out since this ticket was built" in page)

# ---- 12-31: early slates (a 1 PM tip, a 2 PM puck) ----
# 12-28 the NHL ticket was built at 6:56 PM for a 2 PM first game. A build
# after a game started must leave that game out, and freeze at the first
# game that hasn't.
full = {"games": games}            # e3 starts 1 PM, e1 7 PM, e2 8 PM
lg_e = {}
msg_e = pl.log_today(lg_e, "nba", "2026-12-27", "2026-12-27T15:10-05:00", full, bd, live=False)
ent = lg_e.get("2026-12-27", {}).get("nba") or {}
eids = {x.get("eid") for t in (ent.get("tickets") or {}).values() for x in t}
check("an early slate: a build after the first game uses only the games not started",
      ent.get("first_start") == "2026-12-27T19:00:00-05:00" and ent.get("skipped_started") == 1
      and "e3" not in eids and "already started" in msg_e)
lg_m = {}
pl.log_today(lg_m, "nba", "2026-12-27", "2026-12-27T10:35-05:00", full, bd, live=False)
ent_m = lg_m["2026-12-27"]["nba"]
check("built before the first game: every game counts, frozen at the 1 PM tip",
      ent_m["first_start"] == "2026-12-27T13:00:00-05:00" and ent_m["skipped_started"] == 0)
check("every game already started: no ticket",
      pl.log_today({}, "nba", "2026-12-27", "2026-12-27T21:00-05:00", full, bd, live=False)
      .startswith("every game already started"))
check("the page says when a ticket left out started games",
      'entry.get("skipped_started")' in page and "uses only the games that hadn't" in page)
import re as _re  # noqa: E402
_nc = [(int(m), int(h)) for m, h in _re.findall(
    r'cron:\s*"(\d+)\s+(\d+)', (ROOT / ".github" / "workflows" / "nightly-data.yml").read_text())]
check("no nightly cron sits on the top of the hour", bool(_nc) and all(m != 0 for m, _ in _nc))
check("a nightly run lands between midnight and 3 AM ET (the day's first look at its slate)",
      any(5 <= h < 8 for _, h in _nc))

# ---- 01-01: FanDuel's price breaks the -500 rule -> no leg (not "unpriced")
import engines.fd_props as _fdp  # noqa: E402
_real_lookup = _fdp.lookup
_fdp.lookup = lambda bd_, name, st: ({"ladder": {149.5: -700, 174.5: -600}, "line": 240.5,
                                      "over": -114} if name == "QB A" else None)
_c = pdy.nfl_candidates(nfl_games, {"_week": 16}, nbd, graded, {}, {"x": 1})
_fdp.lookup = _real_lookup
check("a player FanDuel prices only heavier than -500 is no leg (01-01)",
      not any(x["pid"] == "q1" for x in _c) and any(x["pid"] == "r1" for x in _c))

print(f"\n{len(fails)} failed" if fails else "\nall passed")
sys.exit(1 if fails else 0)
