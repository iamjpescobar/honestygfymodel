"""
NHL skater cards on NHL Model (12-11) — engines/nhl_cards (the NBA card
layout, engines/nba_cards, for hockey).

Plain script — exits non-zero on failure. No network.

Negative controls, confirmed red by exit code when written (rule 4):
  - DK's fair chance used when DK's line is not the card's line ->
    "DK's fair chance only at DK's own line, both prices posted" fails
  - a season chip guessed for a market without a season rate -> "no
    season rate: a dash, never a guess" fails
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
from engines import nba_cards as nc  # noqa: E402
from engines import nhl_cards as hc  # noqa: E402

fails = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


row = {"pid": "1", "name": "Auston Matthews", "pos": "C", "exp_sog": 3.4,
       "probs": {"sog3": 0.61, "sog4": 0.35}, "ice": {"recent": 20.1}, "pp": {"unit": "PP1", "l5": 3.2},
       "dvp": {"sog": {"grade": "B+", "effect_pct": 4.0, "rank": 20, "of": 32}},
       "dvp_all": {"sog": {"rank": 12}}}
sk = {"gp": 20, "sog3_rate": 0.55,
      "log": [{"opp": "Boston Bruins" if i == 3 else "X", "sog": s}
              for i, s in enumerate([3, 4, 2, 5, 1, 3, 4, 2, 3, 6], 1)]}
m25 = hc.market("Shots on goal O2.5")
c = hc.card(row, sk, m25, "TOR", "BOS", {"Boston Bruins"}, {"line": 2.5, "over": -110, "under": -110})
check("DK's fair chance at DK's own line, our model's in small print",
      c["basis"] == "dk" and abs(c["chance"] - 0.5) < 1e-9 and c["model"] == 0.61)
check("DK's fair chance only at DK's own line, both prices posted",
      hc.card(row, sk, m25, "TOR", "BOS", set(), {"line": 3.5, "over": -110, "under": -110})["basis"]
      == "model"
      and hc.card(row, sk, m25, "TOR", "BOS", set(), {"line": 2.5, "over": -110, "under": None})[
          "basis"] == "model")
ch = dict((lab, (r, k)) for lab, r, k in c["chips"])
check("chips: H2H vs tonight's opponent, L5 / L10 from his log, season rate",
      ch["H2H"] == (0.0, 1) and ch["L5"] == (0.8, 5) and ch["L10"] == (0.7, 10)
      and ch["Season"] == (0.55, 20))
c4 = hc.card(row, sk, hc.market("Shots on goal O3.5"), "TOR", "BOS", {"Boston Bruins"})
check("no season rate: a dash, never a guess", dict((l, (r, k)) for l, r, k in c4["chips"])[
    "Season"] == (None, 0))
check("the matchup letter, its rank and Overall D",
      c["grade"].startswith("B+") and "20th of 32" in c["grade"] and c["overall"] == "12th")
h = nc.html(c, "Shots on goal")
check("the card renders: line, DK fair, PP1, expected shots",
      "Over 2.5 Shots on goal" in h and "DK fair" in h and "PP1" in h and "3.40" in h
      and "headshots/nhl/" in h)
page = (ROOT / "app" / "views" / "NHL_Model.py").read_text()
check("NHL Model shows the cards with game / market / grade / count filters",
      "_hc.card(p, _logs.get(str(p.get(\"pid\"))), _mk, _team, _opp," in page
      and 'c2.selectbox("Market", _hc.LABELS' in page and "_nc.grade_letter(c[\"grade\"]) in _gr" in page)

print(f"\n{len(fails)} failed" if fails else "\nall passed")
sys.exit(1 if fails else 0)
