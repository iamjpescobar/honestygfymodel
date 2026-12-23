"""
Our chances recalibrated on the DraftKings record (12-11) — learned and
tested nightly in book_props_grade, shipped in the scorecard ("recal"),
used by the Bet Finder's "Our model" column at DraftKings' main line.

Measured 12-11 on the graded record (book_grade rows from 10-27, the
NBA team-minutes fix): our delivered NBA over chance on DraftKings' main
lines averaged 43.8% while overs hit 48.5%, and a logistic fit gave it a
SLOPE of 0.31 — our chances ran about three times too far from 50%, and
toward the under. Walk-forward (each night scored with weights fitted on
the nights before it), per stat:

  NBA main lines  n 20,009   Brier raw 0.25402 -> recalibrated 0.24914
                              (DraftKings 0.24841); beats raw z 9.7
  NBA alt ladders n  3,148   0.21446 -> 0.21669 — WORSE (z -2.4): not used
  NHL main lines  n 13,424   0.23519 -> 0.23473, z 1.9: thin — not used yet

Points came out at b = 0.04: at DraftKings' main line our points chance
carries almost nothing beyond a coin flip — the book has already priced
what we know. So this is fitted on two-sided MAIN lines only and applied
only where it was measured: the Bet Finder's "Our model" column at
DraftKings' main line (bet_finder views, _rc_side). It is NOT applied on
the research pages, which price his usual line (last-10 average), a
different context that was tested on last season's games — a DraftKings
line already holds the book's information, his usual line does not. The
Bet Finder keeps pricing markets that have not beaten DraftKings at
DraftKings' fair chance; this makes the number shown beside it honest.

  p' = 1 / (1 + exp(-(a + b * logit(p))))

`used` only when the walk-forward test beats the raw chance (z >= 2) on at
least MIN_TEST lines. The capture of our chances (book_grade.capture) stays
on the raw delivered chance, so the record never grades its own correction.

Pure — numpy only.
"""
import math

import numpy as np

MIN_TRAIN = 200        # lines a stat needs before a night is scored
MIN_TEST = 300         # scored lines before a fit can be used
Z_USE = 2.0
SINCE = {"nba": "2026-10-27"}


def logit(p):
    p = min(max(float(p), 1e-3), 1 - 1e-3)
    return math.log(p / (1 - p))


def apply(p, w):
    """The recalibrated chance, or p unchanged when w is missing."""
    if p is None or not w or w.get("a") is None or w.get("b") is None:
        return p
    return 1.0 / (1.0 + math.exp(-(w["a"] + w["b"] * logit(p))))


def _fit(rows):
    """(a, b) by Newton on [(p, y)] — a logistic on logit(p)."""
    X = np.array([[1.0, logit(p)] for p, _y in rows])
    y = np.array([float(v) for _p, v in rows])
    w = np.zeros(2)
    for _ in range(30):
        q = 1.0 / (1.0 + np.exp(-(X @ w)))
        h = X.T @ (X * (q * (1 - q))[:, None]) + 1e-6 * np.eye(2)
        step = np.linalg.solve(h, X.T @ (y - q))
        w += step
        if float(np.abs(step).max()) < 1e-8:
            break
    return float(w[0]), float(w[1])


# 12-23: graded rows carry the chance the page SHOWED (after the line pull)
# at index 13 — fit(col=SHOWN) learns the correction for that number
SHOWN = 13


def fit(graded, since=None, col=5):
    """{stat: {"a", "b", "n", "n_test", "test": {"diff", "z", "verdict"},
    "used"}} from graded rows [date, eid, pid, stat, line, ours, book, y,
    ..., shown] — two-sided MAIN lines only (no "*"), from `since` on.
    col: 5 = the delivered chance (raw projection), SHOWN = what the page
    showed after the line pull."""
    by = {}
    for r in graded or []:
        if (len(r) <= col or r[col] is None or len(r) < 8 or r[7] is None
                or str(r[3]).endswith("*")):
            continue
        if since and str(r[0]) < since:
            continue
        by.setdefault(r[3], []).append((str(r[0]), float(r[col]), int(r[7])))
    out = {}
    for st, rows in sorted(by.items()):
        rows.sort()
        dates = sorted({d for d, _p, _y in rows})
        diffs = []
        for d in dates:
            train = [(p, y) for dd, p, y in rows if dd < d]
            if len(train) < MIN_TRAIN:
                continue
            w = dict(zip(("a", "b"), _fit(train)))
            for dd, p, y in rows:
                if dd == d:
                    diffs.append((p - y) ** 2 - (apply(p, w) - y) ** 2)
        a, b = _fit([(p, y) for _d, p, y in rows]) if len(rows) >= MIN_TRAIN else (None, None)
        test = None
        if len(diffs) >= 2:
            m = sum(diffs) / len(diffs)
            sd = (sum((x - m) ** 2 for x in diffs) / (len(diffs) - 1)) ** 0.5
            z = m / (sd / len(diffs) ** 0.5) if sd > 0 else 0.0
            test = {"diff": round(m, 6), "z": round(z, 2),
                    "verdict": "beats" if z >= Z_USE else ("fails" if z <= -Z_USE else "thin")}
        used = (a is not None and test is not None and test["verdict"] == "beats"
                and len(diffs) >= MIN_TEST)
        out[st] = {"a": None if a is None else round(a, 4), "b": None if b is None else round(b, 4),
                   "n": len(rows), "n_test": len(diffs), "test": test, "used": bool(used)}
    return out


def weights(card, league, stat, shown=False):
    """The used weights for one league / stat from the scorecard, or None.
    shown=True: the correction for the PULLED chance ("recal_shown")."""
    x = (((card or {}).get("recal_shown" if shown else "recal") or {}).get(league)
         or {}).get(stat) or {}
    return {"a": x["a"], "b": x["b"]} if x.get("used") else None


def line(league, fitted):
    return (f"  [verify] RECALIBRATED CHANCES {league}: " + "; ".join(
        f"{k} a={x['a']} b={x['b']} (test z={(x['test'] or {}).get('z')}, n={x['n_test']}) -> "
        f"{'USED' if x['used'] else 'not used'}" for k, x in fitted.items()))
