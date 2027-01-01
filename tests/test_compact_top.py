"""
A compact page top on every page (12-11) — the shared pieces every page
calls: model_view.staking_controls, kc_theme.how_to_read,
live_sync.sync_latest_button, live_injuries.render_note, page_header CSS.

Izzy (12-11): the site opens with walls of text and big panels before any
data. Worst offender: "Your bankroll & staking" opened ITSELF on every
betting page while the bankroll was 0 (always, for him).

Plain script — exits non-zero on failure. No network.

Negative controls, confirmed red by exit code when written (rule 4):
  - the injury note back to a full banner -> "ruled out since this
    morning: one line that opens to the names" fails
  - the staking panel opening itself again -> "bankroll & staking is a
    button showing the settings" fails
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))

fails = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


from streamlit.testing.v1 import AppTest  # noqa: E402

script = f'''
import sys
sys.path.insert(0, {str(ROOT / "app")!r})
from engines import live_injuries as li
import time
li.LAST["nba"] = {{"ok": True, "read_at": time.time(), "out": ["Al Able (Out)", "Bo <Bee> (Out)"]}}
li.render_note("nba")
'''
at = AppTest.from_string(script, default_timeout=30).run()
md = " ".join(m.value for m in at.markdown)
check("ruled out since this morning: one line that opens to the names",
      "<details" in md and "2 out that the morning numbers still had" in md and "Al Able (Out)" in md
      and not at.warning)
check("names are escaped", "Bo &lt;Bee&gt;" in md)
script2 = script.replace('"out": ["Al Able (Out)", "Bo <Bee> (Out)"]', '"out": []')
at2 = AppTest.from_string(script2, default_timeout=30).run()
check("nobody out: a quiet caption", any("nobody ruled out" in c.value for c in at2.caption)
      and not at2.markdown)

mv = (ROOT / "app" / "engines" / "model_view.py").read_text()
th = (ROOT / "app" / "styles" / "kc_theme.py").read_text()
sy = (ROOT / "app" / "engines" / "live_sync.py").read_text()
check("bankroll & staking is a button showing the settings, never opening itself",
      'with st.popover(_lab, width="content"):' in mv
      and 'expanded=not ss["lc_bankroll"]' not in mv
      and '"Bankroll & staking · not set (value only, no stakes)"' in mv)
check("how to read is a small info button", 'with st.popover(f"\\u24d8 {title}"):' in th)
check("Sync latest is a quiet button", 'type="tertiary"' in sy)
check("the page header leaves less empty space", "margin: 8px auto 0.9rem 0;" in th)

print(f"\n{len(fails)} failed" if fails else "\nall passed")
sys.exit(1 if fails else 0)
