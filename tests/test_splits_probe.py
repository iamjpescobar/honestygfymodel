"""
Betting-splits probe (12-12) — splits_probe.py's page-reading helpers,
on a hand-made page shaped like the text fetch of DraftKings Network's
splits page. The probe itself needs the network and runs only in its
manual workflow (.github/workflows/splits-probe.yml).

Plain script — exits non-zero on failure. No network.

Negative control, confirmed red by exit code when written (rule 4): the
selector reader keeping only the first link -> "every league's id is read
from the selector" fails.
"""
import io
import sys
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.modules.setdefault("requests", type(sys)("requests"))   # not called here
import splits_probe as sp  # noqa: E402

fails = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


PAGE = """<html><nav>
<a href="/draftkings-sportsbook-betting-splits/?tb_eg=88808&amp;itm_content=NFL">NFL</a>
<a href="/draftkings-sportsbook-betting-splits/?tb_eg=42648&amp;itm_content=NBA">NBA</a>
<a href="/draftkings-sportsbook-betting-splits/?tb_eg=42133&amp;itm_content=NHL">NHL</a>
<a href="?tb_eg=88808&amp;tb_edate=today">Today</a>
<a href="?tb_eg=88808&amp;tb_edate=n7days">Next 7 Days</a>
<a href="?tb_eg=88808&amp;tb_page=2">2</a></nav>
<div class="tb-se-title">TEN Titans @ DET Lions</div>
<div class="tb-sodd">DET Lions</div><div class="tb-pct">79%</div><div class="tb-pct">92%</div>
<div class="tb-sodd">TEN Titans</div><div class="tb-pct">21%</div><div class="tb-pct">8%</div>
<span>Updated 9:11 PM ET</span></html>"""

links = sp.selector_links(PAGE)
ids = {q.get("itm_content"): q.get("tb_eg") for _l, q, _h in links if q.get("itm_content")}
check("every league's id is read from the selector",
      ids == {"NFL": "88808", "NBA": "42648", "NHL": "42133"})
check("date windows are read from the links",
      {q.get("tb_edate") for _l, q, _h in links if q.get("tb_edate")} == {"today", "n7days"})
buf = io.StringIO()
with redirect_stdout(buf):
    sp.league_report("NFL", PAGE)
out = buf.getvalue()
check("league report counts the % cells and finds the game title",
      "'%' cells: 4" in out and "('TEN Titans', 'DET Lions')" in out)
check("league report names the class on the % cells", "('tb-pct', 4)" in out)
check("league report prints the raw HTML around the first game and first %",
      "RAW HTML around the first game title" in out and "RAW HTML around the first NN%" in out)
check("the workflow is manual-only, pinned to requirements, and commits nothing",
      all(x in (ROOT / ".github" / "workflows" / "splits-probe.yml").read_text()
          for x in ("workflow_dispatch", "-c requirements.txt", "upload-artifact@v6"))
      and "git push" not in (ROOT / ".github" / "workflows" / "splits-probe.yml").read_text())

if fails:
    print(f"\n{len(fails)} failed")
    sys.exit(1)
print("\nall ok")
