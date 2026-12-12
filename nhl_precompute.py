"""
NHL slate + research — real data from ESPN's public NHL API (scoreboard
+ game summaries + team rosters).

What it produces, from REGULAR-SEASON finals only:
- Tonight's slate in Eastern time (or the next date with games, up to
  three weeks out — the same lookahead KBO/NPB use, which is what makes
  the tab useful during the preseason gap).
- Team profiles: W-L-OTL, points %, goals and SHOTS for/against per
  game, shot share, power play and penalty kill %, L10, home/road.
- The Crease Report: every goalie's starts, crease share of his team's
  last 10, SV%, GAA, L5 SV%, shots faced per 60, last start line.
- The Shots Lab: every skater's per-game SOG / points / goals / assists
  / TOI / hits / blocks for season, L5 and L10, plus plain hit-rate
  counts (games with 2+ and 3+ shots, games with a point).

Preseason finals are parsed and COUNTED NOWHERE — see nhl_rink.py. They
exist in the log so the parser is proven on real hockey box scores
before opening night instead of on it.
"""
import json
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "app"))
from engines import espn_feed as ef  # noqa: E402
from engines.nhl_rink import (  # noqa: E402
    PRESEASON_START, REGULAR_SEASON_START, phase,
)

EASTERN = ZoneInfo("America/New_York")
LEAGUE = "nhl"
OUT = Path("build_data") / "data" / "nhl"
LOOKAHEAD_DAYS = 21
# Last season, committed by the manual nhl-prior-season workflow
# (nhl_prior_season.py). Module-level so tests can point it elsewhere.
PRIOR_PATH = ROOT / "data" / "nhl" / "prior_season.json"
# Last season's PP minutes, {pid: {date: minutes}} (nhl_prior_season.py
# --pp-only, the "NHL prior PP minutes" workflow). Read beside PRIOR_PATH
# so a test that moves one moves both.
PRIOR_PP_NAME = "prior_pp.json"



def apply_offered_level(rows_lists, league, stats, combos=None, refresh=None, graded=None,
                        since=None):
    """10-27 (engines/offered_level): the projection level learned from
    the graded DraftKings lines, used only where it beat on later nights.
    Scales each row's base stats in place, re-sums combos, and returns the
    fitted block (printed and shipped)."""
    import json as _j
    from engines import offered_level as ol
    if graded is None:
        p = ROOT / "data" / "props" / "graded" / f"{league}.json"
        try:
            graded = _j.loads(p.read_text()) if p.exists() else []
        except Exception:  # noqa: BLE001
            graded = []
    fitted = ol.fit(graded, stats, since)
    print(ol.line(league.upper(), fitted))
    used = {st: x["used"] for st, x in fitted.items() if x["used"] != 1.0}
    if used:
        for rows in rows_lists:
            for r in rows or []:
                mu = r.get("mu") or {}
                for st, f in used.items():
                    if mu.get(st) is not None:
                        mu[st] = round(mu[st] * f, 3)
                for c, parts in (combos or {}).items():
                    if all(mu.get(x) is not None for x in parts):
                        mu[c] = round(sum(mu[x] for x in parts), 3)
                if refresh:
                    refresh(r)
    return fitted

def nhl_refresh(sog_disp):
    """After the level scales a skater's means, his stored chances and
    expected shots / points are re-read from them (the same distributions
    nhl_model.probs uses), so every page agrees with the scaled numbers."""
    from engines import model_math as _mm
    from engines import nhl_model as _nm

    def _f(r):
        mu = r.get("mu")
        if not mu:
            return
        pm = _nm.skater_pmfs(mu, sog_disp)
        r["probs"] = {k: round(_mm.prob_at_least(pm[stat], n), 4)
                      for k, _l, stat, n in _nm.MARKETS}
        r["exp_sog"] = round(mu.get("sog") or 0.0, 2)
        r["exp_pts"] = round((mu.get("g") or 0.0) + (mu.get("a") or 0.0), 2)
    return _f


def load_prior_pp(prior, prior_path=None):
    """Lay last season's PP minutes over its skaters as "pp" (in place).
    Returns how many skaters got them; 0 when the file is not there."""
    path = Path(prior_path or PRIOR_PATH).parent / PRIOR_PP_NAME
    if not path.exists() or not prior.get("skaters"):
        return 0
    pp = json.loads(path.read_text())
    n = 0
    for pid, s in prior["skaters"].items():
        if pp.get(pid):
            s["pp"] = pp[pid]
            n += 1
    return n
PRIOR_SHOTS_NAME = "prior_shots.json"


def load_prior_shots(prior, prior_path=None):
    """Lay last season's shot attempts / chances (nhl_shots_prior.py) over
    its skaters as "shots" {date: row} (in place). Returns how many
    skaters got them; 0 when the file is not there."""
    path = Path(prior_path or PRIOR_PATH).parent / PRIOR_SHOTS_NAME
    if not path.exists() or not prior.get("skaters"):
        return 0
    sh = (json.loads(path.read_text()) or {}).get("players") or {}
    n = 0
    for pid, s in prior["skaters"].items():
        if sh.get(pid):
            s["shots"] = sh[pid]
            n += 1
    return n


def current_shots(skaters, start, end, _get=None):
    """This season's attempts / chances from the NHL feed, laid on the
    finals' skater lines as line["shots"] (in place) — what the attempt
    and chance factors read for tonight. Prints the same checks as the
    backfill. Returns the number of skater-games that got a row."""
    import nhl_shots_prior as nsp
    get = _get or ef.get_json
    by_date, sog, eid_of = {}, {}, {}
    for pid, rec in (skaters or {}).items():
        for eid, line in (rec.get("games") or {}).items():
            d = line.get("date")
            if not d:
                continue
            by_date.setdefault(d, {}).setdefault(str(eid), {})[str(pid)] = rec.get("name")
            eid_of[(d, str(pid))] = str(eid)
            if line.get("sog") is not None:
                sog[(d, str(pid))] = int(line["sog"])
    games = nsp.schedule_games(get, start, end)
    rows, st, samples = nsp.collect(get, games, by_date)
    nsp.report(rows, st, samples, sog, "NHL shots this season")
    n = 0
    for (d, pid), row in rows.items():
        eid = eid_of.get((d, pid))
        line = (((skaters.get(pid) or {}).get("games") or {}).get(eid)) if eid else None
        if line is not None:
            line["shots"] = row
            n += 1
    return n


# Top plays record (engines/top_plays_board); module-level so tests sandbox it.
TOP_PLAYS_ROOT = ROOT / "data" / "top_plays"
# The graded model-picks record (engines/model_picks). Module-level so a
# pipeline under test writes to its sandbox, never the repo's record.
PICKS_ROOT = ROOT / "data" / "model_picks"

