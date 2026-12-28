"""
NFL projections graded nightly + Safe alt lines (12-27) — engines/
nfl_grade, nfl_props_grade.py, views/NFL_Projections.py — and the
FanDuel probe (fd_probe.py).

Izzy: "fix nfl numbers and the pricing". Measured first (the engine's
docstring): the site misses by about what a season average does; his
cushions were thin for -400. The cushions now come from the graded record.

Plain script — exits non-zero on failure. No network.

Negative controls, confirmed red by exit code when written (rule 4):
  - the FIRST projection of the week kept instead of the last -> "the last
    projection before the game is the one graded" fails
  - the safe line rounded up past the cushion -> "the safe line is at
    least the cushion under" fails
  - need() using a market's own record under MIN_N rows -> "a thin record
    falls back to the 12-27 measurement" fails
  - a failed FanDuel request raising -> "the probe survives every failure"
    fails
  - (12-28) the first event opened again -> "futures are skipped: ..." fails
"""
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
sys.path.insert(0, str(ROOT))
from engines import nfl_grade as ng  # noqa: E402
import nfl_props_grade as npg  # noqa: E402
import fd_probe as fp  # noqa: E402

fails = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


log = [{"week": w, "pass_yds": y, "rush_yds": r, "rec_yds": None, "rec": None}
       for w, y, r in ((1, 250, 10), (2, 300, 5), (3, 200, 0), (4, 280, 12))]
wr = [{"week": w, "pass_yds": None, "rush_yds": None, "rec_yds": y, "rec": c}
      for w, y, c in ((1, 60, 5), (2, 80, 6), (3, 40, 3), (4, 90, 7))]
games = [{"away_abbr": "KC", "home_abbr": "NE",
          "away_players": [{"name": "QB One", "log": log}, {"name": "WR One", "log": wr}],
          "home_players": []}]
files = [("2026-12-20", {"week": 4, "markets": {"Passing yards": [
             {"player": "QB One", "team": "KC", "proj": 999.0}]}}),
         ("2026-12-21", {"week": 4, "markets": {
             "Passing yards": [{"player": "QB One", "team": "KC", "proj": 260.0}],
             "Rush + rec yards": [{"player": "WR One", "team": "KC", "proj": 70.0}],
             "Receptions": [{"player": "WR One", "team": "KC", "proj": 5.5},
                            {"player": "Nobody", "team": "KC", "proj": 3.0}]}})]
rows = ng.grade(files, games)
by = {(r[0], r[2]): r for r in rows}
check("the last projection before the game is the one graded",
      by[("Passing yards", "QB One")][4] == 260.0 and by[("Passing yards", "QB One")][5] == 280.0)
check("his average from earlier weeks only; rush + rec adds both, a missing half counts 0",
      by[("Passing yards", "QB One")][6] == 250.0 and by[("Rush + rec yards", "WR One")][5] == 90.0)
check("a player with no game log is not graded", ("Receptions", "Nobody") not in by)
old = [["Passing yards", 3, "QB Bye", "BUF", 240.0, 210.0, 230.0]]
merged = ng.merge(old, rows)
check("the record keeps earlier rows (a player on bye this week stays)",
      any(r[2] == "QB Bye" for r in merged) and len(merged) == len(rows) + 1)

R = [["Rushing yards", 5, f"p{i}", "X", 60.0, float(a), None] for i, a in enumerate(range(20, 120))]
t = ng.cushions(R)["Rushing yards"]
check("the cushion for a target is the measured spread of (projection - actual)",
      t["n"] == 100 and t["need"]["0.8"] == 21.0 and t["at"]["20"] == 0.79)
check("a thin record falls back to the 12-27 measurement",
      ng.need({"Rushing yards": t}, "Rushing yards", 0.8) == (28.2, 416, "12-27")
      and ng.need({"Rushing yards": dict(t, n=500)}, "Rushing yards", 0.8)[2] == "record"
      and ng.need({}, "Carries", 0.8) == (None, 0, None))
check("the safe line is at least the cushion under",
      ng.alt_line(251.3, 56.3) == 194.5 and ng.alt_line(251.3, 56.9) == 193.5
      and ng.alt_line(5.5, 2.1) == 2.5 and ng.alt_line(1.0, 2.1) is None)
