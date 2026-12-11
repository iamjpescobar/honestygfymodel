"""
NBA projections pulled toward DraftKings' line (12-11) — learned and
tested nightly in nba_precompute (model["line_pull"]), applied in
nba_view.load to every NBA page's rows where DraftKings has a two-sided
main line tonight.

Izzy (12-11): "sometimes a player of elite caliber can be overpriced on
our end". Measured on the graded record (from 10-27): grouped by
DraftKings' line, actual / our projection ran x1.083 for 25+ point lines,
x1.079 for 10+ rebounds, x1.091 for 35+ PRA, and x0.956 under 10 points —
the projection pulls every player too far toward the middle. Scaling by
OUR projection's size does not fix it (fitted power ~1.0, test not
better): the information is in the book's line, which already knows a
star is a star. So:

  mu' = mu + s x (DraftKings' line - mu)

with s fitted per stat (least squares on (actual - mu) against (line -
mu)), walk-forward by night: each night's projections pulled with the s
from the nights before it, squared error against the box score, paired
with the unpulled projection. Measured 12-11:

  pts  s 0.91  pulled beats ours z 5.32  (vs the line alone z 0.13)
  reb  s 0.83  z 3.72   (vs line 0.95)
  ast  s 0.62  z 2.87   (vs line 1.76)
  tpm  s 0.38  z 2.15   (vs line 3.75 — the blend beats the line too)
  chances at the line (nm.over on the pulled mean): points Brier 0.2556
  served -> 0.2514 pulled (DraftKings 0.2497); rebounds 0.2542 -> 0.2499

NHL is not pulled: its lines sit at 0.5 / 1.5 (not a mean), and our NHL
projections beat them as means (z 6-8).

`used` only when the test beats (z >= 2) on MIN_TEST+ lines. Base stats
only; combos are re-summed by the caller. The nightly's capture of our
chances (book_grade.capture) reads the UNPULLED projection, so the record
keeps grading the model itself and s stays learnable. This does not make
the site beat DraftKings — markets that have not beaten it are still
priced at DraftKings' fair chance on the Bet Finder.

Pure — no streamlit, no requests.
"""
from engines import model_math as mm

STATS = ("pts", "reb", "ast", "tpm")
SINCE = "2026-10-27"
MIN_TEST = 300


def _rows(graded, stat, since=None):
    """[(date, ours, actual, line)] once per player-game, two-sided main lines."""
    seen, out = set(), []
    for r in graded or []:
        if len(r) < 13 or r[3] != stat or r[11] is None or r[12] is None or r[4] is None:
            continue
        if since and str(r[0]) < since:
            continue
        k = (r[1], r[2])
        if k in seen:
            continue
        seen.add(k)
        out.append((str(r[0]), float(r[11]), float(r[12]), float(r[4])))
    out.sort()
    return out


def share(rows):
    """s in [0, 1]: how far toward the line the projection should move."""
    num = sum((a - o) * (ln - o) for _d, o, a, ln in rows)
    den = sum((ln - o) ** 2 for _d, o, _a, ln in rows)
    return max(0.0, min(1.0, num / den)) if den > 0 else 0.0


def fit(graded, stats=STATS, since=SINCE):
    """{stat: {"s", "n", "n_test", "test", "used": s or None}}."""
    out = {}
    for st in stats:
        rows = _rows(graded, st, since)
        dates = sorted({d for d, _o, _a, _l in rows})
        pulled, raw = [], []
        for d in dates[1:]:
            s = share([x for x in rows if x[0] < d])
            for _d, o, a, ln in (x for x in rows if x[0] == d):
                pulled.append((a - (o + s * (ln - o))) ** 2)
                raw.append((a - o) ** 2)
        v = mm.paired_verdict(pulled, raw) if len(pulled) >= 2 else {"verdict": None}
        s_all = share(rows)
        ok = v.get("verdict") == "beats" and len(pulled) >= MIN_TEST
        out[st] = {"s": round(s_all, 3), "n": len(rows), "n_test": len(pulled), "test": v,
                   "used": round(s_all, 3) if ok else None}
    return out


def line(fitted):
    return ("  [verify] PULL TO DRAFTKINGS LINE NBA: " + "; ".join(
        f"{st} s={x['s']} on {x['n']} lines (test {x['test'].get('verdict')} "
        f"z={x['test'].get('z')}, n={x['n_test']}) -> "
        + ("USED" if x["used"] is not None else "not used") for st, x in fitted.items()))


def apply_rows(rows, lookup, fitted, combos=None):
    """Pull each row's base stats toward DraftKings' two-sided main line
    where one is posted (lookup(pid, stat) -> book_props.lookup dict).
    Writes r["line_pull"] = {stat: {"raw", "line"}}, re-sums combos, adds
    one why note. Returns how many player-stats moved."""
    used = {st: x["used"] for st, x in (fitted or {}).items() if x.get("used") is not None}
    if not used:
        return 0
    moved = 0
    for r in rows or []:
        mu = r.get("mu") or {}
        done = {}
        for st, s in used.items():
            bk = lookup(r.get("pid"), st)
            if (not bk or bk.get("line") is None or bk.get("over") is None
                    or bk.get("under") is None or mu.get(st) is None):
                continue
            raw = mu[st]
            mu[st] = round(raw + s * (float(bk["line"]) - raw), 3)
            done[st] = {"raw": round(raw, 2), "line": float(bk["line"]),
                        "over": bk.get("over"), "under": bk.get("under")}
        if not done:
            continue
        moved += len(done)
        for c, parts in (combos or {}).items():
            if all(mu.get(x) is not None for x in parts):
                mu[c] = round(sum(mu[x] for x in parts), 3)
        r["line_pull"] = done
        note = ("projection pulled toward DraftKings' line (it has known stars' levels better): "
                + ", ".join(f"{st} {d['raw']:g}→{mu[st]:g}" for st, d in done.items()))
        r["why"] = (r.get("why") + " · " if r.get("why") else "") + note
    return moved
