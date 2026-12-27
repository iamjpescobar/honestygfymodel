"""
NBA projections pulled toward DraftKings' line (12-11) — engines/line_pull,
fitted in nba_precompute (model["line_pull"]), applied in nba_view.load.
Plus the alt-line helper on NBA Props (engines/nba_alt_lines).

Izzy (12-11): "a player of elite caliber can be overpriced on our end".
Measured: actual / ours x1.083 at 25+ point lines, x0.956 under 10 — the
book's line knows stars' levels. Pulled projection beat ours walk-forward:
pts s 0.91 z 5.32, reb 0.83 z 3.72, ast 0.62 z 2.87, tpm 0.38 z 2.15.

Plain script — exits non-zero on failure. No network.

Negative controls, confirmed red by exit code when written (rule 4):
  - the pull applied to one-sided lines -> "a one-sided (ladder) line
    pulls nothing" fails
  - s fitted on the same night it is scored on -> "a night is pulled with
    the s from the nights before it" fails
  - the alt line rounded the wrong way -> "3.5 under a 24.2 projection is
    Over 20.5" fails
  - (12-26) a cheap price read as a good one / any price called "worth
    it" -> "a cheaper-than-usual alt price is a WARNING, never worth it"
    fails; the page keeping _al.verdict -> "NBA Props shows the alt-line
    helper ..." fails
"""
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
from engines import line_pull as lp  # noqa: E402
from engines import nba_alt_lines as al  # noqa: E402

fails = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


def record(pull, nights=20, per=150, seed=4):
    """truth = ours + pull x (line - ours) + noise; graded rows end
    [letter, ours, actual]."""
    rng = random.Random(seed)
    out = []
    for d in range(nights):
        for i in range(per):
            ours = rng.uniform(8, 30)
            ln = ours + rng.gauss(0, 3)
            act = ours + pull * (ln - ours) + rng.gauss(0, 4)
            out.append([f"2026-11-{d + 1:02d}", f"e{d}", str(i), "pts", round(ln * 2) / 2,
                        0.5, 0.5, 1, -110, -110, "C", round(ours, 2), round(act, 1)])
    return out


f = lp.fit(record(0.9), ("pts",), since=None)["pts"]
check("the book knows more: s near the truth, tested, used",
      0.75 < f["s"] < 1.0 and f["test"]["verdict"] == "beats" and f["used"] is not None)
f0 = lp.fit(record(0.0, seed=6), ("pts",), since=None)["pts"]
check("the book knows nothing extra: s near 0, not used", f0["s"] < 0.15 and f0["used"] is None)
wf = [["2026-11-01", "a", str(i), "pts", 20.0, .5, .5, 1, -110, -110, "C", 10.0, 20.0]
      for i in range(50)]
wf += [["2026-11-02", "b", str(i), "pts", 20.0, .5, .5, 1, -110, -110, "C", 10.0, 10.0]
       for i in range(400)]
w = lp.fit(wf, ("pts",), since=None)["pts"]
check("a night is pulled with the s from the nights before it",
      w["n_test"] == 400 and w["test"]["verdict"] == "fails" and w["test"]["diff"] < -50)

fitted = {"pts": {"used": 0.9}, "reb": {"used": None}}
rows = [{"pid": "1", "mu": {"pts": 20.0, "reb": 5.0, "ast": 4.0, "tpm": 1.0}},
        {"pid": "2", "mu": {"pts": 10.0, "reb": 5.0, "ast": 4.0, "tpm": 1.0}}]
book = {("1", "pts"): {"line": 26.5, "over": -110, "under": -110},
        ("1", "reb"): {"line": 8.5, "over": -110, "under": -110},
        ("2", "pts"): {"line": 15.5, "over": -150, "under": None}}
n = lp.apply_rows(rows, lambda pid, st: book.get((pid, st)), fitted,
                  {"pra": ("pts", "reb", "ast")})
r1, r2 = rows
check("a star's projection moves most of the way to the book's line",
      abs(r1["mu"]["pts"] - (20 + 0.9 * 6.5)) < 1e-6 and r1["line_pull"]["pts"]["raw"] == 20.0)
check("a stat without a tested pull stays put", r1["mu"]["reb"] == 5.0)
check("the pull keeps DK's two prices for the card's fair chance",
      r1["line_pull"]["pts"]["over"] == -110 and r1["line_pull"]["pts"]["under"] == -110)
check("combos follow their parts", abs(r1["mu"]["pra"] - (r1["mu"]["pts"] + 5 + 4)) < 1e-6)
check("the row says why", "pulled toward DraftKings' line" in r1["why"])
check("a one-sided (ladder) line pulls nothing", r2["mu"]["pts"] == 10.0
      and "line_pull" not in r2 and n == 1)
check("no tested pull at all: nothing moves",
      lp.apply_rows([{"pid": "1", "mu": {"pts": 20.0}}], lambda p, s: book.get((p, s)),
                    {"pts": {"used": None}}) == 0)

check("3.5 under a 24.2 projection is Over 20.5", al.alt_line(24.2, 3.5) == 20.5)
check("never below 0.5", al.alt_line(1.2, 3.5) == 0.5)
check("a 71% leg at -300 is too expensive, at -200 worth it",
      al.verdict(0.71, -300)[0] == "Too expensive" and al.verdict(0.71, -200)[0] == "Worth it")
check("no price: no verdict", al.verdict(0.7, None) == (None, None))
# 12-26: prices that beat the record's fair price LOST on unseen nights
check("a cheaper-than-usual alt price is a WARNING, never worth it",
      al.read(0.71, -200)[0] == "cheap" and al.read(0.71, -300)[0] == "usual"
      and al.read(0.71, -240)[0] == "usual" and al.read(0.71, -230)[0] == "usual" and al.read(0.71, -220)[0] == "cheap"
      and al.read(0.71, None) == (None, None) and al.read(None, -200) == (None, None)
      and {al.read(0.71, x)[0] for x in (-150, -400, 120)} <= {"cheap", "usual"})
g = [["2026-11-01", "e", str(i), "pts", 20.5, .5, .5, 1, -110, -110, "C", 20.0, a]
     for i, a in enumerate([18, 15, 25, 30])]
check("the record counts clears of the alt line", al.record(g, "pts", 3.5, None) == (0.75, 4))

from engines import nba_view as nv  # noqa: E402
check("NBA Props shows DraftKings' line where the projection was pulled, else a dash",
      nv.dk_line(r1, "pts") == "26.5" and nv.dk_line(r2, "pts") == "—"
      and nv.dk_line(r1, "reb") == "—")
src = (ROOT / "nba_precompute.py").read_text()
view = (ROOT / "app" / "engines" / "nba_view.py").read_text()
page = (ROOT / "app" / "views" / "NBA_Props.py").read_text()
check("the nightly fits it; every NBA page's loader applies it before the late-news bump",
      'model["line_pull"] = lp.fit(' in src
      and view.index("pull_rows(games, model)") < view.index("_nc.late_out_bump("))
check("NBA Props shows the alt-line helper and the DK line column",
      "_al.alt_line(" in page and "_al.read(hit," in page and "_al.verdict(" not in page
      and "Cheaper than usual" in page and '"DK line": nv.dk_line(r, stat)' in page)

print(f"\n{len(fails)} failed" if fails else "\nall passed")
sys.exit(1 if fails else 0)
