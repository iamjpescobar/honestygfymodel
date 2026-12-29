"""
Relying on the numbers (12-23): (1) the chance the page SHOWS (NBA, after
the line pull) is captured and graded beside the raw one; (2) the nightly
fits a correction on that shown chance (recal_shown), which the Bet
Finder uses for pulled projections; (3) "How reliable are these chances?"
— engines/reliability, built nightly, on NBA Props and NHL Model.

Plain script — exits non-zero on failure. No network.

Negative controls, confirmed red by exit code when written (rule 4):
  - _shown_row never pulling -> "the captured shown chance is the PULLED
    one" fails
  - the panel never switching to the shown chance -> "with enough shown
    rows the panel grades what the page showed" fails
"""
import json
import random
import sys
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
sys.path.insert(0, str(ROOT))
from engines import book_grade as bg  # noqa: E402
from engines import book_props as bp  # noqa: E402
from engines import record_calibration as rc  # noqa: E402
from engines import reliability as rl  # noqa: E402

fails = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


# --- 1. capture the shown chance -------------------------------------------
model = {"sizes": {"pts": 12.0, "reb": 20.0, "ast": 20.0, "tpm": 20.0},
         "line_pull": {"pts": {"used": 0.9}}}
payload = {"model": model, "games": [{"event_id": "e1", "status": "scheduled",
           "home_props": [{"pid": "11", "mu": {"pts": 20.0, "reb": 5.0, "ast": 4.0, "tpm": 2.0}}],
           "away_props": []}]}
def item(pid, line, price):
    """One DraftKings feed item (the shape test_book_grade uses)."""
    return {"athlete": {"$ref": f"http://x/athletes/{pid}?a"}, "type": {"id": "1", "name": "Total Points"},
            "odds": {"american": {"value": price, "open": price}},
            "current": {"target": {"value": line}}, "lastUpdated": "T"}


snap = bp.merge_snapshot({}, {"e1": bp.parse([item("11", 26.5, "-110"), item("11", 26.5, "-110")])}, "T1")
bd = bp.board([snap])
look = bp.lookup(bd, "nba", "11", "pts")
cap = bg.capture("nba", payload, bd) if look else {}
pts = [x for x in (cap.get("e1") or []) if x[1] == "pts" and x[2] == 26.5]
check("the board fixture is readable by book_props", bool(look))
check("the captured shown chance is the PULLED one (20 -> ~25.9: over 26.5 far likelier)",
      bool(pts) and len(pts[0]) == 8 and pts[0][7] > pts[0][4] + 0.15)
nop = bg.capture("nba", dict(payload, model=dict(model, line_pull=None)), bd)
p0 = [x for x in (nop.get("e1") or []) if x[1] == "pts" and x[2] == 26.5]
check("no pull fitted -> shown equals the delivered chance", bool(p0) and p0[0][7] == p0[0][4])

# --- grading keeps it as the last column -------------------------------------
entry = dict(snap["e1"], ours=[["11", "pts", 26.5, 0.2, 0.21, None, 20.0, 0.48]])
g = bg.grade_event(entry, {"11": {"pts": 30}})
check("a graded row carries the shown chance last (index 13 once date / eid lead)",
      g and len(g[0]) == 12 and g[0][11] == 0.48 and len(["d", "e"] + g[0]) == 14)
old = bg.grade_event(dict(entry, ours=[["11", "pts", 26.5, 0.2, 0.21, None, 20.0]]),
                     {"11": {"pts": 30}})
check("older captures (no shown chance) grade with None there", old and old[0][11] is None)

# --- 2. the correction fitted on the shown chance ------------------------------
random.seed(3)
rows = []
for i in range(1500):
    d = f"2026-12-{1 + i // 100:02d}"
    p = random.uniform(0.25, 0.75)
    y = 1 if random.random() < 0.5 + 0.3 * (p - 0.5) else 0     # too far from 50%
    rows.append([d, "e", "p", "pts", 20.5, 0.5, 0.5, y, -110, -110, None, 20.0, 21.0, p])
