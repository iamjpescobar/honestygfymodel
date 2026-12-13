"""
Yards per carry / per target shrunk toward the league (12-13) — the same
measured normal-normal prior as yards per attempt, and only shipped because
it PREDICTS BETTER walk-forward. This test re-runs that walk-forward on the
2025 logs in the repo (data/nfl/prior_logs.json): every week predicted from
earlier weeks only, the prior refitted on those weeks, actual volume used so
only the RATE is judged.

Plain script — exits non-zero on failure. No network.

Negative controls, confirmed red by exit code when written (rule 4):
  - the projection using raw ypc -> "a 3-carry 15-yards-a-carry back is not
    projected off 15" fails
  - shrink_rate returning the raw rate -> "shrunk beats raw walk-forward"
    fails
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
sys.path.insert(0, str(ROOT))
from engines import nfl_projection as npj  # noqa: E402
import nfl_precompute as npc  # noqa: E402

fails = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


logs = json.loads((ROOT / "data" / "nfl" / "prior_logs.json").read_text())["logs"]

# --- the fits ---------------------------------------------------------------
fit = npc.skill_rate_priors(logs)["rate_priors"]
check("the nightly fit on 2025 is the shipped fallback",
      all(abs(fit[k][0] - npj.RATE_PRIOR_2025[k][0]) < 0.01
          and abs(fit[k][1] - npj.RATE_PRIOR_2025[k][1]) < 1 for k in ("ypc", "ypt")))
check("nothing to fit -> nothing shipped", npc.skill_rate_priors({}) == {})
check("shrink math: n = k lands half-way", abs(npj.shrink_rate(6.0, 100, (4.0, 100)) - 5.0) < 1e-9)
check("no evidence -> the league rate", npj.shrink_rate(15.0, 0, (4.36, 278)) == 4.36)

# --- the projection reads it ------------------------------------------------
team = {"carries_pg": 26.0, "targets_pg": 33.0}
league = {"ypc": 4.2, "yards_per_target": 7.8, "catch_rate": 0.65}
hot = {"role": "RB", "gp": 1, "carry_share": 0.12, "ypc": 15.0, "tot": {"car": 3}}
p = npj.project_player(hot, team, {}, league, 22.0)
check("a 3-carry 15-yards-a-carry back is not projected off 15",
      p["ypc_adj"] < 4.6 and p["ypc_raw"] == 15.0 and p["ypc_n"] == 3)
p2 = npj.project_player(hot, team, {}, dict(league, rate_priors={"ypc": [4.0, 10.0]}), 22.0)
check("the nightly's own fit is used when the file carries it",
      abs(p2["ypc_adj"] - round((15 * 3 + 4.0 * 10) / 13, 2)) < 0.011)
wr = {"role": "REC", "gp": 12, "target_share": 0.25, "yards_per_target": 9.0, "catch_rate": 0.7,
      "yards_per_target_n": 110.0}
pw = npj.project_player(wr, team, {}, league, 22.0)
check("a 110-target receiver keeps most of his own rate (9.0 -> ~8.4)",
      8.2 < pw["ypt_adj"] < 8.6)


# --- walk-forward: shrunk must beat raw ---------------------------------------
def walk(sec, nk, min_n):
    P = []
    for r in logs.values():
        gs = sorted([(g["week"], g[sec]) for g in r["games"].values()
                     if (g.get(sec) or {}).get(nk) and g.get("week")], key=lambda x: x[0])
        if gs:
            P.append(gs)
    err = {"raw": 0.0, "shrunk": 0.0}
    for w in range(4, 19):
        past_logs = {}
        for i, gs in enumerate(P):
            past = {str(j): {sec: b} for j, (wk, b) in enumerate(gs) if wk < w}
            if past:
                past_logs[str(i)] = {"games": past}
        pr = npc.rate_prior(past_logs, sec, nk, "yds", min_n)
        if not pr:
            continue
        for gs in P:
            past = [b for wk, b in gs if wk < w]
            now = [b for wk, b in gs if wk == w]
            if not past or not now:
                continue
            n = sum(b[nk] for b in past)
            y = sum((b.get("yds") or 0) for b in past) / n
            b = now[0]
            for name, rate in (("raw", y), ("shrunk", npj.shrink_rate(y, n, pr))):
                err[name] += (b[nk] * rate - (b.get("yds") or 0)) ** 2
    return err


for sec, nk, mn, label in (("rushing", "att", 40, "rushing"), ("receiving", "tgt", 30, "receiving")):
    e = walk(sec, nk, mn)
    check(f"{label}: shrunk beats raw walk-forward on 2025 (squared error "
          f"{e['shrunk']:.0f} < {e['raw']:.0f})", e["shrunk"] < 0.95 * e["raw"])

if fails:
    print(f"\n{len(fails)} failed")
    sys.exit(1)
print("\nall ok")
