"""
Betting-splits probe (12-12) — what DraftKings Network's free splits page
actually serves, before a reader is written against it (rule 1: measure
first).

Izzy asked for the public's bets % / money % on each side of the Home slate
tiles. The free source is DraftKings' own page:
    https://dknetwork.draftkings.com/draftkings-sportsbook-betting-splits/
A text fetch showed the numbers are in the page (not loaded later), with
URL parameters tb_eg (league / event group), tb_edate (date window),
tb_emt (market), tb_page (pagination). The markup itself could not be seen
from the dev sandbox, so this probe prints it.

WHAT IT PRINTS (the run log is enough — no artifact needed to read it):
  1. the league selector's links -> every league's tb_eg id, and every
     tb_edate / tb_emt value the page offers
  2. per league (NBA / NHL / NFL): HTTP status, size, games found, and the
     RAW HTML around the first game and the first "%" cell, so the parser
     can be written against the real structure
  3. any embedded JSON (<script type="application/json">, __NEXT_DATA__,
     window.* = {...}) and its top-level keys — a JSON source beats HTML
  4. how many pages (tb_page) a league's day spans
The raw HTML of every fetch is also uploaded as the run's artifact.

Touches nothing: no commit, no release, no deploy hook.
"""
import json
import os
import re
import sys
import time
from html import unescape
from urllib.parse import parse_qs, urljoin, urlparse

import requests

BASE = "https://dknetwork.draftkings.com/draftkings-sportsbook-betting-splits/"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/126.0 Safari/537.36",
      "Accept": "text/html,application/xhtml+xml"}
OUT = "splits_probe_out"
WANT = ("NBA", "NHL", "NFL")
# fallbacks if the selector cannot be read: DraftKings event-group ids
# (NFL's 88808 was seen in the page's own links on 12-12)
FALLBACK_EG = {"NFL": "88808", "NBA": "42648", "NHL": "42133"}


def get(url, name):
    t0 = time.time()
    try:
        r = requests.get(url, headers=UA, timeout=30)
    except Exception as ex:  # noqa: BLE001
        print(f"  FETCH FAILED {name}: {ex!r}")
        return None
    print(f"  {name}: HTTP {r.status_code}, {len(r.text):,} chars, {time.time() - t0:.1f}s, "
          f"final URL {r.url}")
    with open(os.path.join(OUT, f"{name}.html"), "w", encoding="utf-8") as f:
        f.write(r.text)
    return r.text if r.ok else None


def section(title):
    print("\n" + "=" * 78 + f"\n{title}\n" + "=" * 78)


def snippet(html, i, before=600, after=2200):
    s = html[max(0, i - before): i + after]
    return re.sub(r"\s+", " ", s)


def selector_links(html):
    """Every link on the page carrying tb_* parameters, de-duplicated."""
    seen, out = set(), []
    for m in re.finditer(r'href="([^"]*tb_[^"]*)"[^>]*>(.*?)</a>', html, re.S):
        href = unescape(m.group(1))
        label = re.sub(r"<[^>]+>", " ", m.group(2))
        label = re.sub(r"\s+", " ", unescape(label)).strip()
        q = {k: v[0] for k, v in parse_qs(urlparse(href).query).items() if k.startswith(("tb_", "itm_"))}
        key = json.dumps(q, sort_keys=True)
        if key not in seen:
            seen.add(key)
            out.append((label[:40], q, urljoin(BASE, href)))
    return out


