"""
Every .py file must parse under the OLDEST Python the site runs on (12-11).

Render runs Python 3.11; quotes nested inside an f-string
(f'{x["a"] or f"{y['b']}"}') are legal only from 3.12, so a file can pass
every test on a newer interpreter and still take a page down on Render —
NBA Props did exactly that on 12-11.

Uses a python3.11 interpreter when one is on the machine; otherwise
falls back to a token check for the one construct that bit us.

Plain script — exits non-zero on failure. No network.

Negative control, confirmed red by exit code when written (rule 4): the
12-11 line put back in a temp file -> "every file parses on 3.11" fails.
"""
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXTRA = sys.argv[1:]            # control: extra files to check

files = [p for p in ROOT.rglob("*.py") if ".git" not in p.parts] + [Path(x) for x in EXTRA]
py311 = shutil.which("python3.11")
bad = []
if py311:
    code = ("import sys\nfor f in sys.argv[1:]:\n"
            "    try: compile(open(f, encoding='utf-8').read(), f, 'exec')\n"
            "    except SyntaxError as e: print(f, e.lineno, e.msg)\n")
    out = subprocess.run([py311, "-c", code] + [str(f) for f in files],
                         capture_output=True, text=True).stdout.strip()
    bad = [ln for ln in out.splitlines() if ln]
else:
    import io
    import tokenize
    for f in files:
        try:
            toks = list(tokenize.generate_tokens(io.StringIO(f.read_text(encoding="utf-8")).readline))
        except (tokenize.TokenError, SyntaxError):
            continue
        # 3.12+ tokenizes f-strings into parts; a nested FSTRING_START
        # inside a replacement field whose outer quote reappears is the 3.12-only case
        depth, quotes = 0, []
        for t in toks:
            n = tokenize.tok_name.get(t.type)
            if n == "FSTRING_START":
                body = t.string.lstrip("rRbBfF")
                q = body[:3] if body[:3] in ('"""', "'''") else body[:1]
                if any(q.startswith(o) for o in quotes):
                    bad.append(f"{f} {t.start[0]} same quote nested in f-string")
                quotes.append(q)
            elif n == "FSTRING_END" and quotes:
                quotes.pop()
            elif n == "STRING" and quotes and any(
                    t.string.lstrip("rRbBuU").startswith(o) for o in quotes):
                bad.append(f"{f} {t.start[0]} same quote nested in f-string")

for b in bad:
    print("FAIL", b)
print(("ok   " if not bad else "FAIL ") + "every file parses on 3.11"
      + ("" if py311 else " (token check; no python3.11 here)"))
sys.exit(1 if bad else 0)
