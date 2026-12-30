"""
FanDuel player-prop prices (12-29) — Izzy bets FanDuel only.

fd_probe.py (12-27/28) showed FanDuel's public sportsbook feed answers a
GitHub runner (sbapi.ny, 200) and that each game's tabs carry every
player market with prices:
  NBA  "Rudy Gobert - Points" runners "Rudy Gobert Over 9.5" (handicap
       9.5) and ladders "20+ Points" whose runners are player names
       ("Nikola Jokic" -350); combos "Cam Johnson - Reb + Ast",
       "15+ Pts + Reb + Ast".
  NFL  "AJ Barner - Alt Receiving Yds" runners "AJ Barner 10+ Yards"
       -440; "Rashid Shaheed - Alt Receptions" "... 2+ Receptions";
       "Tetairoa McMillan - Total Receptions" Over/Under 5.5.
  NHL  puck line and game markets seen; the player-shots tab name is
       still being found (fd_props_snapshot tries several).
This module only PARSES — fd_props_snapshot.py fetches and saves
data/props_fd/<league>/<date>.json; pages and the Parlay of the Day read
those files (no network at view time).

A FanDuel line is keyed by player NAME (FanDuel has no ESPN id), matched
to the site's players with norm_name().

Board shape (what lookup() returns, the same keys book_props.lookup
gives, so the parlay picker reads either book the same way):
  {"line": main O/U line or None, "over": price, "under": price,
   "ladder": {line: over price}}   — a "20+" rung is line 19.5.
"""
import re
import unicodedata

PATH = ("props_fd",)          # data/props_fd/<league>/<date>.json

# Words in a FanDuel market name -> our stat key. Order matters: combos
# before their parts ("Pts + Reb + Ast" before "Points").
STAT_WORDS = {
    "nba": (("pts + reb + ast", "pra"), ("pts + reb", "pr"), ("pts + ast", "pa"),
            ("reb + ast", "ra"), ("made threes", "tpm"), ("threes", "tpm"),
            ("3-pointers", "tpm"), ("points", "pts"), ("rebounds", "reb"),
            ("assists", "ast")),
    "nhl": (("shots on goal", "sog"), ("shots", "sog"), ("points", "pts")),
    "nfl": (("rushing + receiving yds", "scrim_yds"), ("rush + rec yds", "scrim_yds"),
            ("passing yds", "pass_yds"), ("rushing yds", "rush_yds"),
            ("receiving yds", "rec_yds"), ("receptions", "rec")),
}
# Markets that share those words but are a different bet.
SKIP_WORDS = ("1st", "2nd", "3rd", "4th", "quarter", "half", "period", "first",
              "longest", "record a", "double", "triple", "to score a", "anytime",
              "most", "race to", "alt line", "team ", "both teams",
              # 12-29: season futures on the league page ("Pittsburgh Penguins
              # - X+ Regular Season Points 2026-27") read as player points
              "season", "playoff", "award", "mvp")
_LADDER = re.compile(r"^(\d+)\+\s+(.+)$")            # "20+ Points"
_RUNG = re.compile(r"^(.*?)\s+(\d+)\+\s+(.+)$")      # "AJ Barner 10+ Yards"
_OU = re.compile(r"^(.*?)\s+(Over|Under)(?:\s+[\d.]+)?$", re.I)


# FanDuel names that differ from ESPN's beyond spelling (first seen 12-29:
# FanDuel "Mitchell Marner", ESPN "Mitch Marner"). Normalized form -> ours.
ALIASES = {"mitchell marner": "mitch marner"}


