"""
"How reliable are these chances?" (12-23) — the panel on NBA Props and
NHL Model, built nightly (book_props_grade) from the graded record:
every prop line DraftKings priced both ways, the site's chance at that
line, DraftKings' fair chance, and what happened.

Izzy asked to be able to RELY on the numbers. A single game cannot be
relied on (a 25-point projection lands anywhere from about 20 to 30 on a
normal night), so reliability is measured the only way it can be: over
many props, does "60-70%" hit about 60-70%? The panel shows, by band,
how often the site's chance hit against how often DraftKings' did, the
overall score of each (Brier: lower is better), and how far a typical
projection missed — the record, not a claim.

BASIS. The chance graded is the one the PAGE SHOWED (after the NBA line
pull, graded rows' index 13, captured from 12-23) once MIN_SHOWN main
lines carry it; until then the pre-pull chance, and the panel says so.

Pure — no streamlit.
"""
from html import escape

BANDS = ((0.0, 0.3), (0.3, 0.4), (0.4, 0.5), (0.5, 0.6), (0.6, 0.7), (0.7, 1.0001))
MIN_SHOWN = 2000
MIN_BAND = 100
SHOWN = 13


def summary(rows):
    """{basis, n, since, until, brier_site, brier_dk, bands: [{lo, hi, n,
    said, hit, dk_n, dk_said, dk_hit}], miss: {stat: [n, ours, dk]},
    verdict} over two-sided MAIN lines, or {} when there are none."""
    main = [r for r in rows or [] if len(r) >= 8 and r[5] is not None and r[6] is not None
            and r[7] is not None and not str(r[3]).endswith("*")]
    if not main:
        return {}
    shown = [r for r in main if len(r) > SHOWN and r[SHOWN] is not None]
    use, col, basis = ((shown, SHOWN, "shown") if len(shown) >= MIN_SHOWN
                       else (main, 5, "pre_pull"))
    n = len(use)
    out = {"basis": basis, "n": n, "n_shown": len(shown),
           "since": min(str(r[0]) for r in use), "until": max(str(r[0]) for r in use),
           "brier_site": round(sum((float(r[col]) - r[7]) ** 2 for r in use) / n, 4),
           "brier_dk": round(sum((float(r[6]) - r[7]) ** 2 for r in use) / n, 4), "bands": []}
    for lo, hi in BANDS:
        s = [r for r in use if lo <= float(r[col]) < hi]
        d = [r for r in use if lo <= float(r[6]) < hi]
        out["bands"].append({
            "lo": lo, "hi": min(hi, 1.0), "n": len(s),
            "said": round(sum(float(r[col]) for r in s) / len(s), 3) if s else None,
            "hit": round(sum(r[7] for r in s) / len(s), 3) if s else None,
            "dk_n": len(d), "dk_said": round(sum(float(r[6]) for r in d) / len(d), 3) if d else None,
            "dk_hit": round(sum(r[7] for r in d) / len(d), 3) if d else None})
    miss = {}
    for r in use:
        if len(r) >= 13 and r[11] is not None and r[12] is not None and r[4] is not None:
            m = miss.setdefault(r[3], [0, 0.0, 0.0])
            m[0] += 1
            m[1] += abs(float(r[11]) - float(r[12]))
            m[2] += abs(float(r[4]) - float(r[12]))
    out["miss"] = {st: [m[0], round(m[1] / m[0], 2), round(m[2] / m[0], 2)]
                   for st, m in miss.items() if m[0] >= MIN_BAND}
    out["verdict"] = verdict(out)
    return out


def verdict(s):
    """'honest' (every well-filled band within 5 points of what it said),
    'overconfident' (the far bands hit closer to 50% than they said),
    'underconfident' (further from 50%), else 'mixed'."""
    gaps = [(b["said"], b["hit"]) for b in s.get("bands") or []
            if b["n"] >= MIN_BAND and b["said"] is not None]
    if not gaps:
        return "too few"
    if all(abs(sd - h) <= 0.05 for sd, h in gaps):
        return "honest"
    far = [(sd, h) for sd, h in gaps if abs(sd - 0.5) >= 0.1 and abs(sd - h) > 0.05]
    if far and all(abs(h - 0.5) < abs(sd - 0.5) for sd, h in far):
        return "overconfident"
    if far and all(abs(h - 0.5) > abs(sd - 0.5) for sd, h in far):
        return "underconfident"
    return "mixed"


