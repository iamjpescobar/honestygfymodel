"""
Parlay of the Day — log and grade (12-27). Runs in the Slate Picks job
(.github/workflows/slate-picks.yml, 5 runs a day, each committed and
deployed), so the page reads a file and makes no network calls.

Each run, per league (nba, nhl):
  1) GRADE every logged day before today whose games are graded in
     data/props/graded/<league>.json (book_props_grade.py, the nightly).
     A leg with no box-score number once its game is graded is void —
     DraftKings voids a leg whose player doesn't play.
  2) LOG today's tickets (engines/parlay_day.build) from tonight's slate
     (app/data/<league>/games.json, the nightly archive this job fetches)
     and DraftKings' latest saved prices (data/props/<league>/). Rebuilt
     each run UNTIL the day's first game starts, then frozen: the record
     is the ticket as it stood before anything was decided.

Writes data/parlay/log.json:
  {date: {league: {"at", "first_start", "tickets": {"14": legs, "5": legs},
                   "graded": {"14": {"result", "units", "legs"}, ...}}}}
Kept 120 days. Exit code is always 0: it rides in the pick job.
"""
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "app"))
from engines import book_props as bp  # noqa: E402
from engines import parlay_day as pdy  # noqa: E402

ET = ZoneInfo("America/New_York")
OUT = ROOT / "data" / "parlay" / "log.json"
PAYLOADS = ROOT / "app" / "data"
GRADED = ROOT / "data" / "props" / "graded"
LEAGUES = ("nba", "nhl")
KEEP_DAYS = 120
GIVE_UP_DAYS = 3      # grade with voids after this, even if a game never got graded


def _graded(league):
    """(actual(eid, pid, stat), set of graded event ids)."""
    try:
        rows = json.loads((GRADED / f"{league}.json").read_text())
    except Exception:  # noqa: BLE001
        return (lambda *_: None), set()
    act, eids = {}, set()
    for r in rows:
        if len(r) >= 13 and r[12] is not None:
            act[(str(r[1]), str(r[2]), str(r[3]).rstrip("*"))] = float(r[12])
            eids.add(str(r[1]))
    return (lambda e, p, s: act.get((str(e), str(p), s))), eids


def grade_days(log, league, today, actual, graded_eids):
    n = 0
    for day, by_lg in log.items():
        e = (by_lg or {}).get(league)
        if not e or day >= today or e.get("graded"):
            continue
        eids = {x["eid"] for legs in (e.get("tickets") or {}).values() for x in legs}
        late = (datetime.fromisoformat(today) - datetime.fromisoformat(day)).days >= GIVE_UP_DAYS
        if not eids or not (eids <= graded_eids or late):
            continue
        e["graded"] = {}
        for size, legs in (e.get("tickets") or {}).items():
            res, units, out = pdy.grade(legs, actual)
            e["graded"][size] = {"result": res, "units": units, "legs": out}
        n += 1
    return n


def _t(iso):
    d = datetime.fromisoformat(iso)
    return d if d.tzinfo else d.replace(tzinfo=ET)


def log_today(log, league, today, now, payload, bd):
    games = [g for g in (payload or {}).get("games") or []
             if (g.get("start_et") or "")[:10] == today]
    if not games:
        return "no games today"
    e = (log.get(today) or {}).get(league)
    if e and e.get("first_start") and _t(now) >= _t(e["first_start"]):
        return "frozen (first game started)"
    first = min((g.get("start_et") or "9999") for g in games)
    tickets = pdy.build(league, games, bd)
    log.setdefault(today, {})[league] = {"at": now, "first_start": first, "tickets": tickets}
    return " / ".join(f"{k} legs: {len(v)}" for k, v in tickets.items())


def main(now_dt=None):
    now_dt = now_dt or datetime.now(ET)
    today, now = now_dt.date().isoformat(), now_dt.isoformat(timespec="minutes")
    try:
        log = json.loads(OUT.read_text()) if OUT.exists() else {}
    except Exception:  # noqa: BLE001
        log = {}
    for lg in LEAGUES:
        try:
            actual, eids = _graded(lg)
            g = grade_days(log, lg, today, actual, eids)
            try:
                payload = json.loads((PAYLOADS / lg / "games.json").read_text())
            except Exception:  # noqa: BLE001
                payload = None
            bd, as_of = bp.load_board(lg, [ROOT / "data"], today)
            msg = log_today(log, lg, today, now, payload, bd)
            mine = {d: {lg: v[lg]} for d, v in log.items() if lg in (v or {})}
            r14, r5 = pdy.record(mine, "14"), pdy.record(mine, "5")
            print(f"  [verify] PARLAY {lg}: graded {g} day(s); today {msg} (DK prices as of "
                  f"{as_of}); record 14-leg {r14['won']}-{r14['lost']} {r14['units']:+.2f}u, "
                  f"5-leg {r5['won']}-{r5['lost']} {r5['units']:+.2f}u")
        except Exception as exc:  # noqa: BLE001
            print(f"::warning::parlay of the day {lg} failed: {type(exc).__name__}: {exc}")
    cut = (now_dt.date() - timedelta(days=KEEP_DAYS)).isoformat()
    log = {d: v for d, v in log.items() if d >= cut}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(log, separators=(",", ":"), sort_keys=True))
    return 0


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001
        print(f"::warning::parlay of the day failed: {type(exc).__name__}: {exc}")
    sys.exit(0)
