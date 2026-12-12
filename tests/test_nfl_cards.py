"""
NFL player cards on NFL Projections (12-11) — engines/nfl_cards (the
shared card layout, engines/nba_cards, for football).

Plain script — exits non-zero on failure. No network.

Negative controls, confirmed red by exit code when written (rule 4):
  - H2H matched on the abbreviation only (the log stores the full name)
    -> "H2H finds tonight's opponent by the log's full name" fails
  - a chip guessed for a market the log does not carry -> "market not in
    the log: every chip a dash, never a guess" fails
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
from engines import nba_cards as nc  # noqa: E402
from engines import nfl_cards as fc  # noqa: E402

fails = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


log = [{"week": w, "opp": "Buffalo Bills" if w == 2 else "X", "rush_yds": y, "rec_yds": 10, "td": t}
       for w, (y, t) in enumerate([(80, 1), (40, 0), (95, 1), (70, 0), (60, 0), (100, 2)], 1)]
row = {"Player": "Breece Hall", "Pos": "RB", "Team": "NYJ", "Opp": "BUF", "_opp_name": "Buffalo Bills",
       "Status": "", "GP": 6, "Proj": 74.2, "Matchup": 1.08, "Implied pts": 20.5,
       "_window": "Sun 1:00 PM", "_p": {"pid": "4427366", "log": log}}

check("line is the half-point nearest the projection", fc.line_near(74.2) == 74.5
      and fc.line_near(None) is None)
c = fc.card(row, "Rushing yards")
ch = {lab: (r, k) for lab, r, k in c["chips"]}
check("season chip: 3 of 6 cleared 74.5", ch["Season"] == (0.5, 6))
check("L3 chip: last three games (70, 60, 100) -> 1 of 3",
      abs(ch["L3"][0] - 1 / 3) < 1e-9 and ch["L3"][1] == 3)
check("H2H finds tonight's opponent by the log's full name", ch["H2H"] == (0.0, 1))
check("no book price: model basis, the pill is the projection",
      c["basis"] == "model" and c["pill_text"] == "74.2" and c["chance"] is None)
check("season average from the log", c["nums"][1] == ("Season avg", "74.2"))
check("matchup strip carries the multiplier and implied points",
      "×1.08" in c["strip"] and "20.5" in c["strip"])

c2 = fc.card(dict(row, Proj=4.1), "Carries")
check("market not in the log: every chip a dash, never a guess",
      all(r is None for _, r, _ in c2["chips"]) and c2["nums"][1][1] == "—")

td = fc.card(dict(row, Proj=42.0), "Anytime TD")
check("Anytime TD: chance and its fair price on the pill",
      abs(td["chance"] - 0.42) < 1e-9 and td["fair"] == nc.fair_price(0.42)
      and "worth it at" in td["pill_sub"])
tch = {lab: r for lab, r, _ in td["chips"]}
check("TD chips count scoring games (3 of 6 scored)", tch["Season"] == 0.5)

h = nc.html(c, "Rushing yards")
check("renders with an NFL headshot and the projection pill",
      "headshots/nfl/players/full/4427366.png" in h and "74.2" in h and "Proj rushing yards" in h)
check("names are escaped", "&lt;b&gt;" in nc.html(fc.card(dict(row, Player="<b>x"), "Rushing yards"), "x"))

check("'Active' is not flagged; 'Questionable' is (12-12 screenshot)",
      "lc-c-status" not in nc.html(fc.card(dict(row, Status="Active"), "Rushing yards"), "x")
      and "Questionable" in nc.html(fc.card(dict(row, Status="Questionable"), "Rushing yards"), "x"))

src = (ROOT / "app" / "views" / "NFL_Projections.py").read_text()
check("NFL Projections draws the cards", "_fc.card(r, market)" in src and "nfl_proj_cards" in src)

if fails:
    print(f"\n{len(fails)} failed")
    sys.exit(1)
print("\nall ok")
