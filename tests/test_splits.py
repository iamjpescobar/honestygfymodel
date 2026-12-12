"""
Public betting splits on the Home slate tiles (12-12) — engines/splits
(the reader), splits_log.py (fetch / save / archive), engines/slate_home
(the bars), Home (today's snapshot only).

The reader is tested on REAL DraftKings Network markup: two game blocks cut
from the pages splits_probe.py fetched on 2026-12-12 (tests/fixtures/
dk_splits_sample.html — an NHL game in the text-title layout, an NBA game
in the logo layout).

Plain script — exits non-zero on failure. No network.

Negative controls, confirmed red by exit code when written (rule 4):
  - moneyline sides taken by POSITION (DraftKings lists the favourite
    first) -> "moneyline sides are found by name, not position" fails
  - an empty fetch overwriting the saved file -> "a failed or empty read
    keeps the previous file" fails
"""
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
sys.path.insert(0, str(ROOT))
from engines import slate_home as sh  # noqa: E402
from engines import splits as sp  # noqa: E402
import splits_log as sl  # noqa: E402

fails = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


HTML = (ROOT / "tests" / "fixtures" / "dk_splits_sample.html").read_text()
gs = sp.parse(HTML)
nhl, nba = gs
check("both real layouts parse: NHL text title, NBA logo title",
      (nhl["away"], nhl["home"], nba["away"], nba["home"])
      == ("NJ Devils", "BOS Bruins", "MIL Bucks", "MEM Grizzlies"))
check("event id, abbreviations (logo file / first word) and start time",
      nhl["eid"] == "35175530" and nba["eid"] == "35173515"
      and (nba["away_abbr"], nba["home_abbr"]) == ("MIL", "MEM")
      and (nhl["away_abbr"], nhl["home_abbr"]) == ("NJ", "BOS")
      and nba["when"] == "Sat 12/12 · 5:10 PM ET")
check("all three markets, Puck Line read as the spread",
      all(set(g["markets"]) == {"moneyline", "spread", "total"} for g in gs)
      and nhl["markets"]["spread"][0]["sel"] == "NJ Devils -1.5")
ml = nba["markets"]["moneyline"]
check("rows: selection, odds (unicode minus), handle, bets",
      ml[0] == {"sel": "MEM Grizzlies", "odds": -386, "handle": 0.55, "bets": 0.92}
      and ml[1] == {"sel": "MIL Bucks", "odds": 306, "handle": 0.45, "bets": 0.08})
check("moneyline sides are found by name, not position",
      sp.moneyline_pair(nba) == {"bets": (0.08, 0.92), "money": (0.45, 0.55)}
      and sp.moneyline_pair(nhl) == {"bets": (0.45, 0.55), "money": (0.7, 0.3)})
check("a page with no games parses to nothing", sp.parse("<html>nothing</html>") == [])

ours = {"away": "Milwaukee Bucks", "home": "Memphis Grizzlies", "away_abbr": "MIL",
        "home_abbr": "MEM"}
check("matched to our game by nickname", sp.match(ours, gs) is nba)
check("home / away flipped is not a match",
      sp.match(dict(ours, away=ours["home"], home=ours["away"], away_abbr="MEM",
                    home_abbr="MIL"), gs) is None)
check("ESPN abbreviations that differ from DK's still match by name ('NJ' vs 'NJD')",
      sp.match({"away": "New Jersey Devils", "home": "Boston Bruins", "away_abbr": "NJD",
                "home_abbr": "BOS"}, gs) is nhl)
check("'Golden Knights' / 'Maple Leafs' / 'Trail Blazers' nicknames keep both words",
      sp.nickname("VGK Golden Knights") == "golden knights"
      and sp.nickname("POR Trail Blazers") == "trail blazers")

# --- splits_log ---------------------------------------------------------------
check("a misread market (sides not ~100%) is dropped",
      "moneyline" not in (sl.sane(dict(nba, markets=dict(nba["markets"], moneyline=[
          dict(ml[0], bets=0.9), dict(ml[1], bets=0.5)]))) or {}).get("markets", {}))
tmp = Path(tempfile.mkdtemp())
sl.OUT = tmp / "splits"
calls = []


def fake(url):
    calls.append(url)
    return HTML if "42133" in url else "<html></html>"   # only the NHL page has games


sl.main(get=fake)
saved = json.loads((tmp / "splits" / "nhl.json").read_text())
check("saves the league's snapshot with its fetch time",
      len(saved["games"]) == 2
      and __import__("re").fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d", saved["fetched_at_et"]))
check("asks DraftKings for today's NBA / NHL and the NFL week",
      any("tb_eg=42648&tb_edate=today" in u for u in calls)
      and any("tb_eg=42133&tb_edate=today" in u for u in calls)
      and any("tb_eg=88808&tb_edate=n7days" in u for u in calls))
(tmp / "splits" / "nba.json").write_text('{"fetched_at_et":"keep","games":[1]}')
sl.main(get=fake)
check("a failed or empty read keeps the previous file",
      json.loads((tmp / "splits" / "nba.json").read_text())["fetched_at_et"] == "keep")


def boom(url):
    raise RuntimeError("blocked")


sl.main(get=boom)
check("...and a fetch error too", json.loads((tmp / "splits" / "nba.json").read_text())
      ["fetched_at_et"] == "keep" and (tmp / "splits" / "nhl.json").exists())
arc = sl.merge_archive({"old": {"date_et": "2026-01-01"}, "keep": {"date_et": "2026-12-01"}},
                       [nba], "2026-12-12T17:05", "2026-12-12")
check("archive keeps each game's latest snapshot and drops entries past 180 days",
      set(arc) == {"keep", "35173515"} and arc["35173515"]["fetched_at_et"] == "2026-12-12T17:05")

# --- the tiles ------------------------------------------------------------------
g = {"away": "Milwaukee Bucks", "home": "Memphis Grizzlies", "away_abbr": "MIL",
     "home_abbr": "MEM", "time_et": "5:10 PM", "status": "scheduled",
     "model": {"p_home": 0.8, "away_score": 105.0, "home_score": 115.0, "total": 220.0}}
t = sh.tiles("nba", [g], gs)[0]
h = sh.tile_html(t)
check("tile shows bets 8% · 92% and money 45% · 55% for its own game",
      "Bets" in h and "8% · 92%" in h and "Money" in h and "45% · 55%" in h)
check("public bars carry no pick colour (no accent / stat colours)",
      "sh-pa" in h and "sh-ph" in h and "accent" not in sh.css({k: k for k in (
          "text", "text_faint", "text_muted", "surface", "surface_raised", "border", "warn",
          "accent")}).split(".sh-pubs")[1])
check("no split for a game: no public bars, never 0%",
      "sh-pubs" not in sh.tile_html(sh.tiles("nba", [dict(g, away="Utah Jazz", away_abbr="UTAH")],
                                             gs)[0]))
src = (ROOT / "app" / "views" / "Home.py").read_text()
check("Home shows only TODAY's snapshot, off disk",
      '[:10] != _today' in src and "_sp.load(lg, [_sg._PUBLISHED, _sg._REPO])" in src
      and "requests" not in src.split("def _render_slate")[1].split("def _render_best_games")[0])
wf = (ROOT / ".github" / "workflows" / "slate-picks.yml").read_text()
check("the daytime job logs splits before its commit, never failing the picks, and commits them",
      wf.index("python splits_log.py ||") < wf.index("Commit the pick record")
      and 'PATHS="$PATHS data/splits"' in wf)

if fails:
    print(f"\n{len(fails)} failed")
    sys.exit(1)
print("\nall ok")
