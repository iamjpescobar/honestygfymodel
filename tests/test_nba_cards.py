"""
NBA player cards on NBA Props (12-11) — engines/nba_cards, the "Cards"
view in views/NBA_Props.py.

Izzy (12-11): make the site look better — "player cards" like the HOF app:
face and team, projection beside DraftKings' line and his usual line,
colored hit-rate chips, the chance + worth-it pill.

Plain script — exits non-zero on failure. No network.

Negative controls, confirmed red by exit code when written (rule 4):
  - a window with no games read as 0% -> "no games: a dash, never 0%" fails
  - unders counted like overs -> "an under hits below the line" fails
  - (12-11 later) the pill keeping our model's chance at DK's line -> "at
    DraftKings' line the pill is DK's fair chance" fails
  - a 1-game window colored like a real one -> "fewer than 3 games:
    shown, but neutral" fails
  - (12-11 grades) any text read as a letter -> "the grade filter reads
    the letter, and '—' is no grade" fails
  - (12-26) the pill's model note written into `sub` again -> "the card
    keeps its team / ~minutes line next to the DK fair pill" fails
  - (12-26) too few games passing the hit-rate filter -> "hit-rate filter:
    rate and games both count; too few games is not a pass" fails
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
from engines import nba_cards as c  # noqa: E402

fails = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


check("hit rate over a line", c.hit_rate([20, 25, 30, 18], 22.5) == (0.5, 4))
check("an under hits below the line", c.hit_rate([20, 25, 30, 18], 22.5, "Under") == (0.5, 4)
      and c.hit_rate([20, 21], 22.5, "Under") == (1.0, 2))
check("no games: a dash, never 0%", c.hit_rate([], 22.5) == (None, 0))
row = {"pid": "9", "name": "Al <b>Able</b>", "team": "CHA", "opp": "WSH", "min": 34,
       "mu": {"pts": 24.1}, "line_pull": {"pts": {"raw": 22.0, "line": 23.5}}}
check("the card's line is DraftKings' when the projection was pulled to it",
      c.card_line(row, "pts", 21.5) == (23.5, "DK"))
check("else his usual line", c.card_line({"mu": {}}, "pts", 21.5) == (21.5, "usual")
      and c.card_line({}, "pts", None) == (None, None))
tv = [(f"g{i}", v, "REG") for i, v in enumerate([10, 30, 30, 30, 10, 30, 30])] + \
     [("pre", 50, "PRE")]
ch = c.chips(tv, [("h", 30, "REG")], 23.5)
check("five windows: H2H, L5, L10, L20, season — regular games only",
      [x[0] for x in ch] == ["H2H", "L5", "L10", "L20", "Season"]
      and ch[0] == ("H2H", 1.0, 1) and ch[1][2] == 5 and ch[4] == ("Season", 5 / 7, 7))
d = c.card_data(row, "pts", "Over", 21.5, 0.55, "-122", tv, [], " · NEW TEAM")
h = c.html(d, "Points")
check("names are escaped (no markup from the data)", "Al &lt;b&gt;Able&lt;/b&gt;" in h
      and "<b>Able</b>" not in h)
check("the card shows the line, the DK tag, the chance pill and the flags",
      "Over 23.5 Points" in h and "DK line" in h and "55%" in h and "-122" in h
      and "NEW TEAM" in h)
check("no chance: the pill says so", "no chance" in c.html(dict(d, chance=None), "Points"))
check("tones: 60%+ good, 40-60 mid, under 40 bad, missing na",
      [c.tone(x) for x in (0.6, 0.5, 0.39, None)] == ["good", "mid", "bad", "na"])
# 12-11 later: DK's fair chance at DK's line; neutral chips on tiny samples
pr = dict(row, line_pull={"pts": {"raw": 22.0, "line": 23.5, "over": -110, "under": -110}})
check("DK's no-vig chance from both prices", abs(c.dk_fair(pr, "pts", "Over") - 0.5) < 1e-9
      and c.dk_fair(row, "pts", "Over") is None)
dd = c.card_data(pr, "pts", "Over", 21.5, 0.44, "+127", tv, [], "")
check("at DraftKings' line the pill is DK's fair chance, our model's in small print",
      dd["basis"] == "dk" and abs(dd["chance"] - 0.5) < 1e-9 and dd["model"] == 0.44
      and "DK fair" in c.html(dd, "Points") and "model 44%" in c.html(dd, "Points"))
du = c.card_data({"mu": {"pts": 20}}, "pts", "Over", 21.5, 0.44, "+127", tv, [], "")
check("at his usual line the pill stays our model's", du["basis"] == "model" and du["chance"] == 0.44)
check("fewer than 3 games: shown, but neutral",
      c.tone(1.0, 1) == "na" and c.tone(1.0, 3) == "good"
      and 'lc-na"><span>H2H</span><b>100%</b>' in c.html(c.card_data(
          row, "pts", "Over", 21.5, 0.5, "+100", tv, [("h", 30, "REG")], ""), "Points"))
check("the grade filter reads the letter, and '—' is no grade",
      c.grade_letter("A- · +17% (25th vs C · 22 g)") == "A" and c.grade_letter("F+ · x") == "F"
      and c.grade_letter("—") is None and c.grade_letter("") is None)
dg = c.card_data(row, "pts", "Over", 21.5, 0.5, "+100", tv, [], "",
                 "A- · +17% (25th vs C · 22 g)", "19th")
hg = c.html(dg, "Points")
check("the card shows the matchup letter, its size / rank and Overall D",
      'lc-c-gl lc-good">A-</span>' in hg and "Def vs pos +17% (25th vs C · 22 g)" in hg
      and "Overall D 19th" in hg)
check("no grade: the card says so", "No matchup grade" in c.html(
    c.card_data(row, "pts", "Over", 21.5, 0.5, "+100", tv, []), "Points"))
page = (ROOT / "app" / "views" / "NBA_Props.py").read_text()
check("NBA Props opens on Cards with the table one tap away",
      'v1.segmented_control("View", ["Cards", "Table"], default="Cards"' in page
      and "_cards.html(_cards.card_data(" in page and "Full table — type your book's prices" in page)
check("the cards filter by game (the Game box), by grade for the side picked, and by count",
      'gsel == "All games" or r["game"] == gsel' in page
      and "_cards.grade_keep(_cards.grade_letter(nv.grade(r, stat, side)), _gsel)" in page
      and '"Top 30", "Top 60", "Everyone"' in page)

# 12-26 (Izzy's screenshot): the "TEAM vs OPP · ~min" line was replaced by
# a raw "<i>model 44%</i>" whenever the pill showed a chance
mrow = dict(pr, team="POR", opp="WAS", min=34.2)
hm = c.html(c.card_data(mrow, "pts", "Over", 21.5, 0.44, "+127", tv, [], ""), "Points")
hu = c.html(c.card_data(dict(row, team="POR", opp="WAS", min=34.2), "pts", "Over", 21.5,
                        0.55, "-122", tv, [], ""), "Points")
check("the card keeps its team / ~minutes line next to the DK fair pill",
      "POR vs WAS · ~34 min" in hm and "&lt;i&gt;" not in hm and "<i>model 44%</i>" in hm
      and "POR vs WAS · ~34 min" in hu and "&lt;i&gt;" not in hu)
chl = [("H2H", None, 0), ("L5", 0.8, 5), ("L10", 0.6, 10), ("L20", 1.0, 2), ("Season", 0.6, 30)]
check("hit-rate filter: rate and games both count; too few games is not a pass",
      c.passes_hit_filter(chl, "L5", 0.8) and not c.passes_hit_filter(chl, "L10", 0.7)
      and c.passes_hit_filter(chl, "Season", 0.6) and not c.passes_hit_filter(chl, "L20", 0.5)
      and not c.passes_hit_filter(chl, "H2H", 0.5) and c.passes_hit_filter(chl, "Any", 1.0)
      and not c.passes_hit_filter([], "L5", 0.5))
page = (ROOT / "app" / "views" / "NBA_Props.py").read_text()
check("NBA Props filters the cards by a hit-rate chip at the card line",
      'key="nbap_hr_win"' in page and "_cards.passes_hit_filter(" in page
      and "_cards.chips(nv.trend_values(r, stat), nv.h2h_values(r, stat), _ln0, side)" in page)

print(f"\n{len(fails)} failed" if fails else "\nall passed")
sys.exit(1 if fails else 0)
