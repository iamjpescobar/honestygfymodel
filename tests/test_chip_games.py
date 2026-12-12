"""
Tap a chip to see its games (12-12) — the H2H / L5 / L10 / Season chips on
the NBA, NHL and NFL cards open into the games behind them.

Plain script — exits non-zero on failure. No network.

Negative controls, confirmed red by exit code when written (rule 4):
  - the panel listed oldest first -> "newest first" fails
  - a panel row counted as cleared AT the line (>= instead of >) ->
    "a game exactly on the line did not clear the over" fails
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
from engines import nba_cards as nc  # noqa: E402
from engines import nfl_cards as fc  # noqa: E402
from engines import nhl_cards as hc  # noqa: E402

fails = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


# --- NBA ---------------------------------------------------------------------
trend = [(f"12/0{i} {'BOS' if i == 2 else 'X'}", v, "REG") for i, v in enumerate([20, 30, 25, 18, 27, 31], 1)]
trend = [("PRE 10/10 Y", 40, "PRE")] + trend
h2h = [(lb, v, t) for lb, v, t in trend if "BOS" in lb]
wg = nc.window_games(trend, h2h)
check("newest first", wg["L5"][0] == ("12/06 X", 31) and wg["L5"][-1] == ("12/02 BOS", 30))
check("windows hold exactly the games the chips count",
      [len(wg[k]) for k in ("H2H", "L5", "L10", "L20", "Season")] == [1, 5, 6, 6, 6]
      and dict((l, k) for l, _r, k in nc.chips(trend, h2h, 24.5))
      == {"H2H": 1, "L5": 5, "L10": 6, "L20": 6, "Season": 6})
check("preseason games are never in a window", all("PRE" not in lb for lb, _v in wg["Season"]))
p = nc.games_html([("a", 25), ("b", 24.5), ("c", 10)], 24.5, "Over", "L5")
check("a game exactly on the line did not clear the over",
      p.count("lc-g-hit") == 1 and "1 of 3" in p)
check("under: below the line clears",
      nc.games_html([("a", 20), ("b", 30)], 24.5, "Under", "L5").count("lc-g-hit") == 1)
check("bars scale inside the panel (never past 100%)",
      "width:100.0%" not in nc.games_html([("a", 50)], 10, "Over", "L5")
      and "width:0.0%" in nc.games_html([("a", 0)], 10, "Over", "L5"))
check("no games or no line: no panel", nc.games_html([], 10, "Over", "x") == ""
      and nc.games_html([("a", 1)], None, "Over", "x") == "")

row = {"pid": "1", "name": "Jalen <b>", "team": "NYK", "opp": "BOS", "mu": {"pts": 26.1}}
c = nc.card_data(row, "pts", "Over", 24.5, 0.55, "-122", trend, h2h)
h = nc.html(c, "Points")
check("chips with games are tappable (details/summary), each opening its panel",
      h.count('<details class="lc-c-chipd">') == 5 and h.count("lc-g-panel") == 5
      and "12/06 X" in h and "▾" in h)
check("labels are escaped", "&lt;b&gt;" in h
      and "&lt;i&gt;x" in nc.games_html([("<i>x", 1)], 0.5, "Over", "x")
      and "<i>x" not in nc.games_html([("<i>x", 1)], 0.5, "Over", "x"))
c0 = nc.card_data(row, "pts", "Over", 24.5, 0.55, "-122", [], [])
check("a chip with no games stays a plain chip",
      "lc-c-chipd" not in nc.html(c0, "Points"))

# --- NHL ---------------------------------------------------------------------
log = [{"date": f"2026-11-{d:02d}", "opp": "Boston Bruins" if d % 7 == 0 else "Other Team", "sog": d % 5}
       for d in range(1, 23)]
g = hc.chip_games(log, "sog", {"Boston Bruins"}, 22)
check("NHL: H2H uses the whole season, newest first, short team name",
      [lb for lb, _ in g["H2H"]] == ["11/21 Bruins", "11/14 Bruins", "11/07 Bruins"])
check("NHL: season opens when the log holds the whole season", len(g["Season"]) == 22)
check("NHL: an old 10-game log leaves Season as the rate alone",
      "Season" not in hc.chip_games(log[-10:], "sog", set(), 22))
check("NHL nightly keeps the whole season; NHL Shots shows the last 10",
      'for g in gs]\n' in (ROOT / "nhl_precompute.py").read_text()
      and "for x in log[-10:]]" in (ROOT / "app" / "views" / "NHL_Shots.py").read_text())

# --- NFL ---------------------------------------------------------------------
nlog = [{"week": w, "opp": "Buffalo Bills" if w == 2 else "New York Jets", "rush_yds": y}
        for w, y in enumerate([80, 40, 95], 1)]
ng = fc.chip_games(nlog, "Rushing yards", {"Buffalo Bills", "BUF"})
check("NFL: week + short opponent, newest first",
      ng["L3"][0] == ("Wk 3 Jets", 95) and ng["H2H"] == [("Wk 2 Bills", 40)])
check("NFL: markets the log does not carry open nothing", fc.chip_games(nlog, "Carries", set()) == {})

if fails:
    print(f"\n{len(fails)} failed")
    sys.exit(1)
print("\nall ok")