fit = rc.fit(rows, None, col=rc.SHOWN)
check("recal on the shown column learns the overconfidence and passes its own test",
      fit["pts"]["used"] and fit["pts"]["b"] < 0.6)
check("the raw column (constant 0.5 here) fits nothing usable",
      not rc.fit(rows, None)["pts"]["used"])
card = {"recal_shown": {"nba": {"pts": dict(fit["pts"])}}, "recal": {}}
check("weights(shown=True) reads recal_shown; the raw lookup stays empty",
      rc.weights(card, "nba", "pts", shown=True) and rc.weights(card, "nba", "pts") is None)
grd = (ROOT / "book_props_grade.py").read_text()
check("the nightly fits recal_shown and writes the reliability file",
      "rc.fit(rows, None, col=rc.SHOWN)" in grd and '"recal_shown": recal_shown' in grd
      and "reliability.json" in grd)

# --- 3. the panel ---------------------------------------------------------------
def gr(n, shown=False, said=0.65, hit=0.55):
    out = []
    for i in range(n):
        r = ["2026-12-01", "e", "p", "pts", 20.5, said, 0.5, 1 if (i % 100) < hit * 100 else 0,
             -110, -110, None, 21.0, 22.0]
        r[7] = 1 if (i % 100) < round(hit * 100) else 0
        if shown:
            r.append(0.5)
        out.append(r)
    return out


s = rl.summary(gr(500))
check("bands: said 65%, went over 55% -> overconfident", s["verdict"] == "overconfident"
      and any(b["n"] == 500 and b["hit"] == 0.55 for b in s["bands"]))
check("honest when it hits what it says", rl.summary(gr(500, said=0.55))["verdict"] == "honest")
s2 = rl.summary(gr(rl.MIN_SHOWN, shown=True))
check("with enough shown rows the panel grades what the page showed",
      s2["basis"] == "shown" and s2["bands"][3]["n"] == rl.MIN_SHOWN)
check("below that it says it is still the pre-pull chance",
      rl.summary(gr(100, shown=True))["basis"] == "pre_pull")
check("alt-ladder rows (stat*) are left out", rl.summary([r[:3] + ["pts*"] + r[4:] for r in gr(50)]) == {})
h = rl.html(s, "nba")
check("panel names the verdict, the bands, DK beside it, and the typical miss",
      "too sure of itself" in h and "Went over" in h and "DK went over" in h
      and "missed by" in h and "±1" in h)
for v in ("NBA_Props", "NHL_Model"):
    src = (ROOT / "app" / "views" / f"{v}.py").read_text()
    check(f"{v} shows the panel from the nightly file",
          '_reliability_panel("' in src and "How reliable are these chances?" in src)
rf = json.loads((ROOT / "data" / "props" / "reliability.json").read_text())
# 12-27: the nightly rewrites this file — NBA went "honest" the night it switched to
# the chance the page showed (2,016 rows) — so check its shape, not one night's verdict
# 12-29: every word rl.verdict() can return — the 12-27 list missed "mixed"
# and the nightly went red the first night NBA came out mixed
VERDICTS = ("honest", "overconfident", "underconfident", "mixed", "too few")
check("VERDICTS is every word verdict() can return",
      set(re.findall(r'return "([a-z ]+)"', (ROOT / "app" / "engines" / "reliability.py")
                     .read_text())) <= set(VERDICTS))
check("the nightly file has a verdict and a basis for both leagues",
      all(rf["leagues"][lg].get("verdict") in VERDICTS
          and rf["leagues"][lg].get("basis") in ("shown", "pre_pull") for lg in ("nba", "nhl")))

if fails:
    print(f"\n{len(fails)} failed")
    sys.exit(1)
print("\nall ok")
