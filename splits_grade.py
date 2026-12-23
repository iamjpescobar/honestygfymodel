"""
Attach final scores to the betting-splits archive and grade the systems
(12-23). Runs in the daytime Slate Picks job BEFORE splits_log.py, so the
morning run grades last night's games and the commit + deploy that already
happen carry the result to Home (data/splits/grade.json).

For each archived game whose start has passed and has no result yet, the
ESPN scoreboard for that date (engines/espn_feed.fetch_scoreboard — the
nightly's own source) is read once per league-date; a FINAL that matches
both teams (engines/splits.match, by nickname) writes
entry["result"] = {"away": score, "home": score}. Scores never change
once final, so a graded game is never re-fetched.

Always exits 0: it rides in the pick job and must never cost the picks. A
failed fetch leaves the game ungraded for the next run.
"""
import json
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "app"))
from engines import splits_grade as sg  # noqa: E402

ET = ZoneInfo("America/New_York")
OUT = ROOT / "data" / "splits"
LEAGUES = ("nba", "nhl", "nfl")


def events_of(payload):
    """ESPN scoreboard payload -> [{'away','home','away_abbr','home_abbr',
    'away_score','home_score','final'}]."""
    from engines import espn_feed as ef
    out = []
    for ev in (payload or {}).get("events") or []:
        _comp, away, home = ef.event_sides(ev)
        if not away:
            continue
        status, completed, _d = ef.status_of(ev)
        t = lambda c, k: ((c.get("team") or {}).get(k))  # noqa: E731
        out.append({"away": t(away, "displayName"), "home": t(home, "displayName"),
                    "away_abbr": t(away, "abbreviation"), "home_abbr": t(home, "abbreviation"),
                    "away_score": away.get("score"), "home_score": home.get("score"),
                    "final": bool(completed) and status == "final"})
    return out


def attach_results(arcs, now, fetch):
    """Fill entry['result'] in place; returns how many were graded.
    fetch(league, yyyymmdd) -> [event dicts] (see events_of)."""
    cache, graded = {}, 0
    for lg, arc in arcs.items():
        for e in arc.values():
            if e.get("result"):
                continue
            st = sg.start_time(e)
            if st is None or st >= now.replace(tzinfo=None):
                continue
            day = st.strftime("%Y%m%d")
            if (lg, day) not in cache:
                try:
                    cache[(lg, day)] = fetch(lg, day)
                except Exception as ex:  # noqa: BLE001
                    print(f"  {lg} {day}: scoreboard failed ({ex!r}) — next run")
                    cache[(lg, day)] = None
            sc = sg.final_from(e, cache[(lg, day)])
            if sc:
                e["result"] = {"away": sc[0], "home": sc[1]}
                graded += 1
    return graded


def main(fetch=None, now=None):
    if fetch is None:
        from engines import espn_feed as ef

        def fetch(lg, day):
            payload, _src = ef.fetch_scoreboard(lg, day)
            return events_of(payload)
    now = now or datetime.now(ET)
    arcs = {}
    for lg in LEAGUES:
        p = OUT / "archive" / f"{lg}.json"
        try:
            arcs[lg] = json.loads(p.read_text())
        except Exception:  # noqa: BLE001
            arcs[lg] = {}
    n = attach_results(arcs, now, fetch)
    for lg, arc in arcs.items():
        if arc:
            (OUT / "archive" / f"{lg}.json").write_text(
                json.dumps(arc, separators=(",", ":"), sort_keys=True))
    rep = sg.report(arcs)
    (OUT / "grade.json").write_text(json.dumps(
        {"graded_at_et": now.strftime("%Y-%m-%dT%H:%M"), "min_n": sg.MIN_N,
         "labels": sg.LABEL, "report": rep}, indent=1))
    allr = rep.get("all", {})
    print(f"  splits: {n} games graded this run; " + "; ".join(
        f"{s} {v['w']}-{v['l']} {v['units']:+.1f}u n={v['n']} ({v['verdict']})"
        for s, v in allr.items()))
    return 0


if __name__ == "__main__":
    try:
        main()
    except Exception as ex:  # noqa: BLE001
        print(f"::warning::splits_grade failed: {ex!r} — the picks are unaffected")
    sys.exit(0)
