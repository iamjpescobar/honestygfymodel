"""
NHL and NFL research defaults from the 12-31 measurement (Izzy: "set those
settings up for me please and also do the same for nfl as well").

NHL (filters_probe.py, 1,024 DK legs priced -500..-200): a player who
cleared the line in 0-2 of his last 5 hit 6.8 points under the price
(129 legs) -> NHL Model cards skip cold players by default. Letters are
not filtered: B and F ran weakest on shots legs but on 120-170 legs each.

NFL (data/nfl/graded_props.json, walk-forward: fit on the weeks before,
tested on the next): a fixed number of yards under the projection cleared
72-78% for the bigger half of projections and 87-93% for the smaller half
at the 80% target; the same cushion as a SHARE of the projection cleared
77-87% for both. So the safe line is proj x (1 - share) once the record
has MIN_N rows. Players with under 3 earlier games cleared only 55-68% in
5 of 6 markets -> left out of the safe-lines table (a switch brings them
back) and out of the Parlay of the Day.

Plain script — exits non-zero on failure. No network.

Negative controls, confirmed red by exit code when written (rule 4):
  - is_cold without the 5-game rule -> "four games is not cold" fails
  - safe_line ignoring the share -> "the safe line is a share of the
    projection once the record has enough rows" fails
  - the NFL page's under-3-games skip removed -> "the safe-lines table
    leaves out players with under 3 games by default" fails
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
from engines import nhl_cards as h  # noqa: E402
from engines import nfl_grade as ng  # noqa: E402

fails = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


def c(r, k):
    return {"chips": [("H2H", None, 0), ("L5", r, k), ("L10", 0.5, 10)]}


check("0-2 of his last 5 is cold", h.is_cold(c(0.4, 5)) and h.is_cold(c(0.0, 5)))
check("3 of 5 is not cold", not h.is_cold(c(0.6, 5)))
check("four games is not cold (missing is not a miss)", not h.is_cold(c(0.25, 4)))
check("no chips, not cold", not h.is_cold({}) and not h.is_cold(c(None, 0)))

T = {"Rushing yards": {"n": 200, "need": {"0.8": 28.2}, "need_pct": {"0.8": 0.5}}}
check("the safe line is a share of the projection once the record has enough rows",
      ng.safe_line(T, "Rushing yards", 0.8, 80.0)[:4] == (39.5, 200, "record", "pct")
      and ng.safe_line(T, "Rushing yards", 0.8, 30.0)[0] == 14.5)
small = {"Rushing yards": {"n": 40, "need": {"0.8": 20.0}, "need_pct": {"0.8": 0.5}}}
check("too few graded rows: the 12-27 fixed cushion, as before",
      ng.safe_line(small, "Rushing yards", 0.8, 80.0)[:4] == (51.5, 416, "12-27", "fixed"))
check("no projection, no line", ng.safe_line(T, "Rushing yards", 0.8, None)[0] is None)
rows = [["Rushing yards", 5, "A", "X", 100.0, 60.0, 90.0], ["Rushing yards", 5, "B", "X", 20.0, 10.0, 18.0],
        ["Rushing yards", 5, "C", "X", 50.0, 70.0, 45.0], ["Rushing yards", 5, "D", "X", 0.0, 3.0, None]]
cu = ng.cushions(rows)["Rushing yards"]
check("cushions() writes the share (a zero projection is skipped, not divided by)",
      "need_pct" in cu and set(cu["need_pct"]) == {str(t) for t in ng.TARGETS}
      and all(-1.0 <= v <= 1.0 for v in cu["need_pct"].values()))
shipped = json.loads((ROOT / "data" / "nfl" / "cushions.json").read_text())["markets"]
check("today's cushions.json carries the share for every market",
      all("need_pct" in v and "0.8" in v["need_pct"] for v in shipped.values()))
check("under 3 games is the cut", ng.MIN_GAMES == 3)

V = ROOT / "app" / "views"
nhl = (V / "NHL_Model.py").read_text()
nfl = (V / "NFL_Projections.py").read_text()
pdy = (ROOT / "app" / "engines" / "parlay_day.py").read_text()
check("NHL Model skips cold players by default",
      '"Skip cold players (0-2 of his last 5)", value=True' in nhl and "_hc.is_cold(c)" in nhl)
check("the safe-lines table leaves out players with under 3 games by default",
      '"Include players with under 3 games", value=False' in nfl
      and "float(r.get(\"GP\") or 0) < _ng.MIN_GAMES" in nfl
      and "_ng.safe_line(_cushions(), market, _tgt, r.get(\"Proj\"))" in nfl)
check("the Parlay of the Day's NFL legs use the same line and skip",
      "ng.safe_line(cushions or {}, mk, NFL_SAFE, proj)" in pdy and "ng.MIN_GAMES" in pdy)

import py_compile  # noqa: E402
for f in (V / "NHL_Model.py", V / "NFL_Projections.py"):
    try:
        py_compile.compile(str(f), doraise=True)
        ok = True
    except py_compile.PyCompileError:
        ok = False
    check(f"{f.name} compiles", ok)

print(f"\n{len(fails)} failed" if fails else "\nall passed")
sys.exit(1 if fails else 0)
