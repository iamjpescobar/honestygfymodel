"""
01-01 (Izzy: "add the start times in the games picker for all leagues just
like it shows on the simulator"): NBA Props, NHL Model, Goal Edge, NHL
Shots, NFL Props show "AWAY @ HOME  7:30 PM" in the Game picker (the value
underneath stays "AWAY @ HOME", so the filters and a reload are unchanged),
in start order; Long Shots' NHL / NBA game names carry the time. The
simulators, Live, First Basket and Bet Finder already did.

Plain script — exits non-zero on failure. No network.

Negative controls, confirmed red by exit code when written (rule 4):
  - NBA Props' picker without format_func -> "NBA Props shows the start
    time" fails
  - time_of ignoring the NFL kick time -> "NFL: kick date and time" fails
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
from engines import game_times as gt  # noqa: E402

fails = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


nba = {"away_abbr": "LAL", "home_abbr": "NO", "time_et": "8:00 PM", "start_et": "2027-01-01T20:00:00-05:00"}
early = {"away_abbr": "WSH", "home_abbr": "SA", "start_et": "2027-01-01T17:00:00-05:00"}
nfl = {"away_abbr": "DAL", "home_abbr": "NYG", "kick_date_et": "2027-01-03", "kick_time_et": "1:00 PM"}
check("NBA / NHL: the payload's time", gt.time_of(nba) == "8:00 PM")
check("no time field: read from the start", gt.time_of(early) == "5:00 PM")
check("NFL: kick date and time", gt.time_of(nfl) == "Sun 1/3 1:00 PM")
check("Long Shots' names go in start order",
      gt.by_time_in_label(["BOS @ CHI  3:00 PM", "FLA @ NSH  2:00 PM", "X @ Y"])
      == ["FLA @ NSH  2:00 PM", "BOS @ CHI  3:00 PM", "X @ Y"])
check("no time at all: blank, not midnight", gt.time_of({"away_abbr": "A", "home_abbr": "B"}) == "")
tm = gt.times([nba, early])
check("the picker shows the time beside the game", gt.show("LAL @ NO", tm) == "LAL @ NO  8:00 PM")
check("'All games' and unknown games show as they are",
      gt.show("All games", tm) == "All games" and gt.show("X @ Y", tm) == "X @ Y")
check("games in start order, like the simulators",
      gt.by_start(["LAL @ NO", "WSH @ SA"], [nba, early]) == ["WSH @ SA", "LAL @ NO"])

V = ROOT / "app" / "views"
for page, key in (("NBA_Props", "nbap_game"), ("NHL_Model", "nhlc_game"), ("NHL_Goal_Edge", "ge_game"),
                  ("NHL_Shots", "nhl_sl_game"), ("NFL_Props", "nfl_pl_game")):
    src = (V / f"{page}.py").read_text()
    i = src.find(f'key="{key}"')
    check(f"{page.replace('_', ' ')} shows the start time",
          i > 0 and "format_func=lambda x: _gt.show(x, _tm)" in src[i - 250:i + 120])
ls_src = (V / "Long_Shots.py").read_text()
nv_src = (ROOT / "app" / "engines" / "nba_view.py").read_text()
check("Long Shots' NHL and NBA game names carry the time",
      "_gt.show(f\"{g.get('away_abbr')} @ {g.get('home_abbr')}\", _gt.times([g]))" in ls_src
      and "_gt.show(f\"{g.get('away_abbr')} @ {g.get('home_abbr')}\", _gt.times([g]))" in nv_src)
import py_compile  # noqa: E402
for f in ("NBA_Props", "NHL_Model", "NHL_Goal_Edge", "NHL_Shots", "NFL_Props", "Long_Shots"):
    try:
        py_compile.compile(str(V / f"{f}.py"), doraise=True)
        ok = True
    except py_compile.PyCompileError:
        ok = False
    check(f"{f} compiles", ok)

print(f"\n{len(fails)} failed" if fails else "\nall passed")
sys.exit(1 if fails else 0)
