"""
Tonight's slate on Home (12-12) — engines/slate_home and its place on Home.

Plain script — exits non-zero on failure. No network.

Negative controls, confirmed red by exit code when written (rule 4):
  - finals kept on the slate -> "a final is not on tonight's slate" fails
  - a missing win chance printed as 50% -> "no model: a dash, never 50%"
    fails
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
from engines import slate_home as sh  # noqa: E402

fails = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


g = {"away_abbr": "BOS", "home_abbr": "NYK", "time_et": "7:30 PM", "status": "scheduled",
     "model": {"p_home": 0.58, "away_score": 109.2, "home_score": 113.6, "total": 222.8,
               "market_home": 0.55}}
t = sh.tile("nba", g)
check("tile carries both sides' chances, projected score and the market's",
      abs(t["p_away"] - 0.42) < 1e-9 and t["score"] == (109.2, 113.6)
      and t["market_home"] == 0.55 and t["when"] == "7:30 PM")
check("a final is not on tonight's slate", sh.tile("nba", dict(g, status="final")) is None)
check("preseason is not on the slate", sh.tile("nba", dict(g, game_type="preseason")) is None)
live = sh.tile("nhl", dict(g, status="in progress", detail="2nd 08:14"))
check("a live game says LIVE with the clock",
      live["live"] and "LIVE · 2nd 08:14" in sh.tile_html(live))
h = sh.tile_html(t)
check("tile shows 42% / 58%, the projection and the market",
      "42%" in h and "58%" in h and "Proj 109.2–113.6 · total 222.8" in h
      and "Market 45% / 55%" in h)
check("the split bar: away share then home share", 'style="width:42.0%"' in h
      and 'style="width:58.0%"' in h)
nm = sh.tile_html(sh.tile("nba", dict(g, model={})))
check("no model: a dash, never 50%", "—" in nm and "50%" not in nm and "sh-bar" not in nm)
check("NHL scores keep two decimals",
      "Proj 2.91–3.12" in sh.tile_html(sh.tile("nhl", dict(g, model={
          "p_home": 0.55, "away_score": 2.91, "home_score": 3.12, "total": 6.03}))))
nfl = sh.tile("nfl", dict(g, time_et=None, kick_time_et="1:00 PM", window="Sunday Early"))
check("NFL tiles read the TV window", nfl["when"] == "Sunday Early")
check("no pick language on a tile (game models have not beaten the market)",
      not any(w in h.lower() for w in ("pick", "lean", "bet ", "strong", "value")))
check("team abbreviations are escaped", "&lt;x&gt;" in sh.tile_html(sh.tile("nba", dict(
    g, away_abbr="<x>"))))
check("section counts its games", "2 games" in sh.section_html("NBA — tonight", [t, t], ""))

src = (ROOT / "app" / "views" / "Home.py").read_text()
check("Home draws the slate first and quiets the MLB hero out of season",
      src.index("_n_slate = _render_slate()") < src.index("_render_best_games(quiet_if_empty=bool(")
      and "if not games and quiet_if_empty:" in src)
check("Home's slate reads disk only (slate_guard / nfl_week), no fetch",
      "requests" not in src.split("def _render_slate")[1].split("def _render_best_games")[0])

if fails:
    print(f"\n{len(fails)} failed")
    sys.exit(1)
print("\nall ok")
