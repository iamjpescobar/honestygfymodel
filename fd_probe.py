"""
FanDuel probe (12-27) — can the nightly read FanDuel's player-prop prices?

Izzy bets on FanDuel only; every price on the site is DraftKings'. Before
FanDuel's prices go next to DraftKings' (and get saved and graded the
same way), this measures whether its public sportsbook feed answers a
GitHub runner at all, and what its markets look like. It runs inside the
nightly (no manual run) and saves a SUMMARY — status codes, market names
and a few sample prices, never whole pages — to data/fd_probe/latest.json
(plus a dated copy, last 14 kept), committed with the prop lines.

Reads nothing back into the site. Exit code is always 0.
"""
import json
import sys
import time
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "data" / "fd_probe"
KEEP = 14
HOSTS = ("https://sbapi.ny.sportsbook.fanduel.com", "https://sbapi.nj.sportsbook.fanduel.com")
AK = "FhMFpcPWXMeyZxOx"          # the public app key FanDuel's own web page sends
PAGES = {"nba": "nba", "nhl": "nhl", "nfl": "nfl"}
TABS = ("player-points", "player-rebounds", "player-assists", "player-combos",
        "shots", "points", "passing-props", "rushing-props", "receiving-props", "")
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/126.0 Safari/537.36",
      "Accept": "application/json"}


def _get(url, timeout=20):
    import urllib.request
    req = urllib.request.Request(url, headers=UA)
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read()
            return {"status": r.status, "bytes": len(body), "secs": round(time.time() - t0, 1),
                    "type": r.headers.get("Content-Type", "")}, body
    except Exception as exc:  # noqa: BLE001
        code = getattr(exc, "code", None)
        return {"status": code, "error": f"{type(exc).__name__}: {str(exc)[:160]}",
                "secs": round(time.time() - t0, 1)}, None


def _json(body):
    try:
        return json.loads(body)
    except Exception:  # noqa: BLE001
        return None


def _odds(runner):
    w = (runner or {}).get("winRunnerOdds") or {}
    a = (w.get("americanDisplayOdds") or {}).get("americanOdds")
    if a is None:
        a = (w.get("americanDisplayOdds") or {}).get("americanOddsInt")
    return a


def summarize_markets(js, sample=4):
    """Market names (counted) and a few markets' runners with prices."""
    mk = ((js or {}).get("attachments") or {}).get("markets") or {}
    names = Counter(str(m.get("marketName") or m.get("marketType")) for m in mk.values())
    samples = []
    for m in list(mk.values())[:sample]:
        samples.append({"marketName": m.get("marketName"), "marketType": m.get("marketType"),
                        "keys": sorted(m)[:25],
                        "runners": [{"runnerName": r.get("runnerName"), "handicap": r.get("handicap"),
                                     "american": _odds(r), "keys": sorted(r)[:20]}
                                    for r in (m.get("runners") or [])[:4]]})
    return {"n_markets": len(mk), "names": names.most_common(40), "samples": samples}


def summarize_ladders(js, sample=6):
    """Player-ladder markets ("20+ Points", "4+ Assists") on a page: their
    full field names and every runner (player name, price) for a few —
    what a parser needs to map FanDuel's lines onto ours."""
    mk = ((js or {}).get("attachments") or {}).get("markets") or {}
    lad = [m for m in mk.values() if "+" in str(m.get("marketName") or "")]
    out = {"n": len(lad), "samples": []}
    for m in lad[:sample]:
        out["samples"].append({k: m.get(k) for k in ("marketId", "marketName", "marketType", "eventId",
                                                      "marketStatus", "inPlay", "bettingType")}
                              | {"runners": [{"runnerName": r.get("runnerName"),
                                              "selectionId": r.get("selectionId"),
                                              "handicap": r.get("handicap"),
                                              "american": _odds(r),
                                              "result": r.get("result"),
                                              "runnerStatus": r.get("runnerStatus")}
                                             for r in (m.get("runners") or [])[:30]]})
    return out


def probe(get=_get):
    out = {"at": datetime.now(ZoneInfo("America/New_York")).strftime("%Y-%m-%d %H:%M"),
           "leagues": {}}
    for lg, page in PAGES.items():
        res = {"tries": []}
        for host in HOSTS:
            url = (f"{host}/api/content-managed-page?page=CUSTOM&customPageId={page}"
                   f"&pbHorizontal=false&_ak={AK}&timezone=America%2FNew_York")
            meta, body = get(url)
            res["tries"].append(dict(meta, host=host, what="league page"))
            js = _json(body) if body else None
            evs = (((js or {}).get("attachments") or {}).get("events") or {})
            if not evs:
                continue
            res["host"] = host
            res["events"] = [{"eventId": k, "name": v.get("name"), "openDate": v.get("openDate")}
                             for k, v in list(evs.items())[:12]]
            res["league_page_markets"] = summarize_markets(js, sample=2)
            # 12-28: the first run opened "NBA Futures" (no player tabs) while the
            # league page itself carried 255 markets with player ladders ("10+
            # Points", "4+ Assists") — sample those, and open a real game.
            res["league_page_ladders"] = summarize_ladders(js)
            games = [k for k, v in evs.items() if " @ " in str(v.get("name") or "")]
            if not games:
                break
            eid = games[0]
            res["event_opened"] = {"eventId": eid, "name": evs[eid].get("name")}
            res["event_tabs"] = {}
            for tab in TABS:
                url = f"{host}/api/event-page?_ak={AK}&eventId={eid}" + (f"&tab={tab}" if tab else "")
                meta, body = get(url)
                ejs = _json(body) if body else None
                res["event_tabs"][tab or "(none)"] = dict(meta, **(summarize_markets(ejs)
                                                                  if ejs else {}))
                time.sleep(0.5)
            break
        out["leagues"][lg] = res
    return out


def verdict(summary):
    """One line per league for the log."""
    lines = []
    for lg, r in (summary.get("leagues") or {}).items():
        tabs = r.get("event_tabs") or {}
        best = max(tabs.items(), key=lambda kv: kv[1].get("n_markets", 0), default=(None, {}))
        st = [t.get("status") for t in r.get("tries") or []]
        lines.append(f"{lg}: league page {st}; events {len(r.get('events') or [])}; best tab "
                     f"{best[0]} with {best[1].get('n_markets', 0)} markets")
    return lines


def main():
    s = probe()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "latest.json").write_text(json.dumps(s, indent=1))
    (OUT / f"{s['at'][:10]}.json").write_text(json.dumps(s, indent=1))
    for f in sorted(OUT.glob("20*.json"))[:-KEEP]:
        f.unlink()
    for ln in verdict(s):
        print(f"  [verify] FANDUEL PROBE {ln}")
    return 0


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001
        print(f"::warning::FanDuel probe failed: {type(exc).__name__}: {exc}")
    sys.exit(0)
