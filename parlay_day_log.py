"""
Parlay of the Day — log and grade (12-27). Runs in the Slate Picks job
(.github/workflows/slate-picks.yml, 5 runs a day, each committed and
deployed), so the page reads a file and makes no network calls.

Each run, per league (nba, nhl, and nfl since 12-28 — graded off the game
logs in tonight's NFL slate, by the week its ticket was built for):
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
from engines import fd_props as fdp  # noqa: E402

ET = ZoneInfo("America/New_York")
OUT = ROOT / "data" / "parlay" / "log.json"
PAYLOADS = ROOT / "app" / "data"
GRADED = ROOT / "data" / "props" / "graded"
LEAGUES = ("nba", "nhl", "nfl")      # nfl 12-28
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


def _nfl_graded(payload):
    """NFL has no graded prop file: the box score is the game log in tonight's
    slate (every player on it, his whole season). (actual(eid, pid, stat),
    eids whose every logged leg has its number) — a leg is found by the
    week its ticket was built for."""
    from engines import nfl_grade as ng
    logs = {}
    for g in (payload or {}).get("games") or []:
        for side in ("away", "home"):
            for p in g.get(f"{side}_players") or []:
                logs[str(p.get("pid"))] = {x.get("week"): x for x in p.get("log") or []}
    weeks = {}

    def actual(e, p, s):
        wk = weeks.get(str(e))
        entry = (logs.get(str(p)) or {}).get(wk)
        return ng.actual(entry, pdy.NFL_STATS.get(s)) if entry else None
    return actual, weeks


def grade_days(log, league, today, actual, graded_eids):
    n = 0
    for day, by_lg in log.items():
        e = (by_lg or {}).get(league)
        if not e or day >= today or e.get("graded"):
            continue
        eids = {x["eid"] for legs in (e.get("tickets") or {}).values() for x in legs}
        if graded_eids is None:      # NFL: ready when every leg has its number
            legs_all = [x for legs in (e.get("tickets") or {}).values() for x in legs]
            for x in legs_all:
                getattr(actual, "weeks", {}).setdefault(str(x["eid"]), x.get("week"))
            ready = {x["eid"] for x in legs_all
                     if actual(x["eid"], x["pid"], x["stat"]) is not None}
            ready -= {x["eid"] for x in legs_all
                      if actual(x["eid"], x["pid"], x["stat"]) is None}
        else:
            ready = graded_eids
        late = (datetime.fromisoformat(today) - datetime.fromisoformat(day)).days >= GIVE_UP_DAYS
        if not eids or not (eids <= ready or late):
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


def _start(g):
    return g.get("start_et") or g.get("kickoff_et") or ""


def _live(league, games, payload):
    """12-30 (Izzy: "KD is ruled out ... anything the rule-out affects I
    want taken into consideration on everything"). The same live injury
    check every NBA page runs (engines/live_injuries, ESPN's list): players
    ruled out since the nightly leave the slate, a changed status replaces
    the morning one, and in the NBA their teammates get the tested
    teammate-out bump (nba_context.late_out_bump) — before any leg is
    picked. (games, [names ruled out since the nightly]); the morning
    slate unchanged when the list can't be read."""
    try:
        from engines import live_injuries as li
        f, ok, _ = li.feed(league)
        if not ok:
            return games, None
        games, out = li.overlay(games, f, league)
        if league == "nba":
            from engines import nba_context as nc
            ctx = ((payload or {}).get("model") or {}).get("context")
            for g in games:
                for side in ("away", "home"):
                    outs = g.get(f"{side}_out_live_rows")
                    if outs and g.get(f"{side}_props"):
                        nc.late_out_bump(g[f"{side}_props"], outs, ctx)
        return games, out
    except Exception:  # noqa: BLE001
        return games, None


def log_today(log, league, today, now, payload, bd, nfl=None, fd_bd=None, live=None):
    games = [g for g in (payload or {}).get("games") or []
             if _start(g)[:10] == today]
    if not games:
        return "no games today"
    e = (log.get(today) or {}).get(league)
    if e and e.get("first_start") and _t(now) >= _t(e["first_start"]):
        return "frozen (first game started)"
    # 12-31 (Izzy: "how do we handle the slates that start earlier than
    # usual?"). The day's first build can land after the first game: on
    # 12-28 the NHL ticket was built at 6:56 PM for a 2 PM first puck, so it
    # held legs from games already being played (not bettable, and graded
    # with the score partly known). A build only ever uses games that have
    # NOT started; the ticket then freezes at the first of those.
    n_all = len(games)
    games = [g for g in games if _start(g) and _t(_start(g)) > _t(now)]
    if not games:
        return "every game already started — no ticket today"
    started = n_all - len(games)
    first = min(_start(g) for g in games)
    live = _live if live is None else live          # False skips the check (tests)
    games, ruled_out = live(league, games, payload) if live else (games, None)
    if league == "nfl":
        nfl = dict(nfl or {}, league=dict((payload or {}).get("league") or {},
                                          _week=(payload or {}).get("week")))
    tickets = pdy.build(league, games, bd, nfl, fd_bd)
    log.setdefault(today, {})[league] = {"at": now, "first_start": first, "tickets": tickets,
                                         "live_out": ruled_out, "skipped_started": started}
    return (" / ".join(f"{k} legs: {len(v)}" for k, v in tickets.items())
            + ("; live check failed — morning statuses" if ruled_out is None and live
               else f"; ruled out since the nightly: {len(ruled_out or [])}")
            + (f"; left out {started} game{'s' if started != 1 else ''} already started"
               if started else ""))


def _read(path, default):
    try:
        return json.loads(Path(path).read_text())
    except Exception:  # noqa: BLE001
        return default


def main(now_dt=None):
    now_dt = now_dt or datetime.now(ET)
    today, now = now_dt.date().isoformat(), now_dt.isoformat(timespec="minutes")
    try:
        log = json.loads(OUT.read_text()) if OUT.exists() else {}
    except Exception:  # noqa: BLE001
        log = {}
    for lg in LEAGUES:
        try:
            try:
                payload = json.loads((PAYLOADS / lg / "games.json").read_text())
            except Exception:  # noqa: BLE001
                payload = None
            nfl = None
            if lg == "nfl":
                actual, weeks = _nfl_graded(payload)
                actual.weeks = weeks
                g = grade_days(log, lg, today, actual, None)
                nfl = {"graded": _read(ROOT / "data" / "nfl" / "graded_props.json", []),
                       "cushions": _read(ROOT / "data" / "nfl" / "cushions.json", {}).get("markets")}
            else:
                actual, eids = _graded(lg)
                g = grade_days(log, lg, today, actual, eids)
            bd, as_of = bp.load_board(lg, [ROOT / "data"], today)
            fd_bd, fd_as_of = fdp.load(lg, [ROOT / "data"], today)      # 12-29
            msg = log_today(log, lg, today, now, payload, bd, nfl, fd_bd)
            msg += f"; FanDuel {len(fd_bd)} players (as of {fd_as_of})"
            mine = {d: {lg: v[lg]} for d, v in log.items() if lg in (v or {})}
            r20, r5 = pdy.record(mine, "2000"), pdy.record(mine, "5")
            print(f"  [verify] PARLAY {lg}: graded {g} day(s); today {msg} (DK prices as of "
                  f"{as_of}); record +2000 {r20['won']}-{r20['lost']} {r20['units']:+.2f}u, "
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