SKATER = {
    "g": (("goals",), ("G",)),
    "a": (("assists",), ("A",)),
    "pm": (("plusMinus",), ("+/-",)),
    "sog": (("shotsTotal", "shots"), ("S", "SOG")),
    "blk": (("blockedShots",), ("BS", "BLK")),
    "hits": (("hits",), ("HT", "HIT")),
    "pim": (("penaltyMinutes",), ("PIM",)),
    "toi": (("timeOnIce",), ("TOI",)),
    # POWER-PLAY minutes (10-09). Whether ESPN's NHL box carries this
    # column was never confirmed, so it is matched on every spelling seen
    # across feeds and is simply ABSENT when the feed lacks it (rule 6):
    # the nightly prints which skater columns it saw and how many lines
    # carried PP time, which is the probe.
    "pptoi": (("powerPlayTimeOnIce", "timeOnIcePowerPlay", "powerPlayTOI", "ppTimeOnIce"),
              ("PPTOI", "PP TOI", "PPTIME")),
}
CLOCK_STATS = ("toi", "pptoi")
# Skater box columns seen this run (keys or labels) — printed once.
SEEN_SKATER_COLUMNS = set()
GOALIE = {
    "ga": (("goalsAgainst",), ("GA",)),
    "sa": (("shotsAgainst",), ("SA",)),
    "sv": (("saves",), ("SV",)),
    "svp": (("savePct",), ("SV%",)),
    "toi": (("timeOnIce",), ("TOI",)),
}
TEAM_STATS = {
    "sog": ("shotstotal", "shots", "shotsongoal"),
    "ppg": ("powerplaygoals",),
    "ppo": ("powerplayopportunities",),
    "hits": ("hits",),
    "blk": ("blockedshots",),
    "fo_pct": ("faceoffpercent",),
    "pim": ("penaltyminutes",),
}


def _is_goalie_group(grp):
    name = str(grp.get("name") or "").lower()
    if "goal" in name:
        return True
    labels = {str(l).upper() for l in (grp.get("labels") or [])}
    keys = {str(k).lower() for k in (grp.get("keys") or [])}
    return ("SV" in labels and "SA" in labels) or ("saves" in keys)


def parse_team_box(stats):
    raw = {}
    for s in stats or []:
        raw[str(s.get("name") or "").lower().replace(" ", "")] = s.get("displayValue", s.get("value"))
    out = {}
    for ours, names in TEAM_STATS.items():
        val = next((raw[n] for n in names if n in raw), None)
        v = ef.num(val)
        if v is not None:
            out[ours] = v
    return out


def went_to_extra(summary, detail=""):
    """True for OT/SO finals — decides an OTL. None when unknowable."""
    try:
        comp = ((summary.get("header") or {}).get("competitions") or [{}])[0]
        st = comp.get("status") or {}
        per = st.get("period")
        if isinstance(per, (int, float)) and per:
            return per > 3
        d = ((st.get("type") or {}).get("shortDetail") or "")
    except Exception:
        d = ""
    d = f"{d} {detail}".upper()
    if "OT" in d or "SO" in d:
        return True
    if "FINAL" in d:
        return False
    return None


def parse_summary(summary, event_id, game_date, skaters, goalies):
    """(team_box {name: line}, n_skater_lines, n_goalie_lines)."""
    box = summary.get("boxscore") or {}
    tb = {}
    for t in box.get("teams") or []:
        nm = (t.get("team") or {}).get("displayName") or ""
        tb[nm] = parse_team_box(t.get("statistics"))
        tb[nm]["abbr"] = (t.get("team") or {}).get("abbreviation") or ""
    blocks = box.get("players") or []
    names = [((b.get("team") or {}).get("displayName") or "") for b in blocks]
    abbrs = [((b.get("team") or {}).get("abbreviation") or "") for b in blocks]
    n_s = n_g = 0
    for i, b in enumerate(blocks):
        team, opp = names[i], (names[1 - i] if len(names) == 2 else "")
        g_lines = []
        for grp in b.get("statistics") or []:
            is_g = _is_goalie_group(grp)
            idx = ef.box_group_index(grp, GOALIE if is_g else SKATER)
            if not idx:
                continue
            if not is_g:
                SEEN_SKATER_COLUMNS.update(str(k) for k in (grp.get("keys") or grp.get("labels")
                                                            or []))
            for ent in grp.get("athletes") or []:
                ath = ent.get("athlete") or {}
                stats = ent.get("stats") or []
                if not ath.get("id") or not stats:
                    continue
                line = {"event_id": str(event_id), "date": game_date, "opp": opp}
                for ours, j in idx.items():
                    if j >= len(stats):
                        continue
                    line[ours] = (ef.clock_minutes(stats[j]) if ours in CLOCK_STATS
                                  else ef.num(stats[j]))
                if not line.get("toi"):
                    continue  # dressed, did not play — not a zero game
                pid = str(ath["id"])
                store = goalies if is_g else skaters
                rec = store.setdefault(pid, {
                    "pid": pid, "name": ath.get("displayName") or ath.get("shortName"),
                    "pos": (ath.get("position") or {}).get("abbreviation") or ("G" if is_g else ""),
                    "games": {}})
                rec["team"], rec["abbr"] = team, abbrs[i]
                if is_g:
                    if line.get("sv") is None and line.get("sa") is not None \
                            and line.get("ga") is not None:
                        line["sv"] = line["sa"] - line["ga"]
                    line["starter"] = bool(ent.get("starter"))
                    g_lines.append((pid, line))
                    n_g += 1
                else:
                    if line.get("g") is not None and line.get("a") is not None:
                        line["pts"] = line["g"] + line["a"]
                    n_s += 1
                rec["games"][str(event_id)] = line
        # Exactly one start per team per game. ESPN's `starter` flag when
        # it is given; otherwise the goalie with the most ice time.
        if g_lines:
            flagged = [p for p, ln in g_lines if ln.get("starter")]
            starter = flagged[0] if len(flagged) == 1 else max(
                g_lines, key=lambda x: x[1].get("toi") or 0)[0]
            for p, ln in g_lines:
                ln["started"] = p == starter
    return tb, n_s, n_g


def _avg(vals, nd=2):
    vals = [v for v in vals if v is not None]
    return round(sum(vals) / len(vals), nd) if vals else None


def _pct(num_, den):
    return round(100.0 * num_ / den, 1) if den else None


