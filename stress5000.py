"""Run from the WhereIsMyTime directory: python stress5000.py
Synthetic stress test. No server, GPS, or real dispatch. Python 3.11+ and NetworkX.
"""
import argparse, csv, heapq, random
from collections import Counter,defaultdict,deque
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from statistics import mean
from backend.network import graph, candidates, PAIRS
from backend.routing.policy import Planner,Trip,PCU,URGENT,costs

def scenario(args):
    seed,share,policy,disrupt,flex=args
    rng=random.Random(seed)
    g=graph()
    paths=[tuple(candidates(g,*p)) for p in PAIRS]
    def shared(name):
        return Counter(e for pp in paths for p in pp for e in p if g.edges[e]['name']==name).most_common(1)[0][0]
    events=[(shared('Outer Ring Road'),555,615,3),(shared('Hosur Road'),577,602,6)] if disrupt else []
    trips={};users=set();flexible=set();queue=[]
    for i in range(4997):
        od=rng.choices(range(6),[550,475,350,250,200,250])[0]
        mode=rng.choices(['bike','car','auto','cab','bus','truck'],[37,30,12,10,5,6])[0]
        d=540+rng.randrange(90)
        enrolled=rng.random()*100<share and mode!='bus'
        can_wait=rng.random()*100<flex
        if enrolled:
            users.add(i)
            if can_wait:flexible.add(i)
        t=Trip(i,mode,d,d+40,paths[od][:1] if mode=='bus' else paths[od],booked=i)
        trips[i]=t
        # Same-minute calls ordered by priority, then slack. No booking-order advantage except ties.
        slack=40-sum(g.edges[e]['t0'] for e in t.paths[0])
        queue.append((d,1 if mode=='bus' else 2,slack,i))
    for i,(mode,od,d) in enumerate([('ambulance',1,577),('fire',2,588),('police',0,604)],4997):
        trips[i]=Trip(i,mode,d,d+40,paths[od],verified=True)
        queue.append((d,0,0,i))
    planner=Planner(g);plan={};fallback=0
    if events:planner.event(*events[0])
    announced=False
    for d,priority,slack,i in sorted(queue):
        if events and d>=577 and not announced:
            planner.event(*events[1]);announced=True
            # Reconsider only flexible app cars that have not departed yet.
            for j in sorted(flexible):
                if j in plan and plan[j].departure>d and events[1][0] in plan[j].path:
                    r=planner.assign(trips[j],d,True)
                    if r:plan[j]=r
                    else:planner.commit(j,plan[j])
        t=trips[i];w=PCU[t.mode]
        if policy!='independent' and i in users:
            # Current engine scores at original/+15 min. Fixed users have only one departure.
            if policy=='flex' and i in flexible:
                p=planner.assign(t,d)
            else:
                opts=[planner.trace(path,d,w) for path in t.paths]
                fastest=min(x.minutes for x in opts)
                feasible=[x for x in opts if x.minutes<=min(40,fastest+max(5,.15*fastest))]
                p=planner.commit(i,min(feasible,key=lambda x:x.score,default=None))
            if p:plan[i]=p;continue
            fallback+=1
        # Independent users take the current quickest predicted route. Buses have a single path.
        p=min((planner.trace(path,d,w) for path in t.paths),key=lambda x:x.minutes)
        plan[i]=planner.commit(i,p)
    assert len(plan)==5000
    # Causal replay: count prior 15 minutes of actual entries per directed link.
    # Includes current PCU, no future traffic. Each vehicle advances exactly one edge per event.
    heap=[(p.departure,0 if trips[i].mode in URGENT else 1,i,0) for i,p in plan.items()]
    heapq.heapify(heap)
    history=defaultdict(deque);load=Counter();arrival={}
    while heap:
        now,rank,i,k=heapq.heappop(heap)
        p=plan[i];mode=trips[i].mode
        if k==len(p.path):arrival[i]=now;continue
        edge=p.path[k];e=g.edges[edge];q=history[edge]
        while q and q[0][0]<=now-15:load[edge]-=q.popleft()[1]
        q.append((now,PCU[mode]));load[edge]+=PCU[mode]
        duration=costs(e['t0'],e['cap'],load[edge])[0]
        for link,start,end,delay in events:
            if edge==link and start<=now<end:duration+=delay
        heapq.heappush(heap,(now+duration,rank,i,k+1))
    assert len(arrival)==5000
    for i,t in trips.items():
        assert plan[i].path in t.paths
        if t.mode=='bus':assert plan[i].path==t.paths[0]
        if plan[i].departure!=t.depart:assert i in flexible and policy=='flex' and plan[i].departure==t.depart+15
    return [(t.mode,i in users,plan[i].departure-t.depart,arrival[i]-t.depart) for i,t in trips.items()],fallback

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--seed',type=int,default=731)
    a.add_argument('--flex',type=int,default=50,choices=range(101),metavar='0..100')
    a.add_argument('--workers',type=int,default=2,choices=range(1,10))
    a.add_argument('--output',default='stress_results.csv')
    args=a.parse_args()
    jobs=[(args.seed,0,'independent',True,args.flex)]+[(args.seed,p,policy,True,args.flex) for p in (10,30,50,100) for policy in ('fixed','flex')]
    rows=[]
    with ProcessPoolExecutor(args.workers) as pool:
        for job,(data,fail) in zip(jobs,pool.map(scenario,jobs)):
            if job[2]=='independent':base=data
            assert all(d[0]==b[0] for d,b in zip(data,base))
            for key in ['regular','app','other','bus','bike','car','auto','cab','truck','ambulance','fire','police']:
                ix=[i for i,(m,user,_,_) in enumerate(data) if (key==m or key=='regular' and m not in URGENT or key=='app' and user or key=='other' and not user and m not in URGENT)]
                if not ix:continue
                elapsed=[data[i][3] for i in ix]
                gains=[base[i][3]-data[i][3] for i in ix]
                waits=[data[i][2] for i in ix]
                row=dict(seed=args.seed,share=job[1],policy=job[2],flex_pct=args.flex,group=key,n=len(ix),shifted=sum(x>0 for x in waits),before=round(mean(base[i][3] for i in ix),4),driving=round(mean(elapsed)-mean(waits),4),elapsed=round(mean(elapsed),4),saved=round(mean(gains),4),saved5=sum(x>=5 for x in gains),slower=sum(x< -1e-6 for x in gains),missed40=sum(x>40 for x in elapsed),worst5avg=round(mean(sorted(elapsed,reverse=True)[:(len(ix)+19)//20]),3),fallback_total=fail)
                rows.append(row)
                if key=='regular':print(job[1],job[2],row,flush=True)
    with Path(args.output).open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
if __name__=='__main__':main()
