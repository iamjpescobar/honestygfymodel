"""
Grading the public betting splits (12-23) — engines/splits_grade (systems,
outcomes, profit at DraftKings' own pre-game odds, verdicts) and
splits_grade.py (finals attached from ESPN, grade.json written).

Plain script — exits non-zero on failure. No network (ESPN is faked).

Negative controls, confirmed red by exit code when written (rule 4):
  - money_dog also taking FAVOURITES -> "money_dog backs only the
    underdog" fails
  - profit at negative odds computed as odds/100 -> "a -150 winner pays
    0.667 units" fails
"""
import json
import sys
import tempfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
sys.path.insert(0, str(ROOT))
from engines import splits_grade as sg  # noqa: E402
import splits_grade as script  # noqa: E402
import splits_log as sl  # noqa: E402

fails = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


def game(eid="1", ml=((-200, 0.80, 0.60), (170, 0.20, 0.40)), spread=None, total=None,
         when="Sat 12/12 · 7:00 PM ET", fetched="2026-12-12T17:05", result=None):
    (fo, fb, fh), (do, db, dh) = ml
    e = {"eid": eid, "away": "MIL Bucks", "home": "MEM Grizzlies", "away_abbr": "MIL",
         "home_abbr": "MEM", "when": when, "date_et": fetched[:10], "fetched_at_et": fetched,
         "markets": {"moneyline": [
             {"sel": "MEM Grizzlies", "odds": fo, "bets": fb, "handle": fh},
             {"sel": "MIL Bucks", "odds": do, "bets": db, "handle": dh}]}}
    if spread:
        e["markets"]["spread"] = spread
    if total:
        e["markets"]["total"] = total
    if result:
        e["result"] = result
    return e


# --- pieces ---------------------------------------------------------------
check("start time read from DK's label, year from the snapshot",
      sg.start_time(game()) == datetime(2026, 12, 12, 19, 0)
      and sg.start_time(game(when="Fri 1/2 · 1:00 PM ET")) == datetime(2027, 1, 2, 13, 0))
check("only pre-game snapshots count",
      sg.pre_game(game()) and not sg.pre_game(game(fetched="2026-12-12T19:05")))
check("a +170 winner pays 1.7 units", sg.profit(170, 1) == 1.7)
check("a -150 winner pays 0.667 units", abs(sg.profit(-150, 1) - 2 / 3) < 1e-9)
check("a loss is -1, a push 0", sg.profit(-110, -1) == -1.0 and sg.profit(-110, 0) == 0.0)
g = game(result={"away": 110, "home": 104},
         spread=[{"sel": "MEM Grizzlies -6.5", "odds": -110, "bets": 0.7, "handle": 0.5},
                 {"sel": "MIL Bucks +6.5", "odds": -110, "bets": 0.3, "handle": 0.5}],
         total=[{"sel": "Over 214.5", "odds": -110, "bets": 0.6, "handle": 0.45},
                {"sel": "Under 214.5", "odds": -110, "bets": 0.4, "handle": 0.55}])
mk = g["markets"]
check("moneyline outcome by team", sg.outcome(g, "moneyline", mk["moneyline"][1]) == 1
      and sg.outcome(g, "moneyline", mk["moneyline"][0]) == -1)
check("spread outcome (MIL +6.5 wins by 6 -> covers; MEM -6.5 does not)",
      sg.outcome(g, "spread", mk["spread"][1]) == 1 and sg.outcome(g, "spread", mk["spread"][0]) == -1)
check("total outcome (214 -> under 214.5)", sg.outcome(g, "total", mk["total"][1]) == 1
      and sg.outcome(g, "total", mk["total"][0]) == -1)
check("a spread landing on the number is a push",
      sg.outcome(dict(g, result={"away": 98, "home": 104}), "spread",
                 {"sel": "MIL Bucks +6", "odds": -110}) == 0)

ps = sg.picks(g)
names = [(s, m, r["sel"]) for s, m, r in ps]
check("money_dog backs only the underdog (money 40% vs bets 20% on MIL)",
      ("money_dog", "moneyline", "MIL Bucks") in names
      and not any(s == "money_dog" and sel == "MEM Grizzlies" for s, _m, sel in names))
check("fade_public: 25% of bets or fewer", ("fade_public", "moneyline", "MIL Bucks") in names)
check("money_lead: spread / total side whose money beats bets by 10+",
      ("money_lead", "spread", "MIL Bucks +6.5") in names
      and ("money_lead", "total", "Under 214.5") in names)
