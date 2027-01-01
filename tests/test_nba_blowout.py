"""
01-01: BLOWOUT RISK on NBA P+R / PRA overs — a starter (28+ projected
minutes) whose team is a 12+ point underdog tonight (blowout_probe.py on
2025-26: those starters cleared alt lines 8 points less on P+R and 4 less
on PRA than in close games, Oct-Jan; about 10 less after). A label only:
no chance, price or number changes.

Plain script — exits non-zero on failure. No network.

Negative controls, confirmed red by exit code when written (rule 4):
  - the away team given the home spread -> "the away team's spread is
    ESPN's home spread flipped" fails
  - the favorite flagged too (abs(spread)) -> "a 12-point FAVORITE is not
    flagged" fails
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
from engines import nba_blowout as nb  # noqa: E402

fails = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


games = [{"home_abbr": "NO", "away_abbr": "LAL", "odds": {"details": "LAL -11.5", "spread": 12.5}},
         {"home_abbr": "X", "away_abbr": "Y", "odds": {}}]
sp = nb.team_spreads(games)
check("ESPN's spread is the home team's", sp.get("NO") == 12.5)
check("the away team's spread is ESPN's home spread flipped", sp.get("LAL") == -12.5)
check("no odds, no spread (missing is not zero)", "X" not in sp and "Y" not in sp)

star = {"team": "NO", "min": 34}
check("a starter on a 12+ point underdog, P+R over: flagged",
      nb.at_risk(star, "pr", "Over", sp) and nb.tag(star, "pra", "Over", sp) == " · BLOWOUT RISK")
check("a 12-point FAVORITE is not flagged", not nb.at_risk({"team": "LAL", "min": 36}, "pr", "Over", sp))
check("a bench player is not flagged", not nb.at_risk({"team": "NO", "min": 20}, "pr", "Over", sp))
check("only P+R and PRA (points, rebounds, R+A didn't hold in both halves)",
      not nb.at_risk(star, "pts", "Over", sp) and not nb.at_risk(star, "ra", "Over", sp))
check("an Under is not flagged", not nb.at_risk(star, "pr", "Under", sp))
check("11.5-point underdog is not flagged",
      not nb.at_risk({"team": "A", "min": 34}, "pr", "Over", {"A": 11.5}))

V = ROOT / "app" / "views"
props, sim = (V / "NBA_Props.py").read_text(), (V / "NBA_Sim.py").read_text()
check("NBA Props cards carry the tag and the note",
      "_nb.tag(r, stat, side, _spreads)" in props and "st.warning(\"⚠ \" + _nb.NOTE)" in props)
check("the simulator's legs carry the warning", "_nb.at_risk(p[\"row\"], st_, sd, _spreads, p[\"team\"])" in sim)
import py_compile  # noqa: E402
for f in ("NBA_Props.py", "NBA_Sim.py"):
    try:
        py_compile.compile(str(V / f), doraise=True)
        ok = True
    except py_compile.PyCompileError:
        ok = False
    check(f"{f} compiles", ok)

print(f"\n{len(fails)} failed" if fails else "\nall passed")
sys.exit(1 if fails else 0)