check("worth-it prices: 75% -300, 80% -400, 85% -567",
      ng.fair_american(0.75) == -300 and ng.fair_american(0.8) == -400
      and ng.fair_american(0.85) == -567)

with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    (d / "log").mkdir()
    for day, js in files:
        (d / "log" / f"{day}.json").write_text(json.dumps(js))
    (d / "games.json").write_text(json.dumps({"games": games}))
    (d / "graded.json").write_text(json.dumps(old))
    npg.main(d / "games.json", d / "log", d / "graded.json", d / "cush.json")
    g2 = json.loads((d / "graded.json").read_text())
    c2 = json.loads((d / "cush.json").read_text())
    rc = npg.main(d / "missing.json", d / "log", d / "graded.json", d / "cush.json")
check("the nightly script merges, writes the cushions, and survives a missing slate",
      len(g2) == len(rows) + 1 and "Passing yards" in c2["markets"] and rc == 0)
seed = json.loads((ROOT / "data" / "nfl" / "cushions.json").read_text())["markets"]
check("the season's record ships with the batch (weeks 3-16, 2,000+ rows)",
      sum(v["n"] for v in seed.values()) >= 2000 and seed["Passing yards"]["need"]["0.8"] > 60)

# ---- FanDuel probe ----
def bad_get(url):
    return {"status": 403, "error": "HTTPError: Forbidden"}, None


calls = []


def good_get(url):
    calls.append(url)
    if "content-managed-page" in url:
        return {"status": 200}, json.dumps({"attachments": {
            "events": {"9": {"name": "NBA Futures"}, "123": {"name": "A @ B"}},
            "markets": {"m9": {"marketName": "20+ Points", "eventId": 123, "runners": [
                {"runnerName": "Player A", "winRunnerOdds": {"americanDisplayOdds":
                                                             {"americanOdds": -150}}}]}}}}).encode()
    return {"status": 200}, json.dumps({"attachments": {"markets": {"m1": {
        "marketName": "Player A - Points", "marketType": "PLAYER_A_TOTAL_POINTS",
        "runners": [{"runnerName": "Over", "handicap": 20.5,
                     "winRunnerOdds": {"americanDisplayOdds": {"americanOdds": -115}}}]}}}}).encode()


fp.time.sleep = lambda s: None
s_bad = fp.probe(bad_get)
s_good = fp.probe(good_get)
tab = s_good["leagues"]["nba"]["event_tabs"]["player-points"]
check("the probe survives every failure",
      all(r["tries"][0]["status"] == 403 for r in s_bad["leagues"].values())
      and len(fp.verdict(s_bad)) == 3)
check("futures are skipped: the probe opens a real game and samples the player ladders",
      s_good["leagues"]["nba"]["event_opened"]["eventId"] == "123"
      and all("eventId=9&" not in u for u in calls)
      and s_good["leagues"]["nba"]["league_page_ladders"]["samples"][0]["runners"][0]
      == {"runnerName": "Player A", "selectionId": None, "handicap": None, "american": -150,
          "result": None, "runnerStatus": None})
check("a readable feed is summarized: market names and sample prices, not whole pages",
      tab["n_markets"] == 1 and tab["samples"][0]["runners"][0]["american"] == -115
      and len(json.dumps(s_good)) < 60000)

# ---- wiring ----
wf = (ROOT / ".github" / "workflows" / "nightly-data.yml").read_text()
page = (ROOT / "app" / "views" / "NFL_Projections.py").read_text()
check("the nightly grades NFL after the NFL fetch and commits the record; probes FanDuel",
      wf.index("python nfl_precompute.py") < wf.index("python nfl_props_grade.py")
      < wf.index("git add data/nfl/graded_props.json")
      and "python fd_probe.py" in wf and "git add data/fd_probe" in wf)
check("NFL Projections shows Safe alt lines from the record",
      "_ng.need(_cushions(), market, _tgt)" in page and '"nfl" / "cushions.json"' in page
      and "Safe alt lines" in page)

print(f"\n{len(fails)} failed" if fails else "\nall passed")
sys.exit(1 if fails else 0)