def embedded_json(html):
    found = []
    for m in re.finditer(r'<script[^>]*type="application/(?:ld\+)?json"[^>]*>(.*?)</script>', html, re.S):
        found.append(("script json", m.group(1)))
    for m in re.finditer(r'<script[^>]*id="__NEXT_DATA__"[^>]*>(.*?)</script>', html, re.S):
        found.append(("__NEXT_DATA__", m.group(1)))
    for m in re.finditer(r"(window\.[A-Za-z_$][\w$]*)\s*=\s*(\{.*?\});", html, re.S):
        found.append((m.group(1), m.group(2)))
    for name, body in found[:12]:
        try:
            obj = json.loads(body)
            keys = list(obj)[:15] if isinstance(obj, dict) else f"list[{len(obj)}]"
            print(f"  {name}: parses as JSON, {len(body):,} chars, top keys {keys}")
        except Exception:  # noqa: BLE001
            print(f"  {name}: {len(body):,} chars, not plain JSON; starts {body[:160]!r}")
    if not found:
        print("  none")
    # any API-looking URLs referenced by the page's scripts
    apis = sorted(set(re.findall(r'https?://[^"\'\s<>]*(?:api|splits|json)[^"\'\s<>]*', html)))[:25]
    if apis:
        print("  API-looking URLs referenced:")
        for a in apis:
            print("   ", a)


def league_report(name, html):
    pct = [m.start() for m in re.finditer(r"\d{1,3}%", html)]
    print(f"  '%' cells: {len(pct)}")
    teams = re.findall(r"([A-Z]{2,4} [A-Z][a-z]+(?: [A-Z][a-z]+)?) @ ([A-Z]{2,4} [A-Z][a-z]+"
                       r"(?: [A-Z][a-z]+)?)", re.sub(r"<[^>]+>", " ", html))
    print(f"  'AAA Team @ BBB Team' titles in text: {len(teams)} -> {teams[:6]}")
    classes = {}
    for m in re.finditer(r'class="([^"]+)"[^>]*>\s*\d{1,3}%', html):
        classes[m.group(1)] = classes.get(m.group(1), 0) + 1
    print(f"  classes on elements whose text is 'NN%': {sorted(classes.items(), key=lambda x: -x[1])[:10]}")
    ups = re.findall(r"(?:[Uu]pdated[^<]{0,60})", html)
    print(f"  'updated' stamps: {ups[:4]}")
    pages = sorted(set(re.findall(r"tb_page=(\d+)", html)), key=int)
    print(f"  tb_page values linked: {pages}")
    if teams:
        i = html.find(teams[0][0].split(" ")[0])
        print("\n  --- RAW HTML around the first game title ---")
        print("  " + snippet(html, i))
    if pct:
        print("\n  --- RAW HTML around the first NN% ---")
        print("  " + snippet(html, pct[0], before=1500, after=1500))


def main():
    os.makedirs(OUT, exist_ok=True)
    section("1. the base page and its selector links")
    base = get(BASE, "base")
    if not base:
        print("Base page not readable from GitHub's runner — stop here and report.")
        sys.exit(1)
    links = selector_links(base)
    eg = {}
    for label, q, href in links:
        print(f"  {label!r:42} {q}")
        lab = (q.get("itm_content") or label or "").upper()
        if q.get("tb_eg"):
            for lg in WANT:
                if lab == lg or label.upper() == lg:
                    eg.setdefault(lg, q["tb_eg"])
    dates = sorted({q["tb_edate"] for _l, q, _h in links if q.get("tb_edate")})
    print(f"\n  league ids found: {eg}")
    print(f"  tb_edate values offered: {dates}")
    print(f"  tb_emt values offered: {sorted({q['tb_emt'] for _l, q, _h in links if q.get('tb_emt')})}")

    section("2. embedded JSON / API references on the base page")
    embedded_json(base)

    for lg in WANT:
        gid = eg.get(lg) or FALLBACK_EG[lg]
        src = "selector" if lg in eg else "FALLBACK id"
        for dval in ([d for d in dates if "today" in d.lower()] or ["today"]) + ["n7days"]:
            section(f"3. {lg}  tb_eg={gid} ({src})  tb_edate={dval}")
            url = f"{BASE}?tb_eg={gid}&tb_edate={dval}&tb_emt=0"
            html = get(url, f"{lg}_{dval}")
            if html:
                league_report(lg, html)
            time.sleep(2)

    section("done — raw HTML of every fetch is in the run's artifact 'splits-probe'")


if __name__ == "__main__":
    main()