check("every underdog is the baseline", ("every_dog", "moneyline", "MIL Bucks") in names)
g2 = game(eid="2", ml=((-200, 0.80, 0.85), (170, 0.20, 0.15)))
check("no money_dog when money does not beat bets on the dog",
      not any(s == "money_dog" for s, _m, _r in sg.picks(g2)))

rep = sg.report({"nba": {"1": g, "2": game(eid="2", result={"away": 90, "home": 104}),
                         "3": game(eid="3", fetched="2026-12-12T19:30", result={"away": 120, "home": 90})}})
md = rep["nba"]["money_dog"]
check("report: units at the snapshot odds, in-game snapshots excluded",
      md["n"] == 2 and md["w"] == 1 and md["l"] == 1 and md["units"] == 0.7
      and rep["all"]["money_dog"]["n"] == 2)
check("too few bets -> 'too few', never an edge", md["verdict"] == "too few")
big = {str(i): game(eid=str(i), result={"away": 110, "home": 100}) for i in range(400)}
check("hundreds of winning bets at +170 -> 'edge'",
      sg.report({"nba": big})["nba"]["money_dog"]["verdict"] == "edge")

# --- the script, ESPN faked -----------------------------------------------
tmp = Path(tempfile.mkdtemp())
script.OUT = tmp / "splits"
(tmp / "splits" / "archive").mkdir(parents=True)
(tmp / "splits" / "archive" / "nba.json").write_text(json.dumps({"1": game(), "9": game(
    eid="9", when="Wed 12/23 · 7:30 PM ET", fetched="2026-12-23T10:35")}))
calls = []


def fake(lg, day):
    calls.append((lg, day))
    return [{"away": "Milwaukee Bucks", "home": "Memphis Grizzlies", "away_abbr": "MIL",
             "home_abbr": "MEM", "away_score": "110", "home_score": "104", "final": True}]


script.main(fetch=fake, now=datetime(2026, 12, 23, 11, 0))
arc = json.loads((tmp / "splits" / "archive" / "nba.json").read_text())
check("a finished game gets ESPN's final; tonight's game is left alone",
      arc["1"]["result"] == {"away": 110.0, "home": 104.0} and "result" not in arc["9"]
      and calls == [("nba", "20261212")])
gj = json.loads((tmp / "splits" / "grade.json").read_text())
check("grade.json carries the report, labels and the 300-bet bar",
      gj["report"]["nba"]["money_dog"]["w"] == 1 and gj["min_n"] == 300 and gj["labels"])
calls.clear()
script.main(fetch=fake, now=datetime(2026, 12, 23, 12, 0))
check("a graded game is never re-fetched", calls == [])
ev = script.events_of({"events": [{"status": {"type": {"name": "STATUS_FINAL", "completed": True}},
    "competitions": [{"competitors": [
        {"homeAway": "home", "score": "3", "team": {"displayName": "Boston Bruins", "abbreviation": "BOS"}},
        {"homeAway": "away", "score": "2", "team": {"displayName": "New Jersey Devils", "abbreviation": "NJ"}}]}]}]})
check("ESPN events read: names, abbreviations, scores, final",
      ev == [{"away": "New Jersey Devils", "home": "Boston Bruins", "away_abbr": "NJ",
              "home_abbr": "BOS", "away_score": "2", "home_score": "3", "final": True}])

# --- the archive merge ------------------------------------------------------
pre = game(result={"away": 1, "home": 2})
late = dict(game(fetched="2026-12-12T19:30"))
arc2 = sl.merge_archive({"1": pre}, [late], "2026-12-12T19:30", "2026-12-12")
check("an in-game snapshot never replaces the pre-game one", arc2["1"]["fetched_at_et"] == "2026-12-12T17:05")
arc3 = sl.merge_archive({"1": dict(pre, fetched_at_et="2026-12-12T10:35")}, [game()],
                        "2026-12-12T17:05", "2026-12-12")
check("a later PRE-game snapshot replaces an earlier one, keeping the result",
      arc3["1"]["fetched_at_et"] == "2026-12-12T17:05" and arc3["1"]["result"] == {"away": 1, "home": 2})

src = (ROOT / ".github" / "workflows" / "slate-picks.yml").read_text()
check("the daytime job grades before it logs, never failing the picks",
      src.index("python splits_grade.py ||") < src.index("python splits_log.py ||"))
home = (ROOT / "app" / "views" / "Home.py").read_text()
check("Home shows the graded record with its honest verdict", "_splits_grade_line()" in home
      and "too few to tell yet" in home)

if fails:
    print(f"\n{len(fails)} failed")
    sys.exit(1)
print("\nall ok")