def team_research(finals):
    per = {}
    for f in sorted(finals, key=lambda x: x["date"]):
        for side, opp in (("away", "home"), ("home", "away")):
            per.setdefault(f[side], []).append({
                "date": f["date"], "home": side == "home", "opp": f[opp],
                "gf": f[f"{side}_score"], "ga": f[f"{opp}_score"],
                "extra": f.get("extra"),
                "me": f.get(f"{side}_box") or {}, "them": f.get(f"{opp}_box") or {},
            })
    out = {}
    for team, gs in per.items():
        def rec(sub):
            w = sum(1 for g in sub if g["gf"] > g["ga"])
            otl = sum(1 for g in sub if g["gf"] < g["ga"] and g["extra"] is True)
            l_ = sum(1 for g in sub if g["gf"] < g["ga"]) - otl
            return w, l_, otl
        w, l_, otl = rec(gs)
        unknown = sum(1 for g in gs if g["gf"] < g["ga"] and g["extra"] is None)
        sf = [g["me"].get("sog") for g in gs]
        sa = [g["them"].get("sog") for g in gs]
        both = [(a, b) for a, b in zip(sf, sa) if a is not None and b is not None]
        ppg = sum(g["me"].get("ppg") or 0 for g in gs if g["me"].get("ppo") is not None)
        ppo = sum(g["me"].get("ppo") or 0 for g in gs if g["me"].get("ppo") is not None)
        oppg = sum(g["them"].get("ppg") or 0 for g in gs if g["them"].get("ppo") is not None)
        oppo = sum(g["them"].get("ppo") or 0 for g in gs if g["them"].get("ppo") is not None)
        l10 = rec(gs[-10:])
        home = rec([g for g in gs if g["home"]])
        road = rec([g for g in gs if not g["home"]])
        prof = {
            "gp": len(gs),
            "record": f"{w}-{l_}-{otl}",
            "pts": 2 * w + otl,
            "pts_pct": round(100.0 * (2 * w + otl) / (2 * len(gs)), 1) if gs else None,
            "gf_pg": _avg([g["gf"] for g in gs]),
            "ga_pg": _avg([g["ga"] for g in gs]),
            "avg_total": _avg([g["gf"] + g["ga"] for g in gs]),
            "sf_pg": _avg(sf, 1),
            "sa_pg": _avg(sa, 1),
            "sf_pct": _pct(sum(a for a, _ in both), sum(a + b for a, b in both)) if both else None,
            "pp_pct": _pct(ppg, ppo),
            "pk_pct": round(100.0 - _pct(oppg, oppo), 1) if oppo else None,
            "l10": "{}-{}-{}".format(*l10),
            "home_record": "{}-{}-{}".format(*home),
            "road_record": "{}-{}-{}".format(*road),
            "results": ["W" if g["gf"] > g["ga"] else ("OTL" if g["extra"] else "L") for g in gs],
        }
        # An OT loss we could not identify is counted as a regulation
        # loss above, which would make the W-L-OTL a wrong number under
        # a right label. Say so on the profile instead of hiding it.
        if unknown:
            prof["otl_unverified"] = unknown
        out[team] = prof
    return out


def _rate(vals, cut):
    vals = [v for v in vals if v is not None]
    return round(100.0 * sum(1 for v in vals if v >= cut) / len(vals), 0) if vals else None


MULTI_SNAP_FILE = "nhl_multigoal_ranks.json"


def nhl_extra_boards(slate, model_block, skaters, date_str, root=None, now=None):
    """Grade, then log, the two nightly records beside Top Plays —
    Player of the Day (data/top_plays/nhl_potd.json) and the multi-goal
    watch (nhl_multigoal.json) — and keep the pre-game 2+ goal ranking
    (nhl_multigoal_ranks.json) so each night's two-goal scorers can be
    looked up where the board had them."""
    import top_plays_log as tpl
    from engines import edge_boards as eb
    from engines import top_plays_board as tpb
    root = Path(root or TOP_PLAYS_ROOT)
    now = now or datetime.now(timezone.utc)
    box = tpl.nhl_box_by_event(skaters)
    # names ride along for the multi-goal check (a scorer outside the kept
    # ranking still needs one); grading never reads them
    for _b in box.values():
        for _pid, _ln in (_b.get("players") or {}).items():
            _ln["name"] = (skaters.get(_pid) or {}).get("name")
    games = [g for g in slate or [] if g.get("game_type") != "preseason"]

    _pg, _pv = tpb.grade("nhl_potd", lambda eid: box.get(str(eid)), root=root)
    pick, _cands, note = eb.nhl_player_of_the_day(games, model_block)
    play = eb.potd_play(pick, date_str)
    _pn = tpb.log_plays("nhl_potd", [play] if play else [], now=now, root=root)
    print(f"  [verify] NHL Player of the Day: graded {_pg}, voided {_pv}; pick "
          f"{(pick or {}).get('player')} {round(100 * pick['chance'], 1) if pick else ''}% "
          f"1+ point ({_pn} new logged){'' if pick else ' - ' + str(note)}")

    rows = eb.nhl_goal_rows(games, model_block)
    _mg, _mv = tpb.grade("nhl_multigoal", lambda eid: box.get(str(eid)), root=root)
    watch = [{"sport": "nhl", "game_id": r["game_id"], "game": r["game"], "start": r["start"],
              "date": date_str, "player_id": r["pid"], "player": r["player"],
              "team": r["team"], "market": "g2", "label": "Goal O1.5", "stat": "g",
              "at_least": 2, "p": r["raw2"], "p_cal": round(r["chance2"], 4),
              "fair": mm_fair(r["chance2"]), "why": r.get("why")}
             for r in eb.multi_goal_watch(rows, 10) if r.get("pid") and r.get("start")]
    _mn = tpb.log_plays("nhl_multigoal", watch, now=now, root=root)

    path = root / MULTI_SNAP_FILE
    snaps = json.loads(path.read_text()) if path.exists() else {}
    graded = sum(1 for s in snaps.values() if eb.grade_multi_snapshot(s, box))
    upcoming = [r for r in rows if _not_started(r.get("start"), now)]
    added = 0
    if upcoming and date_str not in snaps:
        snaps[date_str] = eb.multi_goal_snapshot(upcoming)
        added = 1
    if graded or added:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(snaps, indent=1, sort_keys=True))
    sm = eb.multi_check_summary(snaps)
    print(f"  [verify] NHL multi-goal watch: graded {_mg}, voided {_mv}, {_mn} new logged; "
          f"check: {graded} night(s) graded, {added} snapshot added; so far "
          f"{sm['caught']} of {sm['scorers']} two-goal scorers were in the top {sm['top']} "
          f"(a random {sm['top']} would catch {sm['random']})")


def mm_fair(p):
    from engines import model_math as mm
    return mm.fair_american(p) if p is not None and 0 < p < 1 else None