def norm_name(name):
    """'Jaren Jackson Jr.' -> 'jaren jackson'; accents, dots and suffixes
    dropped so FanDuel's spelling meets ESPN's; ALIASES for the rest."""
    s = unicodedata.normalize("NFKD", str(name or "")).encode("ascii", "ignore").decode()
    s = re.sub(r"[.'’,]", "", s.lower())
    s = re.sub(r"\b(jr|sr|ii|iii|iv|v)\b", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return ALIASES.get(s, s)


def _stat(league, text):
    t = str(text or "").lower()
    if any(w in t for w in SKIP_WORDS):
        return None
    for words, key in STAT_WORDS.get(league) or ():
        if words in t:
            return key
    return None


def american(runner):
    w = (runner or {}).get("winRunnerOdds") or {}
    a = (w.get("americanDisplayOdds") or {}).get("americanOdds")
    if a is None:
        a = (w.get("americanDisplayOdds") or {}).get("americanOddsInt")
    try:
        return int(a) if a is not None else None
    except (TypeError, ValueError):
        return None


def parse_market(league, m):
    """[(player, stat, line, "over" | "under" | "lad", price)] from one
    FanDuel market; [] for anything that isn't a full-game player stat.
    "lad" is a one-sided rung ("20+ Points", "AJ Barner 10+ Yards") — kept
    apart from the O/U, which FanDuel prices differently at the same line
    (Gobert Over 9.5 -110 beside 10+ Points -105)."""
    name = str(m.get("marketName") or "")
    out = []
    if " - " in name:                                   # "Player - Stat" (O/U or Alt)
        player, rest = name.split(" - ", 1)
        st = _stat(league, rest)
        if not st:
            return []
        for r in m.get("runners") or []:
            price, rn = american(r), str(r.get("runnerName") or "")
            if price is None:
                continue
            ou = _OU.match(rn)
            rung = _RUNG.match(rn)
            if ou and r.get("handicap") not in (None, 0):
                out.append((player.strip(), st, float(r["handicap"]), ou.group(2).lower(), price))
            elif rung:
                out.append((player.strip(), st, int(rung.group(2)) - 0.5, "lad", price))
        return out
    lad = _LADDER.match(name)                           # "20+ Points": runners are players
    if lad:
        st = _stat(league, lad.group(2))
        if not st:
            return []
        for r in m.get("runners") or []:
            price = american(r)
            if price is not None and r.get("runnerName"):
                out.append((str(r["runnerName"]).strip(), st, int(lad.group(1)) - 0.5, "lad",
                            price))
    return out


def parse_event(league, markets):
    """Rows [player, stat, line, side, price] from an event's markets
    (dict or list), one per player-stat-line-side (the last seen wins)."""
    vals = markets.values() if isinstance(markets, dict) else markets or []
    seen = {}
    for m in vals:
        if m.get("inPlay"):
            continue
        for p, st, ln, side, pr in parse_market(league, m):
            seen[(p, st, ln, side)] = pr
    return [[p, st, ln, side, pr] for (p, st, ln, side), pr in seen.items()]


def board(day):
    """{norm name: {stat: {"line", "over", "under", "ladder"}}} from a saved
    day file ({event id: {"rows": [...]}}). The O/U line (both sides; the
    most even pair if FanDuel posts several) is the main line; "lad" rungs
    and one-sided overs are the ladder."""
    acc = {}
    for ev in (day or {}).values():
        for p, st, ln, side, pr in ev.get("rows") or []:
            d = acc.setdefault(norm_name(p), {}).setdefault(st, {"ou": {}, "lad": {}})
            if side == "lad":
                d["lad"][float(ln)] = pr
            else:
                d["ou"].setdefault(float(ln), {})[side] = pr
    out = {}
    for name, stats in acc.items():
        for st, d in stats.items():
            both = [ln for ln, x in d["ou"].items() if "over" in x and "under" in x]
            main = min(both, key=lambda ln: abs(d["ou"][ln]["over"] - d["ou"][ln]["under"])) \
                if both else None
            lad = dict(d["lad"])
            for ln, x in d["ou"].items():
                if ln != main and "over" in x:
                    lad.setdefault(ln, x["over"])
            out.setdefault(name, {})[st] = {
                "line": main,
                "over": d["ou"][main]["over"] if main is not None else None,
                "under": d["ou"][main]["under"] if main is not None else None,
                "ladder": lad,
            }
    return out


def lookup(bd, name, stat):
    return ((bd or {}).get(norm_name(name)) or {}).get(stat)


def price_at(bk, line):
    """FanDuel's over price at exactly this line (main or ladder), else None."""
    if not bk:
        return None
    if bk.get("line") is not None and float(bk["line"]) == float(line):
        return bk.get("over")
    return (bk.get("ladder") or {}).get(float(line))


def best_at_or_under(bk, line):
    """(line, price) of the highest FanDuel over line at or under `line` —
    the FanDuel bet that is at least as safe as the one asked for."""
    if not bk:
        return None
    rungs = dict(bk.get("ladder") or {})
    if bk.get("line") is not None and bk.get("over") is not None:
        rungs[float(bk["line"])] = bk["over"]
    ok = [(ln, pr) for ln, pr in rungs.items() if pr is not None and ln <= float(line)]
    return max(ok) if ok else None


def load(league, roots, day):
    """(board, as_of) from data/props_fd/<league>/<day>.json under the first
    root that has it; ({}, None) when none does."""
    import json
    from pathlib import Path
    for root in roots or []:
        p = Path(root).joinpath(*PATH, league, f"{day}.json")
        try:
            js = json.loads(p.read_text())
        except Exception:  # noqa: BLE001
            continue
        return board(js.get("events") or {}), js.get("as_of")
    return {}, None


def load_days(league, roots, days):
    """One board from several days' files (NFL's week spans Thu-Mon); the
    later day wins a clash. (board, newest as_of)."""
    out, as_of = {}, None
    for d in days:
        bd, a = load(league, roots, d)
        for name, stats in bd.items():
            out.setdefault(name, {}).update(stats)
        if a and (as_of is None or a > as_of):
            as_of = a
    return out, as_of


def rung_label(line, price):
    """FanDuel shows a rung as '20+' — line 19.5."""
    return f"{int(float(line) + 0.5)}+ at {price:+d}" if price is not None else "—"
