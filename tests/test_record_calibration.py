"""
Our chances recalibrated on the DraftKings record (12-11) —
engines/record_calibration, fitted in book_props_grade, used by the Bet
Finder's "Our model" column at DraftKings' main line.

Measured 12-11: NBA main lines, our delivered over chance averaged 43.8%,
overs hit 48.5%, logistic slope 0.31; walk-forward Brier 0.25402 ->
0.24914 (DraftKings 0.24841), z 9.7. Alt ladders got WORSE, so only
two-sided main lines are fitted.

Plain script — exits non-zero on failure. Synthetic graded rows. No network.

Negative controls, confirmed red by exit code when written (rule 4):
  - alt-ladder rows ("*") fitted too -> "alt ladders are left out" fails
  - weights() handing out a fit that did not pass -> "only a fit that beat
    the raw chance is handed out" fails
  - (12-11 later) applied on a pulled projection -> "... never on a
    projection already pulled" fails
"""
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
from engines import record_calibration as rc  # noqa: E402

fails = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


check("no weights: the chance is left alone", rc.apply(0.3, None) == 0.3
      and rc.apply(None, {"a": 0, "b": 1}) is None)
check("a = 0, b = 1 is the identity", abs(rc.apply(0.3, {"a": 0.0, "b": 1.0}) - 0.3) < 1e-9)
check("b < 1 pulls a chance toward 50%", 0.3 < rc.apply(0.3, {"a": 0.0, "b": 0.3}) < 0.5)


def record(slope, nights=30, per=150, seed=3, stat="pts"):
    """site chance s; the truth is 0.5 + slope x (s - 0.5)."""
    rng = random.Random(seed)
    out = []
    for d in range(nights):
        for i in range(per):
            s = rng.uniform(0.2, 0.8)
            t = 0.5 + slope * (s - 0.5)
            out.append([f"2026-11-{d + 1:02d}", "e", str(i), stat, 20.5, round(s, 4), 0.5,
                        1 if rng.random() < t else 0])
    return out


over = rc.fit(record(0.3))["pts"]
check("overconfident chances: a slope well under 1, tested, used",
      over["b"] < 0.6 and over["test"]["verdict"] == "beats" and over["used"])
good = rc.fit(record(1.0, seed=5))["pts"]
check("well-calibrated chances: nothing to fix, not used",
      0.7 < good["b"] < 1.3 and not good["used"])
lad = record(0.3) + [r[:3] + ["pts*"] + r[4:] for r in record(1.0, seed=9)]
f2 = rc.fit(lad)
check("alt ladders are left out", "pts*" not in f2 and f2["pts"]["n"] == 30 * 150)
check("a night is scored only with nights before it (the first ones wait for data)",
      over["n_test"] < over["n"] and over["n_test"] >= over["n"] - 3 * 150)
check("since: nights before a model change are not learned from",
      rc.fit(record(0.3), since="2026-11-21")["pts"]["n"] == 10 * 150)
few = rc.fit(record(0.3, nights=3, per=120))["pts"]
check("too few lines: not used", not few["used"])
card = {"recal": {"nba": {"pts": dict(over), "reb": dict(good)}}}
check("only a fit that beat the raw chance is handed out",
      rc.weights(card, "nba", "pts") == {"a": over["a"], "b": over["b"]}
      and rc.weights(card, "nba", "reb") is None and rc.weights(None, "nba", "pts") is None)

grd = (ROOT / "book_props_grade.py").read_text()
bfv = (ROOT / "app" / "views" / "Bet_Finder.py").read_text()
check("the nightly fits it and ships it in the scorecard",
      "recal[lg] = rc.fit(rows, rc.SINCE.get(lg))" in grd and '"recal": recal' in grd)
check("the pulled flag travels with each Bet Finder row",
      '"_pulled": bool(r.get("line_pull"))' in bfv)
check("the Bet Finder's Our model uses it at DraftKings' main line, on the pre-anchor chance; "
      "a projection already pulled toward DK's line gets the fit made on the PULLED chance "
      "(12-23, recal_shown) — never the raw one",
      "_ch_model = ch" in bfv and "pulled=bool(r.get(\"_pulled\"))" in bfv
      and "shown=pulled" in bfv and "over = ch if side == \"Over\" else 1.0 - ch" in bfv)
src = (ROOT / "app" / "engines" / "record_calibration.py").read_text()
check("the measurement is written beside the code", "z 9.7" in src and "b = 0.04" in src)

print(f"\n{len(fails)} failed" if fails else "\nall passed")
sys.exit(1 if fails else 0)
