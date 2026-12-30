"""
FanDuel prices (12-29) — engines/fd_props, fd_props_snapshot.py, and
where they're used: the Parlay of the Day (FD first), NBA Props' alt
helper and NFL Projections' Safe alt lines.

The fixture markets copy what fd_probe.py saved from FanDuel's live feed
on 12-28 (data/fd_probe/latest.json): "Rudy Gobert - Points" Over/Under
9.5, "20+ Points" with player-name runners, "AJ Barner - Alt Receiving
Yds" with "AJ Barner 10+ Yards" runners, and so on.

Plain script — exits non-zero on failure. No network.

Negative controls, confirmed red by exit code when written (rule 4):
  - a "20+" rung read as line 20 -> "a 20+ rung is line 19.5" fails
  - the quarter / half skip removed -> "game markets, quarters and
    specials are not player lines" fails
  - merge() overwriting the first price -> "each run keeps the latest
    rows and the FIRST price seen" fails
  - the picker ignoring FanDuel -> "the parlay uses FanDuel's price
    where FanDuel has the line" fails
"""
import json
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
sys.path.insert(0, str(ROOT))
from engines import fd_props as fp  # noqa: E402
from engines import parlay_day as pdy  # noqa: E402
import fd_props_snapshot as snap  # noqa: E402

fails = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


def odds(a):
    return {"winRunnerOdds": {"americanDisplayOdds": {"americanOdds": a}}}


def ou(player, stat, line, over, under):
    return {"marketName": f"{player} - {stat}", "runners": [
        dict(odds(over), runnerName=f"{player} Over {line}", handicap=line),
        dict(odds(under), runnerName=f"{player} Under {line}", handicap=line)]}


def ladder(n, stat, players):
    return {"marketName": f"{n}+ {stat}", "runners": [
        dict(odds(a), runnerName=p, handicap=0) for p, a in players]}


def alt(player, stat, unit, rungs):
    return {"marketName": f"{player} - Alt {stat}", "runners": [
        dict(odds(a), runnerName=f"{player} {n}+ {unit}", handicap=0) for n, a in rungs]}


nba_mk = {
    "1": ou("Rudy Gobert", "Points", 9.5, -110, -120),
    "2": ladder(20, "Points", [("Nikola Jokic", -350), ("Jamal Murray", -235)]),
    "3": ladder(10, "Points", [("Nikola Jokic", -3000), ("Rudy Gobert", -105)]),
    "4": ou("Cam Johnson", "Reb + Ast", 4.5, -110, -120),
    "5": ladder(15, "Pts + Reb + Ast", [("Cam Johnson", -400)]),
    "6": {"marketName": "Total Points", "runners": [dict(odds(-110), runnerName="Over",
                                                         handicap=228.5)]},
    "7": {"marketName": "Moneyline", "runners": [dict(odds(-150), runnerName="Denver Nuggets")]},
    "8": ou("Nikola Jokic", "1st Qtr Points", 7.5, -115, -115),
    "9": ladder(4, "Assists", [("Jaren Jackson Jr.", -300)]),
    "10": dict(ladder(25, "Points", [("Nikola Jokic", -150)]), inPlay=True),
    # 12-29: a season future from the real feed, read as "points" before the fix
    "11": {"marketName": "Pittsburgh Penguins - X+ Regular Season Points 2026-27", "runners": [
        dict(odds(-155), runnerName="Pittsburgh Penguins 80+ Points", handicap=0)]},
}
rows = fp.parse_event("nba", nba_mk)
by = {(p, st, ln, "over" if side == "lad" else side): pr for p, st, ln, side, pr in rows
      if not (p == "Rudy Gobert" and side == "lad")}
check("O/U lines read both sides at the handicap",
      by[("Rudy Gobert", "pts", 9.5, "over")] == -110 and by[("Rudy Gobert", "pts", 9.5, "under")] == -120
      and by[("Cam Johnson", "ra", 4.5, "over")] == -110)
