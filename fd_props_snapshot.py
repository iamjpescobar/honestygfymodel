"""
FanDuel player-prop snapshot (12-29) — engines/fd_props parses, this
fetches and saves. Runs in the nightly beside the DraftKings snapshot.

Per league (nba, nhl, nfl): FanDuel's league page (the event list), then
each game's prop tabs, parsed to rows [player, stat, line, side, price]
and saved to data/props_fd/<league>/<ET date of the game>.json:
  {"as_of": "...", "events": {fd event id: {"name", "open", "rows",
                                             "first": {key: first price}}}}
Each run replaces an event's rows with the latest prices and keeps the
FIRST price it saw for each line (how far the line moved). Games already
started are left as they were. Files older than KEEP_DAYS are deleted.

Reads FanDuel's public web feed the way its own page does, a few times
a day, one request at a time with a pause. If FanDuel stops answering, the
night's files stay as they were and the log says so. Exit code is always 0.
"""
import json
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "app"))
from engines import fd_props as fp  # noqa: E402
import fd_probe as probe  # noqa: E402

ET = ZoneInfo("America/New_York")
OUT = ROOT / "data" / "props_fd"
KEEP_DAYS = 45
MAX_EVENTS = 16
PAUSE = 0.6
TABS = {
    "nba": ("player-points", "player-rebounds", "player-assists", "player-threes",
            "player-combos"),
    # NHL's player tab names aren't confirmed yet (the probe's "shots" tab
    # held game markets): try the likely ones; the [verify] line says
    # which returned player rows.
    "nhl": ("shots-on-goal", "player-shots", "player-points", "points", "goalscorer",
            "player-props", "shots"),
    "nfl": ("passing-props", "rushing-props", "receiving-props"),
}
PAGES = {"nba": "nba", "nhl": "nhl", "nfl": "nfl"}


def _events(league, get):
    for host in probe.HOSTS:
        url = (f"{host}/api/content-managed-page?page=CUSTOM&customPageId={PAGES[league]}"
               f"&pbHorizontal=false&_ak={probe.AK}&timezone=America%2FNew_York")
        meta, body = get(url)
        js = probe._json(body) if body else None
        evs = ((js or {}).get("attachments") or {}).get("events") or {}
        games = {k: v for k, v in evs.items() if " @ " in str(v.get("name") or "")}
        if games:
            return host, games, meta
    return None, {}, meta


def _et_date(open_date):
    try:
        return datetime.fromisoformat(str(open_date).replace("Z", "+00:00")) \
            .astimezone(ET).date().isoformat()
    except Exception:  # noqa: BLE001
        return None


def snapshot(league, get=probe._get, now=None, pause=PAUSE):
    """{date: {event id: {...}}} for this league's upcoming games, and a
    [verify] line."""
    now = now or datetime.now(ET)
    host, games, meta = _events(league, get)
    if not games:
        return {}, f"no games from FanDuel (status {meta.get('status')}, {meta.get('error', '')})"
    by_day, tabs_hit, n_rows = {}, {}, 0
    for eid, ev in list(games.items())[:MAX_EVENTS]:
        when = _et_date(ev.get("openDate"))
        try:
            started = datetime.fromisoformat(str(ev.get("openDate")).replace("Z", "+00:00")) <= now
        except Exception:  # noqa: BLE001
            started = False
        if not when or started:
            continue
        markets = {}
        for tab in TABS[league]:
            m2, body = get(f"{host}/api/event-page?_ak={probe.AK}&eventId={eid}&tab={tab}")
            js = probe._json(body) if body else None
            mk = ((js or {}).get("attachments") or {}).get("markets") or {}
            got = fp.parse_event(league, mk)
            if got:
                tabs_hit[tab] = tabs_hit.get(tab, 0) + 1
            markets.update(mk)
            time.sleep(pause)
        rows = fp.parse_event(league, markets)
        n_rows += len(rows)
        by_day.setdefault(when, {})[str(eid)] = {"name": ev.get("name"), "open": ev.get("openDate"),
                                                 "rows": rows}
    msg = (f"{sum(len(v) for v in by_day.values())} games, {n_rows} lines; tabs with player "
           f"lines: {tabs_hit or 'none'}")
    return by_day, msg


def merge(old, new_events, as_of):
    """Latest rows per event; the first price ever seen per line kept."""
    out = {"as_of": as_of, "events": dict((old or {}).get("events") or {})}
    for eid, ev in new_events.items():
        prev = out["events"].get(eid) or {}
        first = dict(prev.get("first") or {})
        for p, st, ln, side, pr in ev["rows"]:
            first.setdefault(f"{p}|{st}|{ln}|{side}", pr)
        out["events"][eid] = dict(ev, first=first)
    return out


def main(get=probe._get, now=None, out=OUT, pause=PAUSE):
    now = now or datetime.now(ET)
    as_of = now.strftime("%Y-%m-%d %H:%M")
    for lg in TABS:
        try:
            by_day, msg = snapshot(lg, get, now, pause)
            for day, evs in by_day.items():
                p = Path(out) / lg / f"{day}.json"
                p.parent.mkdir(parents=True, exist_ok=True)
                try:
                    old = json.loads(p.read_text()) if p.exists() else None
                except Exception:  # noqa: BLE001
                    old = None
                p.write_text(json.dumps(merge(old, evs, as_of), separators=(",", ":")))
            cut = (now.date() - timedelta(days=KEEP_DAYS)).isoformat()
            for f in sorted((Path(out) / lg).glob("*.json")):
                if f.stem < cut:
                    f.unlink()
            print(f"  [verify] FANDUEL {lg}: {msg}")
        except Exception as exc:  # noqa: BLE001
            print(f"::warning::FanDuel snapshot {lg} failed: {type(exc).__name__}: {exc}")
    return 0


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001
        print(f"::warning::FanDuel snapshot failed: {type(exc).__name__}: {exc}")
    sys.exit(0)
