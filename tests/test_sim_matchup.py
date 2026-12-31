"""
12-31 (Izzy: "is there a way to show matchup grades on the simulators?"):
the NBA and NHL simulators show the same A-F matchup letter the Props /
NHL cards show — a "Matchup" column in the every-player table (for the
side he leans; Over on a toss-up) and a "Matchup:" line under each
same-game-parlay leg (for the side picked). NBA D in orange with the
record's warning; NHL letters marked tiebreaker only. The NFL has no
letter grades anywhere on the site, so the NFL simulator is unchanged.

Rendered on 12-31's published payload with AppTest: both pages, no
exceptions, column and leg captions present.

Plain script — exits non-zero on failure. No network.

Negative controls, confirmed red by exit code when written (rule 4):
  - matchup_text ignoring the side -> "an Under flips the NHL letter" fails
  - the NBA leg caption removed -> "each NBA parlay leg shows its letter,
    and a D carries the warning" fails
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
from engines import nhl_cards as h  # noqa: E402

fails = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


row = {"dvp": {"sog": {"grade": "A", "effect_pct": 12.0, "rank": 30, "of": 32}}}
o, u = h.matchup_text(row, "sog", "Over"), h.matchup_text(row, "sog", "Under")
check("the NHL letter is the cards' letter", o.startswith("A"))
check("an Under flips the NHL letter", not u.startswith("A") and u != o)
check("points fall back to the shots matchup, like the cards", h.matchup_text(row, "pts").startswith("A"))
check("no matchup data: a dash, not a guess", h.matchup_text({}, "sog") == "—")

nba = (ROOT / "app" / "views" / "NBA_Sim.py").read_text()
nhl = (ROOT / "app" / "views" / "NHL_Sim.py").read_text()
check("NBA every-player table has a Matchup column for the leaning side",
      '"Matchup": nv.grade(p["row"], stat, _gside)' in nba)
check("each NBA parlay leg shows its letter, and a D carries the warning",
      '_g = nv.grade(p["row"], st_, sd)' in nba and "the grade that loses on the record" in nba)
check("NHL every-player table and legs show the letter",
      '"Matchup": _hcm.matchup_text(p["row"], stat,' in nhl
      and "_hcm.matchup_text(p['row'], st_, sd)" in nhl and "tiebreaker" in nhl)

import py_compile  # noqa: E402
for f in ("NBA_Sim.py", "NHL_Sim.py"):
    try:
        py_compile.compile(str(ROOT / "app" / "views" / f), doraise=True)
        ok = True
    except py_compile.PyCompileError:
        ok = False
    check(f"{f} compiles", ok)

print(f"\n{len(fails)} failed" if fails else "\nall passed")
sys.exit(1 if fails else 0)