check("a 20+ rung is line 19.5, its runners are the players",
      by[("Nikola Jokic", "pts", 19.5, "over")] == -350 and by[("Jamal Murray", "pts", 19.5, "over")] == -235
      and by[("Cam Johnson", "pra", 14.5, "over")] == -400)
check("game markets, quarters and specials are not player lines",
      not any(p in ("Over", "Denver Nuggets", "Pittsburgh Penguins") for p, *_ in rows)
      and not any(ln == 7.5 for _p, _s, ln, *_ in rows)
      and ("Nikola Jokic", "pts", 24.5, "over") not in by)

nfl_mk = {
    "1": alt("AJ Barner", "Receiving Yds", "Yards", [(5, -1100), (10, -440), (15, -245), (20, -152)]),
    "2": alt("Rashid Shaheed", "Receptions", "Receptions", [(1, -700), (2, -152), (3, 205)]),
    "3": ou("Tetairoa McMillan", "Total Receptions", 5.5, -104, -128),
    "4": ou("Chuba Hubbard", "Rushing + Receiving Yds", 71.5, -114, -114),
    "5": {"marketName": "Player To Record a 30+ Yard Reception", "runners": [
        dict(odds(150), runnerName="Cooper Kupp", handicap=0)]},
}
nrows = fp.parse_event("nfl", nfl_mk)
nby = {(p, st, ln): pr for p, st, ln, side, pr in nrows if side in ("over", "lad")}
check("NFL alt ladders and O/U lines map to our markets",
      nby[("AJ Barner", "rec_yds", 9.5)] == -440 and nby[("Rashid Shaheed", "rec", 0.5)] == -700
      and nby[("Tetairoa McMillan", "rec", 5.5)] == -104
      and nby[("Chuba Hubbard", "scrim_yds", 71.5)] == -114
      and not any(p == "Cooper Kupp" for p, *_ in nrows))

bd = fp.board({"e1": {"rows": rows}, "e2": {"rows": nrows}})
g = fp.lookup(bd, "Rudy Gobert", "pts")
check("the board: the O/U is the main line, the 10+ rung stays its own price",
      g["line"] == 9.5 and g["over"] == -110 and g["under"] == -120
      and g["ladder"] == {9.5: -105})
check("a name matches across spellings (Jr., accents, dots)",
      fp.norm_name("Jaren Jackson Jr.") == fp.norm_name("Jaren Jackson")
      and fp.norm_name("Nikola Jokić") == "nikola jokic"
      and fp.norm_name("Mitchell Marner") == fp.norm_name("Mitch Marner")
      and fp.lookup(bd, "Jaren Jackson", "ast")["ladder"] == {3.5: -300})
b = fp.lookup(bd, "AJ Barner", "rec_yds")
check("the FanDuel bet at or under a line, and the price at exactly a line",
      fp.best_at_or_under(b, 12.0) == (9.5, -440) and fp.best_at_or_under(b, 4.0) is None
      and fp.price_at(b, 14.5) == -245 and fp.price_at(b, 13.5) is None
      and fp.rung_label(9.5, -440) == "10+ at -440")

# ---- the snapshot: league page -> games -> tabs, merged into the day file ----
ET = ZoneInfo("America/New_York")
now = datetime(2026, 12, 29, 12, 0, tzinfo=ET)
calls = []


def fake_get(url):
    calls.append(url)
    if "content-managed-page" in url:
        return {"status": 200}, json.dumps({"attachments": {"events": {
            "9": {"name": "NBA Futures", "openDate": "2027-06-01T00:00:00Z"},
            "11": {"name": "Minnesota Timberwolves @ Denver Nuggets",
                   "openDate": "2026-12-30T02:00:00Z"},
            "12": {"name": "Early @ Game", "openDate": "2026-12-29T15:00:00Z"}}}}).encode()
    if "eventId=11" in url and "tab=player-points" in url:
        return {"status": 200}, json.dumps({"attachments": {"markets": nba_mk}}).encode()
    return {"status": 200}, json.dumps({"attachments": {"markets": {}}}).encode()


