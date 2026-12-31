"""12-31: does the NBA's official injury report read on real PDFs?

Fetches the newest report (engines/nba_official_injuries.fetch), prints
which address answered, the first 40 lines of its extracted text, every
parsed row per game date, and how it compares with ESPN's list (names on
both, and where the two disagree on OUT). Run from Actions ->
"NBA injury report probe" -> Run workflow. Touches nothing.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "app"))
from engines import nba_official_injuries as noi  # noqa: E402
from engines import live_injuries as li  # noqa: E402
from engines import availability as av  # noqa: E402

import requests  # noqa: E402

for url in noi.slot_urls():
    r = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
    print(f"{r.status_code}  {url}")
    if r.status_code == 200:
        text = noi.pdf_text(r.content)
        print("\n--- first 40 lines of the extracted text ---")
        print("\n".join(text.splitlines()[:40]))
        rep = noi.parse(text)
        print("\n--- parsed rows ---")
        for day, rows in sorted(rep.items()):
            st = {}
            for v in rows.values():
                st[v] = st.get(v, 0) + 1
            print(f"{day}: {len(rows)} players  {st}")
            for k, v in sorted(rows.items()):
                print(f"   {v:13s} {k}")
        w = text.split()
        n_rows = sum(1 for i, t in enumerate(w) if t in noi.STATUSES
                     and any(x.endswith(",") for x in w[max(0, i - 4):i]))
        print(f"\nstatus words with a 'Last,' name just before them: {n_rows}; parsed: "
              f"{sum(len(v) for v in rep.values())}")
        f, ok = li._fetch("nba")
        espn_out = {k for k, v in (f.get("by_name") or {}).items() if av.is_out(v)}
        today = {k: v for d in rep.values() for k, v in d.items()}
        both = set(today) & set(f.get("by_name") or {})
        print(f"\nESPN read: {ok}; names on both lists: {len(both)}")
        for k in sorted(both):
            a, b = today[k], f["by_name"][k]
            if av.is_out(a) != av.is_out(b):
                print(f"   DIFFER  {k}: NBA {a} / ESPN {b}")
        print(f"ESPN OUT not on the NBA report: {len(espn_out - set(today))} (long-term, mostly)")
        rep2, url2 = noi.fetch()
        print(f"\nfetch() -> {url2}  rows {sum(len(v) for v in rep2.values())}")
        break
else:
    print("no report answered in the last two hours")
    sys.exit(1)
