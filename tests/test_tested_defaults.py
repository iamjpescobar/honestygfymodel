"""
12-30 (Izzy: "do that for every league"): the research pages open on the
filter setup measured closest to the price (filters_probe.py on the DK
legs priced -500..-200 the site saved since mid-November).

  NBA Props cards: every grade but D, hit-rate window L20 at 80%+, Show
    Everyone (no filter -3.9 points vs the price; this setup -1.5; D -8.8)
  NBA Trends: preseason off, minutes line on
  NHL Model cards: "Projection clear of the line" on (shots 1+ over the
    line, points 0.5+); NHL Shots: Last 10, Minimum GP 10; Crease:
    Minimum starts 5
  NFL Projections: Cards to show Everyone; Long Shots: +300 to +599

Plain script — exits non-zero on failure. No network.

Negative controls, confirmed red by exit code when written (rule 4):
  - grade_keep dropping a player with no grade under the tested setup ->
    "tested setup drops D only; no grade is not a D" fails
  - clear_of_line passing a missing projection -> "a missing projection
    is not clear of the line" fails
  - NBA Props grade box back to no default -> "NBA Props opens on the
    tested grades" fails
  - card_line ignoring the alt cushion -> "the alt line is the half-point
    line that far under his projection" fails

The hit-rate filter was measured at the alt line (the line Izzy bets),
not DK's main line: at the main line L20 80%+ leaves about 1-2 players a
stat a night and barely moves the gap (-2.7 vs -4.9 on 36,931 overs). So
the cards open on "Card line: Alt line" (overs; projection minus the
alt-line helper's cushion), where about 3 in 10 players pass.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
from engines import nba_cards as c  # noqa: E402
from engines import nhl_cards as h  # noqa: E402

fails = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


T = list(c.TESTED_GRADES)
check("tested grades are everything but D", sorted(T) == ["A", "B", "C", "F"])
check("tested setup drops D only; no grade is not a D",
      not c.grade_keep("D", T) and c.grade_keep(None, T) and c.grade_keep("A", T)
      and c.grade_keep("F", T))
check("a hand-picked grade list keeps only those letters",
      c.grade_keep("A", ["A"]) and not c.grade_keep("C", ["A"]) and not c.grade_keep(None, ["A"]))
check("no grade chosen keeps everyone", c.grade_keep("D", []) and c.grade_keep(None, None))
check("tested hit window is an offered option",
      c.TESTED_HIT[0] in c.HIT_WINDOWS and c.TESTED_HIT[1] in c.HIT_MINS
      and c.TESTED_HIT == ("L20", 0.8))

check("shots: 1+ over the line is clear, 0.9 over is not",
      h.clear_of_line({"proj": 2.5, "line": 1.5}, "sog")
      and not h.clear_of_line({"proj": 2.4, "line": 1.5}, "sog"))
check("points: 0.5+ over the line is clear, less is not",
      h.clear_of_line({"proj": 1.0, "line": 0.5}, "pts")
      and not h.clear_of_line({"proj": 0.9, "line": 0.5}, "pts"))
check("a missing projection is not clear of the line",
      not h.clear_of_line({"proj": None, "line": 1.5}, "sog"))
check("a stat with no measured rule (goals) is not filtered",
      h.clear_of_line({"proj": 0.3, "line": 0.5}, "g"))

row = {"mu": {"pts": 24.2}, "line_pull": {"pts": {"line": 23.5}}}
check("the alt line is the half-point line that far under his projection",
      c.card_line(row, "pts", 22.5, 3.5) == (20.5, "ALT")
      and c.card_line(row, "pts", 22.5) == (23.5, "DK"))
check("no projection: no alt line (missing is not a line)",
      c.card_line({"mu": {}}, "pts", 22.5, 3.5) == (None, None))
_dv = c.card_data(row, "pts", "Under", 22.5, 0.5, "+100", [], [], alt_under=3.5)
_do = c.card_data(row, "pts", "Over", 22.5, 0.5, "+100", [], [], alt_under=3.5)
check("an Under keeps DK's line; an Over takes the alt line",
      _dv["line"] == 23.5 and _do["line"] == 20.5 and _do["line_src"] == "ALT")
check("the card tags the alt line", "alt line</span>" in c.html(_do, "Points"))

V = ROOT / "app" / "views"
src = {p: (V / f"{p}.py").read_text() for p in
       ("NBA_Props", "NBA_Trends", "NHL_Model", "NHL_Shots", "NHL_Crease",
        "NFL_Projections", "Long_Shots")}
check("NBA Props opens on the tested grades",
      "default=list(_cards.TESTED_GRADES)" in src["NBA_Props"]
      and "_cards.grade_keep(" in src["NBA_Props"])
check("NBA Props opens on L20 at 80% and shows everyone",
      "index=_hopts.index(_cards.TESTED_HIT[0])" in src["NBA_Props"]
      and "index=_cards.HIT_MINS.index(_cards.TESTED_HIT[1])" in src["NBA_Props"]
      and '["Top 30", "Top 60", "Everyone"], index=2' in src["NBA_Props"])
check("NBA Props cards open on the alt line",
      'segmented_control("Card line", ["Alt line", "DK line"], default="Alt line"' in src["NBA_Props"]
      and "_cards.card_line(r, stat, nv.his_line(r, stat), _alt_u)" in src["NBA_Props"])
check("NBA Trends: preseason off, minutes line on",
      'toggle("Show preseason", value=False, key="nbat_pre")' in src["NBA_Trends"]
      and 'toggle("Minutes line", value=True, key="nbat_min")' in src["NBA_Trends"])
check("NHL Model cards filter by the clear-of-line rule, on by default",
      '"Projection clear of the line", value=True' in src["NHL_Model"]
      and "_hc.clear_of_line(" in src["NHL_Model"])
check("NHL Shots: Last 10, minimum 10 games",
      'default="Last 10"' in src["NHL_Shots"] and '1, 20, 10, key="nhl_sl_gp"' in src["NHL_Shots"])
check("Crease: minimum 5 starts", '0, 20, 5, key="nhl_crease_min"' in src["NHL_Crease"])
check("NFL Projections shows every card",
      '["Top 12", "Top 24", "Everyone"], index=2' in src["NFL_Projections"])
check("Long Shots opens on +300 to +599",
      'index=list(PRICE_BANDS).index("+300 to +599")' in src["Long_Shots"])

# the views still compile
import py_compile  # noqa: E402
for p in src:
    try:
        py_compile.compile(str(V / f"{p}.py"), doraise=True)
        ok = True
    except py_compile.PyCompileError:
        ok = False
    check(f"{p} compiles", ok)

if fails:
    print(f"\n{len(fails)} FAILED")
    sys.exit(1)
print("\nall passed")
