"""Synthetic fixed point approximation. Assignment-time and replay are separate."""
from backend.network import graph,PAIRS,candidates,demand
from backend.routing.policy import Planner,Trip,PCU
from collections import Counter
from statistics import mean
import sys,csv
g=graph();paths=[tuple(candidates(g,*pair)) for pair in PAIRS]
data=list(demand())
def replay(items):
    # All synthetic vehicles show up. Each iteration uses the preceding entry-time estimates.
    p=Planner(g);times={};stable=False
    for _ in range(12):
        load=Counter()
        for i,(mode,route,d) in items.items():
            plan=p.trace(route,d,0)
            times[i]=plan.minutes
            for key,_ in plan.slots:load[key]+=PCU[mode]
        if load==p.external:
            stable=True;break
        p.external=load
    return times,load,stable
initial={i:(mode,paths[od][0],540+m) for i,od,mode,m,x in data}
before,_,stable0=replay(initial)
writer=csv.writer(sys.stdout,lineterminator='\n')
writer.writerow(['share','app','buses','bus_changes','unserved_fallback','shifted','before','after','app_saved','nonapp_saved','slower','saved5','deadline_misses','replay_stable'])
for pct in [1,5,10,30,50]:
    requests=[Trip(i,mode,540+m,580+m,paths[od],.9,booked=i) for i,od,mode,m,x in data if mode!='bus' and x<pct/100]
    ids={t.key for t in requests}
    fixed={i:v for i,v in initial.items() if i not in ids}
    planner=Planner(g)
    _,planner.external,stable1=replay(fixed)
    planner.batch(requests,510)
    chosen=initial.copy()
    for i,p in planner.plans.items():chosen[i]=(initial[i][0],p.path,p.departure)
    after,_,stable2=replay(chosen)
    buses=[i for i in initial if initial[i][0]=='bus']
    assert all(initial[i]==chosen[i] for i in fixed)
    avg=lambda vals:round(mean(vals),4)
    writer.writerow([pct,len(ids),len(buses),sum(initial[i]!=chosen[i] for i in buses),len(ids)-len(planner.plans),sum(chosen[i][2]!=initial[i][2] for i in ids),avg(before.values()),avg(after.values()),avg(before[i]-after[i] for i in ids),avg(before[i]-after[i] for i in fixed),sum(after[i]>before[i]+1e-6 for i in initial),sum(after[i]<=before[i]-5 for i in initial),sum(chosen[i][2]+after[i]>initial[i][2]+40 for i in ids),stable0 and stable1 and stable2])
