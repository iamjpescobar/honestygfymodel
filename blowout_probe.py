"""01-01: do big spreads (blowout risk) cost starters minutes and alt lines?

Izzy (01-01): "blowouts was the main reason why i lost today ... the
numbers feel too default". The NBA model leaves the spread out of a
player's projection (engines/nba_model: "rest / back-to-backs, the coach's
rotation tonight" are named as not in it), and the points projection is
pulled most of the way to DraftKings' line (engines/line_pull), which
prices some of this already. This measures what is left.

Needs data/market_lines/nba_2025-26.json (Actions -> "Market history" ->
Run workflow, sports: nba) and data/nba/prior_season.json (in the repo).

For every player-game of 2025-26 with 10+ earlier games that season:
  his average so far (minutes, pts, reb, ast, PRA, P+R, R+A), his team's
  PRE-GAME spread (ESPN's recorded line; negative = favored), and what he
  did. Starters = 28+ average minutes. By |spread| bucket and favorite /
  underdog:
    - minutes vs his average
    - each stat vs his average
    - how often he cleared his average minus the alt cushion Izzy plays
      (3.5 for pts / PRA / P+R, 1.5 for reb / ast / R+A) — the alt-line hit
      rate — against the same rate in close games (|spread| < 5).
Also split by the FINAL margin (20+), to show the mechanism.

Prints only; writes nothing. Run: python -B blowout_probe.py
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LINES = ROOT / "data" / "market_lines" / "nba_2025-26.json"
PRIOR = ROOT / "data" / "nba" / "prior_season.json"

IDX = {"min": 3, "pts": 4, "reb": 5, "ast": 6}
COMBOS = {"pra": ("pts", "reb", "ast"), "pr": ("pts", "reb"), "ra": ("reb", "ast")}
CUSHION = {"pts": 3.5, "pra": 3.5, "pr": 3.5, "reb": 1.5, "ast": 1.5, "ra": 1.5}
BUCKETS = ((0, 5, "close <5"), (5, 9, "5-8.5"), (9, 12, "9-11.5"), (12, 99, "12+"))
MIN_PRIOR, STARTER_MIN = 10, 28.0


def _val(g, st):
    if st in COMBOS:
        parts = [g[IDX[s]] for s in COMBOS[st]]
        return None if any(v is None for v in parts) else sum(parts)
    return g[IDX[st]]


def team_spreads(lines, finals):
    """{(date, team_id): (pre-game spread for that team, final margin for that team)}"""
    out = {}
    for f in finals:
        key = f"{f['date']}|{f['home']}|{f['away']}"
        rec = (lines.get("lines") or {}).get(key)
        sp = ((rec or {}).get("odds") or {}).get("spread")
        if sp is None:
            continue
        margin = (f.get("hs") or 0) - (f.get("as") or 0)
        out[(f["date"], str(f["home"]))] = (float(sp), margin)
        out[(f["date"], str(f["away"]))] = (-float(sp), -margin)
    return out


def rows(prior, spreads):
    out = []
    for pid, p in (prior.get("players") or {}).items():
        games = sorted(p.get("games") or [], key=lambda g: g[0])
        for i, g in enumerate(games):
            if i < MIN_PRIOR or g[IDX["min"]] in (None, 0):
                continue
            s = spreads.get((g[0], str(g[1])))
            if not s:
                continue
            prev = [x for x in games[:i] if x[IDX["min"]]]
            if len(prev) < MIN_PRIOR:
                continue
            avg = {}
            for st in list(IDX) + list(COMBOS):
                vals = [_val(x, st) for x in prev]
                vals = [v for v in vals if v is not None]
                avg[st] = sum(vals) / len(vals) if vals else None
            out.append({"pid": pid, "date": g[0], "spread": s[0], "margin": s[1],
                        "avg": avg, "now": {st: _val(g, st) for st in list(IDX) + list(COMBOS)}})
    return out


def _bucket(sp):
    a = abs(sp)
    for lo, hi, lab in BUCKETS:
        if lo <= a < hi:
            return lab
    return None


def summarize(R, label):
    print(f"\n== {label}: {len(R)} starter-games")
    base = {}
    for st in CUSHION:
        close = [r for r in R if abs(r["spread"]) < 5 and r["avg"][st] is not None
                 and r["now"][st] is not None]
        base[st] = (sum(r["now"][st] > r["avg"][st] - CUSHION[st] for r in close) / len(close)
                    if close else None)
    for side in ("favored", "underdog"):
        for lo, hi, lab in BUCKETS:
            B = [r for r in R if _bucket(r["spread"]) == lab
                 and ((r["spread"] < 0) if side == "favored" else (r["spread"] > 0))]
            if len(B) < 60:
                print(f"  {side:8s} {lab:8s} n={len(B):4d} (too few)")
                continue
            dm = sum(r["now"]["min"] - r["avg"]["min"] for r in B) / len(B)
            parts = []
            for st in CUSHION:
                ok = [r for r in B if r["avg"][st] is not None and r["now"][st] is not None]
                hit = sum(r["now"][st] > r["avg"][st] - CUSHION[st] for r in ok) / len(ok)
                d = sum(r["now"][st] - r["avg"][st] for r in ok) / len(ok)
                parts.append(f"{st} {d:+.1f} alt {100 * hit:.0f}% ({100 * (hit - base[st]):+.0f})")
            print(f"  {side:8s} {lab:8s} n={len(B):4d} min {dm:+.1f} | " + " | ".join(parts))
    bl = [r for r in R if abs(r["margin"]) >= 20]
    if bl:
        dm = sum(r["now"]["min"] - r["avg"]["min"] for r in bl) / len(bl)
        print(f"  FINAL margin 20+ (known only after): n={len(bl)} minutes {dm:+.1f} vs his average")


def main():
    if not LINES.exists():
        print(f"missing {LINES.relative_to(ROOT)} — run Actions -> Market history with sports: nba")
        return 1
    lines = json.loads(LINES.read_text())
    prior = json.loads(PRIOR.read_text())
    spreads = team_spreads(lines, prior.get("finals") or [])
    print(f"games with a pre-game spread: {len(spreads) // 2} of {len(prior.get('finals') or [])}")
    R = rows(prior, spreads)
    starters = [r for r in R if (r["avg"]["min"] or 0) >= STARTER_MIN]
    bench = [r for r in R if 18 <= (r["avg"]["min"] or 0) < STARTER_MIN]
    summarize(starters, "STARTERS (28+ min)")
    summarize(bench, "ROTATION (18-28 min)")
    # both halves of the season, for steadiness
    mid = sorted(r["date"] for r in starters)[len(starters) // 2] if starters else ""
    summarize([r for r in starters if r["date"] < mid], f"STARTERS, first half (to {mid})")
    summarize([r for r in starters if r["date"] >= mid], "STARTERS, second half")
    return 0


if __name__ == "__main__":
    sys.exit(main())
