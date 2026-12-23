"""
The research boxes survive a page reload (12-23) — app.py writes the
current values of the research widgets (game, stat, side, market,
kickoff window, the parlay legs ...) into the URL as ?w=<json>&d=<date>,
and a NEW session restores them, the same way ?sport=&page= already bring
back the page (12-12).

Why it is needed on top of the one-hour session hold
(server.disconnectedSessionTTL): when the iPad switches apps or tabs for
a while, Safari often RELOADS the page to save memory, and a reload always
starts a fresh session — Izzy landed on the right page with every box
reset (12-23).

Measured on Streamlit 1.59 before shipping: a restored value that is no
longer one of a widget's options (a game gone final, a market renamed)
falls back to the widget's default — no error; a valid one is used; the
"default value AND Session State" notice is a server log line only, never
shown on the page.

Restored only on the SAME ET day (?d=): yesterday's game index would
point at a different game today. Only scalar values and lists of scalars
from keys matching PERSIST are written or read — never the bet log, the
parlay slip or a data editor's state. Kept under MAX_CHARS (the longest
values are dropped first) so the address stays a normal length.

Pure — no streamlit.
"""
import json
import re

PERSIST = re.compile(
    r"^(nbap_|nbs_|nhlc_|nhs_|ge_|nfl_proj_|nfl_pc_player$|nfs_|td_|bf_sport$|bf_game_|"
    r"bf_grp_|bf_stat_|bf_side_|bf_line_)")
MAX_CHARS = 1500


def _ok(v):
    if isinstance(v, (str, int, float, bool)):
        return True
    return isinstance(v, (list, tuple)) and all(isinstance(x, (str, int, float, bool)) for x in v)


def pick(state):
    """{key: value} of the research widgets worth remembering."""
    out = {}
    for k in list(state.keys()):
        if not isinstance(k, str) or not PERSIST.match(k):
            continue
        try:
            v = state[k]
        except Exception:  # noqa: BLE001
            continue
        if v is None or not _ok(v):
            continue
        out[k] = list(v) if isinstance(v, tuple) else v
    return out


def encode(values):
    """Compact JSON, longest values dropped until it fits MAX_CHARS."""
    vals = dict(values)
    while vals:
        s = json.dumps(vals, separators=(",", ":"), sort_keys=True)
        if len(s) <= MAX_CHARS:
            return s
        del vals[max(vals, key=lambda k: len(json.dumps(vals[k])) + len(k))]
    return ""


def decode(s):
    """{key: value} from the URL, only PERSIST keys with plain values; {} on
    anything malformed (a hand-edited or truncated address)."""
    try:
        d = json.loads(s or "")
    except (TypeError, ValueError):
        return {}
    if not isinstance(d, dict):
        return {}
    return {k: v for k, v in d.items()
            if isinstance(k, str) and PERSIST.match(k) and v is not None and _ok(v)}