by_day, msg = snap.snapshot("nba", fake_get, now, pause=0)
check("upcoming games only (no futures, nothing already started), filed by ET date",
      list(by_day) == ["2026-12-29"] and list(by_day["2026-12-29"]) == ["11"]
      and not any("eventId=12" in u or "eventId=9" in u for u in calls)
      and "player-points" in msg)
m1 = snap.merge(None, by_day["2026-12-29"], "2026-12-29 12:00")
later = {"11": dict(by_day["2026-12-29"]["11"], rows=[["Rudy Gobert", "pts", 9.5, "over", -125]])}
m2 = snap.merge(m1, later, "2026-12-29 17:00")
check("each run keeps the latest rows and the FIRST price seen",
      m2["events"]["11"]["rows"] == [["Rudy Gobert", "pts", 9.5, "over", -125]]
      and m2["events"]["11"]["first"]["Rudy Gobert|pts|9.5|over"] == -110
      and m2["as_of"] == "2026-12-29 17:00")
import tempfile  # noqa: E402
with tempfile.TemporaryDirectory() as d:
    rc = snap.main(fake_get, now, Path(d), pause=0)
    saved = json.loads((Path(d) / "nba" / "2026-12-29.json").read_text())
    rc2 = snap.main(lambda u: ({"status": 403, "error": "blocked"}, None), now, Path(d), pause=0)
    kept = json.loads((Path(d) / "nba" / "2026-12-29.json").read_text())
check("the day file is written; a blocked night keeps it and never fails the run",
      rc == 0 and rc2 == 0 and "11" in saved["events"] and kept == saved)
fbd, as_of = fp.load("nba", [Path("/nowhere"), ROOT / "tests" / "fixtures"], "2099-01-01")
check("no file -> an empty board, not an error", fbd == {} and as_of is None)

# ---- the Parlay of the Day uses FanDuel where it has the line ----
games = [{"event_id": "e1", "away_abbr": "MIN", "home_abbr": "DEN",
          "away_props": [{"pid": "p1", "name": "Nikola Jokic", "mu": {"pts": 28.0}},
                         {"pid": "p2", "name": "Aaron Gordon", "mu": {"pts": 14.0}}]}]
dk = {"p1": {"points milestones": {"lines": {19.5: {"over": -400}}}},
      "p2": {"points milestones": {"lines": {9.5: {"over": -300}}}}}
c = pdy.candidates("nba", games, dk, bd)
bk = {(x["name"], x["line"]): (x["book"], x["price"]) for x in c}
check("the parlay uses FanDuel's price where FanDuel has the line",
      bk.get(("Nikola Jokic", 19.5)) == ("FD", -350) and ("Nikola Jokic", 9.5) not in bk
      and bk.get(("Aaron Gordon", 9.5)) == ("DK", -300))

# ---- wiring ----
wf = (ROOT / ".github" / "workflows" / "nightly-data.yml").read_text()
nba = (ROOT / "app" / "views" / "NBA_Props.py").read_text()
nfl = (ROOT / "app" / "views" / "NFL_Projections.py").read_text()
log = (ROOT / "parlay_day_log.py").read_text()
check("the nightly saves FanDuel's prices and commits them",
      "python fd_props_snapshot.py" in wf and "git add data/props_fd" in wf)
check("NBA Props' alt helper and NFL's Safe alt lines show FanDuel; the parlay log reads it",
      '"FanDuel": _fdp.rung_label(*_fr)' in nba and "_fdp.price_at(_fbk, ln)" in nba
      and "_fdp.best_at_or_under(" in nfl and '"FanDuel": (_fdp.rung_label(*_fr) + _ok)' in nfl
      and "fdp.load(lg, [ROOT / \"data\"], today)" in log)

print(f"\n{len(fails)} failed" if fails else "\nall passed")
sys.exit(1 if fails else 0)
