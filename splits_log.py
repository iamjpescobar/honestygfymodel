"""
Public betting splits — fetch, save, archive (12-12). Runs inside the
daytime Slate Picks job (.github/workflows/slate-picks.yml), whose commit
and Render deploy already happen 5 times a day (10:35 AM – 7:05 PM ET), so
the splits reach the Home tiles with no extra deploy and Home still makes
no network calls (rule 5).

Writes, per league (nba / nhl / nfl):
  data/splits/<league>.json          the latest snapshot {fetched_at_et, games}
  data/splits/archive/<league>.json  {event id: that game's LATEST snapshot},
                                     kept 180 days — what "fade / follow the
                                     public" will be graded on (each entry
                                     keeps its fetch time and start time, so
                                     the grader can drop any taken after the
                                     game began)

Reader: app/engines/splits.parse (markup measured by splits_probe.py).
A league that fails to fetch or parses to nothing keeps its previous file
untouched — a failed read never blanks the tiles or the archive. Exit code
is always 0: this rides in the pick job and must never cost the picks.
"""
import json
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "app"))
from engines import splits as sp  # noqa: E402

ET = ZoneInfo("America/New_York")
OUT = ROOT / "data" / "splits"
KEEP_DAYS = 180
MAX_PAGES = 6
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/126.0 Safari/537.36"}


def sane(g):
    """Drop a market whose two sides do not add to ~100% (a misread row)."""
    ok = {}
    for k, rows in g["markets"].items():
        if all(abs(sum(r[f] for r in rows) - 1.0) <= 0.02 for f in ("handle", "bets")):
            ok[k] = rows
    return dict(g, markets=ok) if ok else None


def fetch_league(league, get):
    url = (f"{sp.URL}?tb_eg={sp.EVENT_GROUP[league]}&tb_edate={sp.DATE_WINDOW[league]}"
           f"&tb_emt=0")
    first = get(url)
    games = sp.parse(first)
    for n in [p for p in sp.pages(first) if p != "1"][:MAX_PAGES - 1]:
        time.sleep(1.5)
        games += sp.parse(get(f"{url}&tb_page={n}"))
    seen, out = set(), []
    for g in games:
        g = sane(g)
        if g and g["eid"] not in seen:
            seen.add(g["eid"])
            out.append(g)
    return out


def merge_archive(old, games, stamp, today):
    from engines import splits_grade as sgr
    arc = dict(old or {})
    for g in games:
        if g.get("eid"):
            new = dict(g, fetched_at_et=stamp, date_et=today)
            prev = arc.get(g["eid"]) or {}
            # 12-23: never let a snapshot taken at / after the start replace a
            # pre-game one (in-game odds would bias the grading), and never
            # drop a result splits_grade.py already attached
            if prev and sgr.pre_game(prev) and not sgr.pre_game(new):
                continue
            if prev.get("result"):
                new["result"] = prev["result"]
            arc[g["eid"]] = new
    cutoff = (datetime.fromisoformat(today) - timedelta(days=KEEP_DAYS)).date().isoformat()
    return {k: v for k, v in arc.items() if (v.get("date_et") or "") >= cutoff}


def main(get=None):
    if get is None:
        import requests

        def get(url):
            r = requests.get(url, headers=UA, timeout=30)
            r.raise_for_status()
            return r.text
    now = datetime.now(ET)
    stamp, today = now.strftime("%Y-%m-%dT%H:%M"), now.date().isoformat()
    (OUT / "archive").mkdir(parents=True, exist_ok=True)
    for league in ("nba", "nhl", "nfl"):
        try:
            games = fetch_league(league, get)
        except Exception as ex:  # noqa: BLE001
            print(f"  {league}: fetch failed ({ex!r}) — previous file kept")
            continue
        if not games:
            print(f"  {league}: no games on the splits page — previous file kept")
            continue
        (OUT / f"{league}.json").write_text(json.dumps(
            {"fetched_at_et": stamp, "source": "DraftKings Network betting splits",
             "games": games}, separators=(",", ":")))
        ap = OUT / "archive" / f"{league}.json"
        try:
            old = json.loads(ap.read_text())
        except Exception:  # noqa: BLE001
            old = {}
        arc = merge_archive(old, games, stamp, today)
        ap.write_text(json.dumps(arc, separators=(",", ":"), sort_keys=True))
        print(f"  {league}: {len(games)} games saved; archive {len(arc)} games")
    return 0


if __name__ == "__main__":
    try:
        main()
    except Exception as ex:  # noqa: BLE001
        print(f"::warning::splits_log failed: {ex!r} — the picks are unaffected")
    sys.exit(0)