def _not_started(start, now):
    try:
        t = datetime.fromisoformat(str(start).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return False
    return t.tzinfo is not None and t > now


def skater_summaries(skaters, regular_ids):
    out = {}
    for pid, rec in skaters.items():
        gs = sorted((g for eid, g in rec["games"].items() if eid in regular_ids),
                    key=lambda g: g["date"])
        if not gs:
            continue
        s = {"pid": pid, "name": rec["name"], "pos": rec.get("pos") or "",
             "team": rec.get("team"), "abbr": rec.get("abbr"), "gp": len(gs)}
        for k in ("sog", "pts", "g", "a", "toi", "pptoi", "hits", "blk"):
            nd = 1 if k == "toi" else 2
            s[k] = _avg([g.get(k) for g in gs], nd)
            s[f"l5_{k}"] = _avg([g.get(k) for g in gs[-5:]], nd)
            s[f"l10_{k}"] = _avg([g.get(k) for g in gs[-10:]], nd)
        s["sog2_rate"] = _rate([g.get("sog") for g in gs], 2)
        s["sog3_rate"] = _rate([g.get("sog") for g in gs], 3)
        s["pt1_rate"] = _rate([g.get("pts") for g in gs], 1)
        # how many of his games carried a PP-time cell at all — so 0.0
        # (no PP time) and "column missing" never read as the same thing
        s["pptoi_n"] = sum(1 for g in gs if g.get("pptoi") is not None)
        s["log"] = [{"date": g["date"], "opp": g.get("opp"), "sog": g.get("sog"),
                     "pts": g.get("pts"), "toi": g.get("toi")} for g in gs]
        # 12-12: the WHOLE regular season (was the last 10) — the card's H2H
        # chip counts every game vs tonight's opponent, and every chip opens
        # into its games. NHL Shots' "Last 10 games" table takes [-10:].
        out[pid] = s
    return out


def goalie_summaries(goalies, regular_ids, team_games):
    """team_games: {team: [event_id,...]} in date order — for crease share."""
    out = {}
    for pid, rec in goalies.items():
        gs = sorted((g for eid, g in rec["games"].items() if eid in regular_ids),
                    key=lambda g: g["date"])
        if not gs:
            continue
        sa = sum(g.get("sa") or 0 for g in gs if g.get("sa") is not None)
        sv = sum(g.get("sv") or 0 for g in gs if g.get("sv") is not None)
        ga = sum(g.get("ga") or 0 for g in gs if g.get("ga") is not None)
        toi = sum(g.get("toi") or 0 for g in gs)
        starts = [g for g in gs if g.get("started")]
        last5 = starts[-5:]
        l5_sa = sum(g.get("sa") or 0 for g in last5)
        l5_sv = sum(g.get("sv") or 0 for g in last5)
        recent = (team_games.get(rec.get("team")) or [])[-10:]
        mine = sum(1 for eid in recent if (rec["games"].get(eid) or {}).get("started"))
        s = {"pid": pid, "name": rec["name"], "team": rec.get("team"),
             "abbr": rec.get("abbr"), "gp": len(gs), "starts": len(starts),
             # raw counts, for the saves model's shrunk save rate
             "sa": sa, "sv": sv,
             "sv_pct": round(sv / sa, 3) if sa else None,
             "gaa": round(ga * 60.0 / toi, 2) if toi else None,
             "sa_per60": round(sa * 60.0 / toi, 1) if toi else None,
             "l5_sv_pct": round(l5_sv / l5_sa, 3) if l5_sa else None,
             "crease_share": f"{mine} of {len(recent)}" if recent else None}
        if starts:
            ls = starts[-1]
            s["last_start"] = (f'{ls["date"]} vs {ls.get("opp") or "?"}: '
                               f'{int(ls.get("sv") or 0)}/{int(ls.get("sa") or 0)}')
        out[pid] = s
    return out


def slate_game(event, on_date):
    comp, away, home = ef.event_sides(event)
    if comp is None:
        return None
    status, completed, detail = ef.status_of(event)
    start = ef.to_et(comp.get("date") or event.get("date"))
    stype = (event.get("season") or {}).get("type") if isinstance(event.get("season"), dict) else None
    if stype in (1, 2, 3):
        gtype = {1: "preseason", 2: "regular", 3: "playoffs"}[stype]
    else:
        gtype = "regular" if on_date >= REGULAR_SEASON_START else "preseason"
    g = {"event_id": str(event.get("id") or ""), "status": status,
         "detail": detail, "game_type": gtype,
         "venue": (comp.get("venue") or {}).get("fullName") or ""}
    for side, c in (("away", away), ("home", home)):
        t = c.get("team") or {}
        g[side] = t.get("displayName") or "TBD"
        g[f"{side}_abbr"] = t.get("abbreviation") or ""
        g[f"{side}_id"] = str(t.get("id") or "")
        g[f"{side}_color"] = t.get("color")
        g[f"{side}_logo"] = ef.team_logo(t)
        if status in ("in progress", "final"):
            v = ef.num(c.get("score"))
            if v is not None:
                g[f"{side}_score"] = int(v)
    if start:
        g["start_et"] = start.isoformat()
        g["time_et"] = start.strftime("%-I:%M %p")
    o = ef.odds_of(comp)
    if o:
        g["odds"] = o
    return g


def _walk_roster(obj, out, status=None):
    if isinstance(obj, dict):
        if obj.get("id") and obj.get("displayName") and isinstance(obj.get("position"), dict):
            out[str(obj["id"])] = obj["position"].get("abbreviation") or ""
            if status is not None:
                # the roster's own injury tag, when ESPN sends one (10-14)
                inj = obj.get("injuries") or []
                st = None
                if inj and isinstance(inj[0], dict):
                    st = inj[0].get("status") or (inj[0].get("type") or {}).get("description")
                if st and str(st).strip().lower() != "active":
                    status[str(obj["id"])] = str(st)
            return
        for v in obj.values():
            _walk_roster(v, out, status)
    elif isinstance(obj, list):
        for v in obj:
            _walk_roster(v, out, status)


ROSTER_STATUS = {}      # pid -> injury tag, filled by fetch_roster (10-14)


def fetch_roster(team_id):
    try:
        data = ef.get_json(f"{ef.base(LEAGUE)}/teams/{team_id}/roster")
    except Exception as exc:
        print(f"  roster {team_id} failed: {exc}")
        return {}
    out = {}
    _walk_roster(data.get("athletes") or data, out, ROSTER_STATUS)
    return out


def fetch_injury_feed(_get=None):
    """ESPN's NHL injury list (espn_feed.fetch_injury_list)."""
    return ef.fetch_injury_list(LEAGUE, _get)


def apply_availability(slate, sk, feed, roster_status):
    """Tag every skater with his injury status; take the ones who will not
    play OUT of the pool (before the 18-man cut, so a healthy skater gets
    the slot) and list them on the game. Returns how many were held out."""
    from engines import availability as av
    held = 0
    for p in sk.values():
        st = av.status_for(p.get("pid"), p.get("name"), roster_status.get(str(p.get("pid"))), feed)
        if st:
            p["status"] = st
    for g in slate:
        for side in ("away", "home"):
            out = [f"{p['name']} ({p['status']})" for p in sk.values()
                   if p["team"] == g[side] and av.is_out(p.get("status"))
                   and (p.get("gp") or 0) >= 1]
            g[f"{side}_held_out"] = sorted(out)
            held += len(out)
    return held


def nhl_milestones(slate, skaters, regular_ids, today, root=None, fetch=None, pause=0.15):
    """Hang each slate skater's within-reach milestones on his prop row
    and return the marks reached lately (milestone_log.run)."""
    import milestone_log as mlog
    from engines import milestones as ms
    holders = [(str(p.get("pid")), p.get("name"), p) for g in slate
               for side in ("away", "home") for p in g.get(f"{side}_props") or []
               if p.get("pid")]
    season_of, last = {}, {}
    for pid, rec in skaters.items():
        lines = sorted((ln for eid, ln in (rec.get("games") or {}).items()
                        if eid in regular_ids), key=lambda ln: ln.get("date") or "")
        if lines:
            season_of[str(pid)] = ms.nhl_season(lines)
            last[str(pid)] = (lines[-1].get("date"), ms.nhl_season(lines[-1:]))
    since = (today - timedelta(days=mlog.HAPPENED_DAYS["nhl"])).isoformat()
    also = [(pid, (skaters.get(pid) or {}).get("name")) for pid, (d, _l) in last.items()
            if d and d >= since]
    res = mlog.run("nhl", holders, season_of, last, today, root=root, fetch=fetch,
                   pause=pause, also=also)
    print(mlog.verify_line("nhl", res))
    return res["happened"]


def _paths_matching(obj, words, path="", out=None, limit=12):
    """Key paths in a JSON payload whose key names contain any of words."""
    out = [] if out is None else out
    if len(out) >= limit:
        return out
    if isinstance(obj, dict):
        for k, v in obj.items():
            p = f"{path}.{k}"
            if any(w in str(k).lower() for w in words):
                out.append(p + (f"={str(v)[:80]}" if not isinstance(v, (dict, list)) else ""))
            _paths_matching(v, words, p, out, limit)
    elif isinstance(obj, list):
        for i, v in enumerate(obj[:3]):
            _paths_matching(v, words, f"{path}[{i}]", out, limit)
    return out


def goalie_probe(slate, _get=None):
    """THE STARTING-GOALIE PROBE (10-14), print only: does ESPN's game
    summary or the NHL's own gamecenter name tonight's starters before
    puck drop? Nothing reads the answer yet (rule 1: measure first)."""
    get = _get or ef.get_json
    g = next((x for x in slate if x.get("status") not in ("final", "in progress")), None)
    if not g:
        print("  [verify] NHL goalie probe: no unstarted game to probe")
        return
    words = ("probable", "starter", "starting", "goalie", "confirmed")
    try:
        summ = ef.fetch_summary(LEAGUE, g["event_id"])
        print(f"  [verify] NHL goalie probe ESPN summary {g['event_id']}: "
              f"{_paths_matching(summ, words) or 'no goalie/starter keys'}")
    except Exception as exc:  # noqa: BLE001
        print(f"  [verify] NHL goalie probe ESPN summary failed: {type(exc).__name__}: {exc}")
    try:
        day = (g.get("start_et") or "")[:10]
        sched = get(f"https://api-web.nhle.com/v1/schedule/{day}")
        games = [x for wk in (sched.get("gameWeek") or []) for x in (wk.get("games") or [])
                 if str(wk.get("date")) == day]
        if not games:
            print(f"  [verify] NHL goalie probe NHL API: no games on {day} in the schedule")
            return
        gid = games[0].get("id")
        land = get(f"https://api-web.nhle.com/v1/gamecenter/{gid}/landing")
        print(f"  [verify] NHL goalie probe NHL API gamecenter {gid}: top keys "
              f"{sorted(land)[:20]}; {_paths_matching(land, words) or 'no goalie/starter keys'}")
    except Exception as exc:  # noqa: BLE001
        print(f"  [verify] NHL goalie probe NHL API failed: {type(exc).__name__}: {exc}")


PRIOR_PERIODS = ROOT / "data" / "nhl" / "prior_periods.json"


def nhl_sim_block(prior, model_block, skaters, id_of, regular_ids, rows, cur_periods=None):
    """The simulator's links and its graded same-game parlays (last
    season's final 60 days + this season), with [verify] lines."""
    import time as _t
    from engines import nhl_model, nhl_sim
    t0 = _t.time()
    pool = nhl_model.pool_skaters(prior.get("skaters"), skaters, id_of,
                                  {str(x) for x in regular_ids})
    periods = {}
    if PRIOR_PERIODS.exists():
        periods.update((json.loads(PRIOR_PERIODS.read_text()) or {}).get("games") or {})
    else:
        print("::warning::NHL periods: data/nhl/prior_periods.json missing - run the "
              "'NHL prior periods' workflow once. No 1st-period lines or props tonight.")
    n_prior = len(periods)
    periods.update(cur_periods or {})
    blk = nhl_sim.build(prior, model_block, pool, rows, periods=periods or None)
    if not blk:
        print("::warning::NHL simulator not built (no last-season file or model)")
        return None
    per = blk.get("periods") or {}
    if per:
        sh = per["shares"]
        print(f"  [verify] NHL periods: {n_prior} last-season + {len(cur_periods or {})} this-"
              f"season games; shares fitted on {sh.get('n')} games before the test window: "
              f"goals {sh['goals']}, shots {sh['sog']}")
        from engines import nhl_periods as _npd
        for k, lab, *_r in tuple(_npd.P1_MARKETS) + tuple(_npd.GAME_MARKETS):
            x = per["test"].get(k) or {}
            v = x.get("verdict") or {}
            print(f"  [verify] NHL {lab:22s} n={x.get('n')} model {x.get('model_brier')} vs "
                  f"{'his own last-20 rate' if k in dict((m[0], 1) for m in _npd.P1_MARKETS) else 'league rate'} "
                  f"{x.get('baseline_brier')} -> {v.get('verdict')} (z={v.get('z')}); predicted "
                  f"{x.get('predicted')} vs actual {x.get('actual')}")
    L = blk["links"]
    print(f"  [verify] NHL simulator links ({_t.time() - t0:.0f}s): shot environment variance "
          f"{L['shot_var']}, home/away {L['shot_rho']}; goals rise x shots ^ {L['e_goals']}; "
          f"assists per goal 0/1/2 = {L['assists']}; OT home win {L['tie_home_win']} "
          f"(n={L['n']} team-games)")
    print(f"  [verify] NHL same-game parlays graded on {blk['n_games']} games from "
          f"{blk['test_from']} ({blk['this_season_games']} this season)")
    for kind, x in (blk.get("combos") or {}).items():
        v = x.get("verdict") or {}
        print(f"  [verify] NHL SGP {kind:6s} n={x['n']} lift {x['avg_lift']} sim {x['sim_brier']} "
              f"vs multiplied {x['independent_brier']} -> {v.get('verdict')} (z={v.get('z')}); "
              f"predicted {x['predicted_sim']} (multiplied {x['predicted_ind']}) vs actual "
              f"{x['actual']}")
    return blk


def main(today=None):
    now_et = datetime.now(EASTERN)
    today = today or now_et.date()
    OUT.mkdir(parents=True, exist_ok=True)

    # 1) The slate: today, else the next date with games.
    slate, slate_date = [], today
    for k in range(LOOKAHEAD_DAYS + 1):
        d = today + timedelta(days=k)
        try:
            sb, _src = ef.fetch_scoreboard(LEAGUE, d.strftime("%Y%m%d"))
        except Exception as exc:
            print(f"  scoreboard {d} failed: {exc}")
            if k == 0:
                raise
            continue
        games = [g for g in (slate_game(e, d) for e in sb.get("events") or []) if g]
        if games:
            slate, slate_date = games, d
            break
    print(f"NHL: slate {slate_date} — {len(slate)} games "
          f"({sum(1 for g in slate if g['game_type'] == 'preseason')} exhibition)")

    # 2) Backfill finals from the first exhibition to yesterday/today.
    finals, skaters, goalies = [], {}, {}
    id_of = {}
    regular_ids, team_games = set(), {}
    cur_periods = {}
    seen = parsed = pre_parsed = 0
    first = True
    d = PRESEASON_START
    while d <= today:
        try:
            sb, _src = ef.fetch_scoreboard(LEAGUE, d.strftime("%Y%m%d"))
        except Exception as exc:
            print(f"  scoreboard {d} failed: {exc}")
            d += timedelta(days=1)
            continue
        for ev in sb.get("events") or []:
            g = slate_game(ev, d)
            if not g or g["status"] != "final" or g.get("away_score") is None:
                continue
            seen += 1
            try:
                summ = ef.fetch_summary(LEAGUE, g["event_id"])
                tb, n_s, n_g = parse_summary(summ, g["event_id"], d.isoformat(),
                                             skaters, goalies)
            except Exception as exc:
                print(f"  summary {g['event_id']} ({d}) failed: {exc}")
                continue
            if first:
                print(f"  [verify] first final {g['away']} @ {g['home']} "
                      f"({g['game_type']}): team keys {sorted(tb.get(g['home'], {}))}; "
                      f"{n_s} skater / {n_g} goalie lines")
                first = False
            if not (n_s and n_g):
                continue
            if g["game_type"] != "regular":
                pre_parsed += 1
                continue
            parsed += 1
            regular_ids.add(g["event_id"])
            # the periods (10-22, engines/nhl_periods): this season's 1st-
            # period lines and player props are graded on them. Never costs
            # the final.
            try:
                from engines import nhl_periods as _npd
                cur_periods[str(g["event_id"])] = dict(
                    _npd.parse(summ, goalie_ids=goalies.keys()), date=d.isoformat(),
                    home=str(g.get("home_id")), away=str(g.get("away_id")))
            except Exception as exc:  # noqa: BLE001
                print(f"  periods {g['event_id']} failed: {type(exc).__name__}: {exc}")
            for side in ("away", "home"):
                team_games.setdefault(g[side], []).append(g["event_id"])
            finals.append({"date": d.isoformat(), "away": g["away"], "home": g["home"],
                           "away_score": g["away_score"], "home_score": g["home_score"],
                           "extra": went_to_extra(summ, g.get("detail") or ""),
                           "away_box": tb.get(g["away"]), "home_box": tb.get(g["home"]),
                           # ids for the model — names change between
                           # seasons (Utah), ids do not.
                           "away_id": g.get("away_id"), "home_id": g.get("home_id"),
                           "away_abbr": g.get("away_abbr"), "home_abbr": g.get("home_abbr"),
                           # the line recorded for this final — what the
                           # model's weight against the market is fitted
                           # on (engines/market_blend)
                           "odds": ef.recorded_line(g.get("odds"), summ) or None})
            id_of[g["away"]], id_of[g["home"]] = g.get("away_id"), g.get("home_id")
            time.sleep(0.1)
        time.sleep(0.1)
        d += timedelta(days=1)

    if seen and not (parsed or pre_parsed):
        raise RuntimeError(f"NHL: {seen} finals seen, ZERO box scores parsed. "
                           f"Refusing to publish a league with no numbers behind it.")

    teams = team_research(finals)
    sk = skater_summaries(skaters, regular_ids)
    gk = goalie_summaries(goalies, regular_ids, team_games)
    print(f"NHL: {parsed} regular-season finals parsed ({pre_parsed} exhibition "
          f"finals parsed as a parser check, counted nowhere) -> {len(teams)} teams, "
          f"{len(sk)} skaters, {len(gk)} goalies")
    if sk:
        top = max(sk.values(), key=lambda p: p.get("sog") or 0)
        print(f"  [verify] SOG leader parsed: {top['name']} ({top['abbr']}) "
              f"{top['sog']} per game over {top['gp']} GP")
    # THE PP PROBE (10-09): which columns ESPN's skater box carried, and
    # how many parsed skater-games have power-play minutes.
    print(f"  [verify] NHL skater box columns: {sorted(SEEN_SKATER_COLUMNS)}")
    _pp_lines = [ln for rec in skaters.values() for eid, ln in rec["games"].items()
                 if eid in regular_ids]
    print(f"  [verify] NHL PP time: {sum(1 for ln in _pp_lines if ln.get('pptoi') is not None)} "
          f"of {len(_pp_lines)} regular-season skater lines carry PP minutes"
          + ("" if any(ln.get("pptoi") is not None for ln in _pp_lines) else
             " -> NOT IN THE FEED; PP columns stay blank (the NHL's own API is the fallback)"))
    if gk:
        g0 = max(gk.values(), key=lambda p: p.get("starts") or 0)
        print(f"  [verify] most starts: {g0['name']} ({g0['abbr']}) "
              f"{g0['starts']} GS, SV% {g0['sv_pct']}")

    rosters = {}
    if sk:
        for g in slate:
            for side in ("away", "home"):
                tid = g.get(f"{side}_id")
                if tid and tid not in rosters:
                    rosters[tid] = fetch_roster(tid)

    # WHO IS PLAYING (10-14, engines/availability): the roster's injury
    # tag, else ESPN's league injury list. Out / IR / LTIR leave the pool.
    from engines import availability as _av
    _feed = fetch_injury_feed() if sk else {"by_id": {}, "by_name": {}}
    _held = apply_availability(slate, sk, _feed, ROSTER_STATUS)
    print(f"  [verify] NHL injuries: {len(ROSTER_STATUS)} roster tags, "
          f"{len(_feed['by_id'])} league-list tags by id ({len(_feed['by_name'])} by name); "
          f"{_held} slate skaters held out"
          + ("" if (ROSTER_STATUS or _feed['by_id'] or _feed['by_name']) else
             " -> NO INJURY SOURCE ANSWERED: only the missed-last-game flag protects the boards"))
    for g in slate:
        for side in ("away", "home"):
            if teams.get(g[side]):
                g[f"{side}_profile"] = teams[g[side]]
            roster = rosters.get(g.get(f"{side}_id")) or {}
            pool = [p for p in sk.values() if p["team"] == g[side]
                    and (not roster or p["pid"] in roster)
                    and not _av.is_out(p.get("status"))]
            for p in pool:
                if roster.get(p["pid"]):
                    p["pos"] = roster[p["pid"]]
            pool.sort(key=lambda p: -(p.get("toi") or 0))
            g[f"{side}_skaters"] = pool[:18]
            g[f"{side}_goalies"] = sorted(
                (x for x in gk.values() if x["team"] == g[side]),
                key=lambda x: -(x.get("starts") or 0))

    # THE MODEL (engines/nhl_model): game projection + skater props,
    # fitted on last season's committed file while this one is young.
    # A model failure costs the model block, never the slate.
    model_block = None
    sim_block = None
    milestones_happened = []
    try:
        from engines import nhl_model
        for g in slate:
            id_of[g["away"]], id_of[g["home"]] = g.get("away_id"), g.get("home_id")
        prior_path = PRIOR_PATH
        prior = json.loads(prior_path.read_text()) if prior_path.exists() else {}
        _nsh = load_prior_shots(prior, prior_path)
        print(f"  [verify] NHL last-season shot attempts / chances: {_nsh} skaters"
              + ("" if _nsh else " -> none yet: run the 'NHL prior shots' workflow once so the "
                                 "attempt and chance factors can be tested"))
        # THIS season's attempts / chances from the NHL feed (10-22). Own
        # try: costs the factors' inputs tonight, never the model.
        try:
            _ncur = current_shots(skaters, REGULAR_SEASON_START, today)
            print(f"  [verify] NHL this-season skater-games with attempts: {_ncur}")
        except Exception as exc:  # noqa: BLE001
            print(f"::warning::NHL this-season shots failed: {type(exc).__name__}: {exc}")
        _npp = load_prior_pp(prior, prior_path)
        print(f"  [verify] NHL last-season PP minutes: {_npp} skaters"
              + ("" if _npp else " -> none yet: run the 'NHL prior PP minutes' workflow once "
                                 "so the PP factor can be tested"))
        if not prior:
            print("::warning::NHL model: data/nhl/prior_season.json missing - run the "
                  "'NHL prior season' workflow once. Fitting on this season alone.")
        rows = [{"date": f["date"], "home": f["home_id"], "away": f["away_id"],
                 "hs": f["home_score"], "as": f["away_score"], "extra": f.get("extra"),
                 "home_sog": (f.get("home_box") or {}).get("sog"),
                 "away_sog": (f.get("away_box") or {}).get("sog"),
                 "odds": f.get("odds"), "home_abbr": f.get("home_abbr"),
                 "away_abbr": f.get("away_abbr")}
                for f in finals if f.get("home_id") and f.get("away_id")]
        model_block = nhl_model.build(rows, prior, skaters, id_of,
                                      [g for g in slate if g.get("game_type") != "preseason"],
                                      regular_ids=regular_ids)
        if model_block:
            # the projection level learned from the graded DraftKings lines
            # (10-27); shots and assists (points = goals + assists follows)
            try:
                model_block["offered_level"] = apply_offered_level(
                    [g.get(f"{s_}_props") for g in slate for s_ in ("away", "home")], "nhl",
                    ("sog", "a"), refresh=nhl_refresh(
                        (model_block.get("skater_priors") or {}).get("sog_dispersion")))
            except Exception as exc:  # noqa: BLE001
                print(f"::warning::NHL offered level failed: {type(exc).__name__}: {exc}")
        if model_block:
            _fc = (model_block.get("goal") or {}).get("form_check") or model_block.get("form_check")
            if _fc:
                print(f"  [verify] NHL goal ratings vs this-season form: fitted k={_fc['fitted_k']} "
                      f"log loss {_fc['fitted_log_loss']} vs form k={_fc['form_k']} "
                      f"{_fc['form_log_loss']} on {_fc['n']} games -> fitted "
                      f"{(_fc['verdict'] or {}).get('verdict')} (z={(_fc['verdict'] or {}).get('z')})")
            v = model_block["validation"]
            print(f"  [verify] NHL model fit on {model_block['params'].get('fit_on')} season: "
                  f"k={model_block['params']['shrink_k']} carryover={model_block['params'].get('carryover')} "
                  f"dispersion={model_block['params'].get('dispersion')} "
                  f"home_mult={model_block['league'].get('home_mult')} "
                  f"OT home win={model_block['league'].get('tie_home_win')}")
            if v.get("n"):
                print(f"  [verify] walk-forward {v['n']} games: log loss {v['model']['log_loss']} "
                      f"vs coin {v['coin_flip']['log_loss']} vs home-rate {v['home_rate']['log_loss']}")
            from engines import market_blend as mb
            for _m in ("moneyline", "total", "spread"):
                print(f"  [verify] NHL {mb.describe(model_block.get('blend'), _m)}")
            print(f"  [verify] NHL market coverage {(model_block.get('blend') or {}).get('coverage')}")
            _sv = model_block.get("saves_validation") or {}
            for _k, _label, *_r in nhl_model.SAVE_MARKETS:
                _x = _sv.get(_k) or {}
                print(f"  [verify] {_label} (team level) n={_x.get('n')} model {_x.get('model_brier')} "
                      f"vs own-rate {_x.get('baseline_brier')} -> {(_x.get('verdict') or {}).get('verdict')}")
            print(f"  [verify] save prior {model_block.get('save_prior')}; shot NB size "
                  f"{(model_block.get('shots') or {}).get('dispersion')}")
            pv = model_block.get("props_validation") or {}
            for k, label, *_ in nhl_model.MARKETS:
                x = pv.get(k) or {}
                print(f"  [verify] {label:9s} n={x.get('n')} model {x.get('model_brier')} vs "
                      f"his-own-rate {x.get('baseline_brier')} -> "
                      f"{'BEATS' if x.get('beats_baseline') else 'does not beat'} baseline")
            _toi = model_block.get("toi") or {}
            for _fam in nhl_model.TOI_FAMILIES:
                _x = _toi.get(_fam) or {}
                print(f"  [verify] NHL ice time ({_fam}): window {_x.get('window')} fitted alpha "
                      f"{_x.get('fitted_alpha')} -> {'IN THE NUMBER' if _x.get('adopted') else 'context only'} "
                      f"({(_x.get('verdict') or {}).get('verdict')}, z={(_x.get('verdict') or {}).get('z')}, "
                      f"n={_x.get('n')})")
            for _fam in nhl_model.TOI_FAMILIES:
                _x = ((_toi.get(_fam) or {}).get("pp")) or {}
                if _x:
                    print(f"  [verify] NHL PP-weighted minutes ({_fam}): weight {_x.get('weight')} "
                          f"strength {_x.get('fitted_alpha')} coverage {_x.get('coverage')} -> "
                          f"{'IN THE NUMBER' if _x.get('adopted') else 'context only'} "
                          f"({(_x.get('verdict') or {}).get('verdict')}, "
                          f"z={(_x.get('verdict') or {}).get('z')}, n={_x.get('n')})"
                          f"{' - ' + _x['note'] if _x.get('note') else ''}")
            _sf = (model_block.get("toi") or {}).get("shots") or {}
            print(f"  [verify] NHL shot attempts / chances: coverage {_sf.get('coverage')}; league "
                  f"{_sf.get('league')}" + (f" - {_sf['note']}" if _sf.get("note") else ""))
            for _fam, _what in (("sog", "attempts -> SOG"), ("g", "chances -> goals")):
                _x = _sf.get(_fam) or {}
                if _x:
                    print(f"  [verify] NHL {_what}: fitted strength {_x.get('fitted_strength')} -> "
                          f"{'IN THE NUMBER' if _x.get('adopted') else 'context only'} "
                          f"({(_x.get('verdict') or {}).get('verdict')}, "
                          f"z={(_x.get('verdict') or {}).get('z')}, n={_x.get('n')}; brier "
                          f"{_x.get('brier_with')} vs {_x.get('brier_without')})")
            _dv = model_block.get("dvp_validation") or {}
            for _fam in ("sog", "pts"):
                _x = _dv.get(_fam) or {}
                print(f"  [verify] NHL defense-vs-position ({_fam}): "
                      f"{(_x.get('verdict') or {}).get('verdict')} z={(_x.get('verdict') or {}).get('z')} "
                      f"n={_x.get('n')} -> {'IN THE NUMBER' if _x.get('in_number') else 'context only'}")
            _t = ((model_block.get("dvp") or {}).get("stats") or {}).get("sog") or {}
            print(f"  [verify] NHL DvP table: {(model_block.get('dvp') or {}).get('of')} defenses; "
                  f"SOG to C league {(_t.get('C') or {}).get('league')} weight "
                  f"{(_t.get('C') or {}).get('weight')} reliability {(_t.get('C') or {}).get('reliability')}")
            print(f"  [verify] slate games with a projection: "
                  f"{sum(1 for g in slate if g.get('model'))} of {len(slate)}; "
                  f"with a posted moneyline: {sum(1 for g in slate if (g.get('odds') or {}).get('home_ml'))}, "
                  f"total price: {sum(1 for g in slate if (g.get('odds') or {}).get('over_price'))}")
            from engines import model_picks as mpk
            _new = mpk.log_picks("nhl", [
                {"id": g["event_id"], "date": slate_date.isoformat(), "start": g.get("start_et"),
                 "home": g["home"], "away": g["away"], "proj": g.get("model"), "odds": g.get("odds")}
                for g in slate if g.get("model") and g.get("start_et")], root=PICKS_ROOT)
            print(f"  [verify] NHL value picks logged this run: {_new}")
            # TOP PLAYS: grade from the finals parsed above, then log
            # tonight's (engines/top_plays_board). Own try: a failure costs
            # the plays, never the model or the slate.
            try:
                import top_plays_log as tpl
                from engines import top_plays_board as tpb
                _box = tpl.nhl_box_by_event(skaters)
                _g, _v = tpb.grade("nhl", lambda eid: _box.get(str(eid)), root=TOP_PLAYS_ROOT)
                _plays = tpb.select(tpl.nhl_candidates(slate, slate_date.isoformat()),
                                    model_block.get("props_validation") or {})
                _n = tpb.log_plays("nhl", _plays, root=TOP_PLAYS_ROOT)
                print(f"  [verify] NHL top plays: graded {_g}, voided {_v}; {len(_plays)} "
                      f"selected, {_n} new logged")
            except Exception as exc:  # noqa: BLE001
                print(f"::warning::NHL top plays failed: {type(exc).__name__}: {exc}")
            # PLAYER OF THE DAY, MULTI-GOAL WATCH and the MULTI-GOAL CHECK
            # (10-09, engines/edge_boards). Own try: costs these, never the
            # model or the slate.
            try:
                nhl_extra_boards(slate, model_block, skaters, slate_date.isoformat())
            except Exception as exc:  # noqa: BLE001
                print(f"::warning::NHL POTD / multi-goal boards failed: "
                      f"{type(exc).__name__}: {exc}")
            # MILESTONE WATCH (10-14, milestone_log / engines/milestones).
            # Own try: costs the watch, never the model or the slate.
            try:
                milestones_happened[:] = nhl_milestones(slate, skaters, regular_ids, today)
            except Exception as exc:  # noqa: BLE001
                print(f"::warning::NHL milestones failed: {type(exc).__name__}: {exc}")
            # THE SIMULATOR (10-22, engines/nhl_sim): links measured on last
            # season, same-game parlays graded. Own try: costs the
            # simulator, never the model or the slate.
            try:
                sim_block = nhl_sim_block(prior, model_block, skaters, id_of, regular_ids, rows,
                                          cur_periods)
            except Exception as exc:  # noqa: BLE001
                print(f"::warning::NHL simulator failed: {type(exc).__name__}: {exc}")
    except Exception as exc:  # noqa: BLE001
        print(f"::warning::NHL model failed: {type(exc).__name__}: {exc}")

    (OUT / "games.json").write_text(json.dumps({
        "model": model_block,
        "generated_at_et": now_et.strftime("%Y-%m-%d %H:%M"),
        "source": "ESPN public NHL API (scoreboard + game summaries + rosters)",
        "slate_date_et": slate_date.isoformat(),
        "phase": phase(today),
        "regular_season_start": REGULAR_SEASON_START.isoformat(),
        "regular_finals_parsed": parsed,
        "exhibition_finals_parsed": pre_parsed,
        "games": slate,
        "teams": teams,
        "goalies": gk,
        "milestones_happened": milestones_happened,
        "sim": sim_block,
    }, ensure_ascii=False, indent=2))
    print(f"NHL: wrote games.json ({slate_date}, {len(slate)} games)")
    try:
        goalie_probe(slate)
    except Exception as exc:  # noqa: BLE001 — a probe never costs the build
        print(f"  [verify] NHL goalie probe failed: {type(exc).__name__}: {exc}")


if __name__ == "__main__":
    main()
