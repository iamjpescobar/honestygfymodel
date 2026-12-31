"""12-30: which board filters close the gap to the price? Every DK leg priced
-500..-200 saved in data/props/<lg>/, graded from data/props/graded/<lg>.json,
bucketed by grade / hit-rate window / projection minus line. Prints hit vs the
price's implied chance. Hit rates come from the nights the site saved (close
to the cards' chips, not identical). Run: python -B filters_probe.py"""
import json, glob, sys, math
from collections import defaultdict
sys.path.insert(0,'app')
from engines import book_props as bp
def imp(o): return 100/(o+100) if o>0 else abs(o)/(abs(o)+100)
OUT=[]
for lg in ("nba","nhl"):
    G=json.load(open(f'data/props/graded/{lg}.json'))
    act={}; letter={}; hist=defaultdict(list); seen=set()
    for r in G:
        if len(r)<13 or r[12] is None: continue
        st=r[3].rstrip('*'); k=(str(r[1]),str(r[2]),st)
        act[k]=float(r[12])
        if not str(r[3]).endswith('*') and r[10]: letter[k]=r[10]
        kk=(str(r[2]),st,r[0],str(r[1]))
        if kk not in seen: seen.add(kk); hist[(str(r[2]),st)].append((r[0],float(r[12])))
    for v in hist.values(): v.sort()
    done=set()
    for f in sorted(glob.glob(f'data/props/{lg}/*.json')):
        d=f.split('/')[-1][:10]
        for eid,e in json.load(open(f)).items():
            bd=bp.board([{eid:e}])
            mus={(str(o[0]),o[1]):o[6] for o in e.get('ours') or [] if len(o)>6 and o[6] is not None}
            for (pid,st),mu in mus.items():
                a=act.get((eid,pid,st))
                if a is None: continue
                bk=bp.lookup(bd,lg,pid,st)
                if not bk: continue
                rungs=dict(bk.get('ladder') or {})
                if bk.get('line') is not None and bk.get('over') is not None: rungs[bk['line']]=bk['over']
                prev=[x for dd,x in hist[(pid,st)] if dd<d]
                for ln,pr in rungs.items():
                    if pr is None or not (-500<=pr<=-200): continue
                    kk=(eid,pid,st,float(ln))
                    if kk in done: continue
                    done.add(kk); ln=float(ln)
                    def hr(n):
                        p=prev[-n:] if n else prev
                        return sum(x>ln for x in p)/len(p) if len(p)>=5 else None
                    OUT.append(dict(lg=lg,st=st,ln=ln,pr=pr,mu=float(mu),under=float(mu)-ln,
                        letter=(letter.get((eid,pid,st)) or '')[:1],l5=hr(5),l10=hr(10),l20=hr(20),ssn=hr(0),y=a>ln))
def rep(name,rows):
    if len(rows)<80: print(f"  {name:38s} n={len(rows):5d} (too few)"); return
    h=sum(r['y'] for r in rows)/len(rows); p=sum(imp(r['pr']) for r in rows)/len(rows)
    print(f"  {name:38s} n={len(rows):5d} hit {100*h:5.1f}%  price says {100*p:5.1f}%  diff {100*(h-p):+5.1f}")
for lg in ("nba","nhl"):
    R=[r for r in OUT if r['lg']==lg]; print("==",lg)
    rep("all -500..-200",R)
    for w in ("l5","l10","l20","ssn"):
        for lo,hi in ((0,.5),(.5,.7),(.7,.8),(.8,1.01)):
            rep(f"{w} {int(lo*100)}-{int(min(hi,1)*100)}%",[r for r in R if r[w] is not None and lo<=r[w]<hi])
        rep(f"{w} missing (<5 games)",[r for r in R if r[w] is None])
    for L in "ABCDF": rep(f"grade {L}",[r for r in R if r['letter']==L])
    for lo,hi in ((-99,0),(0,1),(1,2),(2,3),(3,4),(4,99)): rep(f"proj minus line {lo}..{hi}",[r for r in R if lo<=r['under']<hi])
    good=[r for r in R if r['letter']!='D' and r['under']>0 and (r['l10'] is None or r['l10']>=.5)]
    rep("COMBO: not D, proj>line, L10>=50%",good)
    good2=[r for r in good if r['l10'] is not None and r['l10']>=.7]
    rep("COMBO + L10>=70%",good2)
    good3=[r for r in good if r['l20'] is not None and r['l20']>=.8]
    rep("COMBO + L20>=80%",good3)
json.dump(OUT,open('/tmp/filters_probe_legs.json','w'))
print("== nhl by stat, projection minus line")
for st in ("sog", "pts"):
    for lo, hi in ((0, .5), (.5, 1), (1, 1.5), (1.5, 99)):
        rep(f"{st} proj minus line {lo}..{hi}",
            [r for r in OUT if r['lg'] == 'nhl' and r['st'] == st and lo <= r['under'] < hi])
