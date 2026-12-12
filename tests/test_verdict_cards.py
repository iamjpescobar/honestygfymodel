"""
Bet Finder verdict cards (12-12) — engines/verdict_cards.

Plain script — exits non-zero on failure. No network.

Negative controls, confirmed red by exit code when written (rule 4):
  - the bar always painted "ahead" -> "a price that needs more than our
    chance is not painted ahead" fails
  - SKIP shown as the tier's dash -> "a no-value price says SKIP" fails
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
from engines import verdict_cards as vc  # noqa: E402

fails = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


TS = {"strong": ("STRONG", "#0f0", "#010"), "value": ("VALUE", "#fc0", "#320"),
      "thin": ("THIN", "#999", None), "check": ("CHECK", "#f90", "#310"),
      "none": ("—", "#666", None)}
bet = {"name": "Jalen Brunson (NYK)", "tier": "strong", "side": "Over", "line": 24.5,
       "price": -110, "worth": -150, "edge": 0.076, "chance": 0.60, "break_even": 0.524,
       "grade": "A · +6% (28th vs PG)", "book": 0.55, "stake": 12.5, "basis": "dk_fair"}
h = vc.card_html(bet, "Points", TS)
check("the call, the bet, your price, worth-it and the edge are on the card",
      "STRONG" in h and "Over 24.5 Points" in h and "-110" in h and "-150" in h
      and "+7.6 pts" in h)
check("bar: fill = our chance, marker = what the price needs", vc.bar(0.60, 0.524) == (60.0, 52.4))
check("bar clamps and refuses missing numbers",
      vc.bar(1.3, -0.1) == (100.0, 0.0) and vc.bar(None, 0.5) is None)
check("a price our chance clears is painted ahead", "vc-fill vc-ahead" in h)
skip = dict(bet, tier="none", price=-300, chance=0.60, break_even=0.75, edge=-0.15)
hs = vc.card_html(skip, "Points", TS)
check("a price that needs more than our chance is not painted ahead",
      "vc-ahead" not in hs and 'class="vc-fill"' in hs)
check("a no-value price says SKIP", ">SKIP<" in hs)
check("footer carries matchup, book, stake and the DK-fair basis",
      "Def vs pos A" in h and "Book says 55.0%" in h and "Stake $12.50" in h
      and "DraftKings&#x27; fair chance" in h)
check("guard note shows when the guard changed the call",
      "book disagrees" in vc.card_html(dict(bet, tier="check", guard="book disagrees by 12 pts"),
                                       "Points", TS))
check("names are escaped", "&lt;script&gt;" in vc.card_html(dict(bet, name="<script>"), "Points", TS))
gl = vc.card_html(dict(bet, name="NYK -3.5", side=None, line=None, line_label="Game line"),
                  "Game line", TS)
check("game lines read as the bet's own name, no stray line number",
      "NYK -3.5" in gl and ">Game line<" in gl and "None" not in gl)

src = (ROOT / "app" / "views" / "Bet_Finder.py").read_text()
check("Bet Finder draws the cards for players and game lines, table kept below",
      src.count("_vc.html(") == 2 and src.count('st.expander("Full numbers table")') == 2)

if fails:
    print(f"\n{len(fails)} failed")
    sys.exit(1)
print("\nall ok")