VERDICT_TEXT = {
    "honest": "Honest — when it says a chance, it hits about that often.",
    "overconfident": "Runs too sure of itself — its strong calls hit closer to 50% than they "
                     "say. Lean on DraftKings' fair chance; treat ours as a tilt.",
    "underconfident": "Too modest — its strong calls hit even more often than they say.",
    "mixed": "Off in places — check the band you are betting in below.",
    "too few": "Not enough graded props yet."}

STAT_LABEL = {"pts": "Points", "reb": "Rebounds", "ast": "Assists", "tpm": "3-pointers",
              "pra": "Pts+Reb+Ast", "pr": "Pts+Reb", "pa": "Pts+Ast", "ra": "Reb+Ast",
              "sog": "Shots on goal", "g": "Goals", "a": "Assists", "pts_nhl": "Points",
              "sv": "Saves", "blk": "Blocks", "hits": "Hits"}


def _pct(x):
    return "—" if x is None else f"{100 * x:.0f}%"


def html(s, league):
    """The panel body for one league's summary."""
    e = escape
    if not s:
        return "<p>No graded props yet.</p>"
    basis = ("the chance this page showed (after the pull toward DraftKings' line)"
             if s["basis"] == "shown" else
             "the site's chance before the pull toward DraftKings' line (the shown chance is "
             f"being graded too — {s['n_shown']:,} so far; the panel switches to it at "
             f"{MIN_SHOWN:,})" if league == "nba" else "the site's chance")
    rows = "".join(
        f"<tr><td>{int(b['lo'] * 100)}–{int(b['hi'] * 100)}%</td>"
        f"<td>{b['n']:,}</td><td><b>{_pct(b['hit'])}</b></td>"
        f"<td>{b['dk_n']:,}</td><td>{_pct(b['dk_hit'])}</td></tr>"
        for b in s["bands"] if b["n"] or b["dk_n"])
    miss = "".join(
        f"<tr><td>{e(STAT_LABEL.get(st, st))}</td><td>±{m[1]:g}</td><td>±{m[2]:g}</td>"
        f"<td>{m[0]:,}</td></tr>"
        for st, m in sorted((s.get("miss") or {}).items(), key=lambda x: -x[1][0]))
    better = "DraftKings" if s["brier_dk"] < s["brier_site"] else "the site"
    return (f"<p><b>{e(VERDICT_TEXT.get(s['verdict'], ''))}</b></p>"
            f"<p style='font-size:.85rem'>{s['n']:,} props graded at DraftKings' lines, "
            f"{e(s['since'])} to {e(s['until'])}, using {e(basis)}.</p>"
            "<table class='lc-rel'><tr><th>It said</th><th>Props</th><th>Went over</th>"
            "<th>DK said this</th><th>DK went over</th></tr>" + rows + "</table>"
            f"<p style='font-size:.85rem'>Overall score (lower is better): site "
            f"{s['brier_site']}, DraftKings {s['brier_dk']} — {better} is sharper.</p>"
            + ("<table class='lc-rel'><tr><th>Stat</th><th>Our projection missed by</th>"
               "<th>DK's line missed by</th><th>Props</th></tr>" + miss + "</table>"
               if miss else "")
            + "<p style='font-size:.8rem;opacity:.8'>One game can't be relied on — a normal "
            "night swings by the 'missed by' amount. What you can rely on is how these chances "
            "come out over many bets.</p>")


def css(c):
    return (f"<style>.lc-rel{{border-collapse:collapse;margin:6px 0 10px;font-size:.85rem;}}"
            f".lc-rel th,.lc-rel td{{padding:4px 10px;border-bottom:1px solid {c['border']};"
            f"text-align:right;}}.lc-rel th:first-child,.lc-rel td:first-child{{text-align:left;}}"
            f".lc-rel th{{color:{c['text_muted']};font-weight:600;}}</style>")


def line(league, s):
    if not s:
        return f"  [verify] RELIABILITY {league}: no graded props"
    return (f"  [verify] RELIABILITY {league} ({s['basis']}, n {s['n']}): {s['verdict']}; "
            + "; ".join(f"{_pct(b['lo'])}-{_pct(b['hi'])} said {_pct(b['said'])} hit "
                        f"{_pct(b['hit'])} (n {b['n']})" for b in s["bands"] if b["n"]))


def load(roots):
    """data/props/reliability.json from the first root that has it."""
    import json
    from pathlib import Path
    for root in roots:
        try:
            return json.loads((Path(root) / "props" / "reliability.json").read_text())
        except Exception:  # noqa: BLE001
            continue
    return None
