"""Extend the original three-route scenario without changing its baseline."""
from collections import Counter
from functools import lru_cache
from network import paths as original, edges, shortest
import previous

def discover(routes,counts):
    # Search once at the reference demand. The marginal cost of a link with
    # total time t*(q + .15*q**5/c**4) is t*(1 + .75*(q/c)**4).
    flow=Counter()
    for path,count in zip(routes,counts):
        for e in path: flow[e]+=count
    # shortest() multiplies base cost by 1 + 2*weight.
    return shortest(Counter({e:.375*(q/edges[e][2])**4 for e,q in flow.items()}))

reference=previous.simulate(1800,100)['after']['loads']
paths=original+[discover(original,reference)]
assert len({tuple(p) for p in paths})==4
groups={}
for e in sorted(set().union(*paths)):
    key=tuple(i for i,path in enumerate(paths) if e in path)
    groups.setdefault(key,[]).append(e)
repairs={e for e in previous.groups[(0,)] if edges[e][3]=='Outer Ring Road'}

@lru_cache(None)
def model(work):
    parts=[]
    for users,links in groups.items():
        base=power=0
        for e in links:
            _,t,c,_=edges[e]
            if work and e in repairs: c/=2
            base+=t
            power+=.15*t/c**4
        parts.append((users,base,power))
    return parts

def summary(x,parts):
    times=[0.]*len(x)
    for users,base,power in parts:
        volume=sum(x[i] for i in users)
        for i in users: times[i]+=base+power*volume**4
    return dict(loads=x,times=times,average=sum(n*t for n,t in zip(x,times))/sum(x))

def improve(start,fixed,parts):
    # Try every source/destination pair. Convex costs let us binary search
    # how many volunteers to transfer instead of moving just one each round.
    load=list(start)
    while True:
        best=-1e-8
        move=None
        for i in range(len(load)):
            available=load[i]-fixed[i]
            if not available: continue
            for j in range(len(load)):
                if j==i: continue
                terms=[(sum(load[k] for k in ids),1 if j in ids else -1,b,c)
                       for ids,b,c in parts if (i in ids)!=(j in ids)]
                def change(m):
                    return sum(b*s*m+c*((q+s*m)**5-q**5) for q,s,b,c in terms)
                low,high=0,available
                while low<high:
                    mid=(low+high)//2
                    if change(mid+1)<change(mid): low=mid+1
                    else: high=mid
                saving=change(low)
                if saving<best:
                    best,move=saving,(i,j,low)
        if not move: return load
        i,j,count=move
        load[i]-=count
        load[j]+=count

# Run a second shortest-path search after the first reallocation.
four=improve(reference+[0],[0]*4,model(False))
paths.append(discover(paths,four))
assert len({tuple(p) for p in paths})==5
groups.clear()
for e in sorted(set().union(*paths)):
    key=tuple(i for i,path in enumerate(paths) if e in path)
    groups.setdefault(key,[]).append(e)
model.cache_clear()

def extend(old,work):
    parts=model(work)
    fixed=old['fixed']+[0,0]
    result={key:summary(list(old[key]['loads'])+[0,0],parts) for key in ('before','after','equal')}
    result['fixed']=fixed
    result['smart']=summary(improve(result['after']['loads'],fixed,parts),parts)
    return result

def simulate(n=1800,p=100,work=False):
    return extend(previous.simulate(n,p,work),work)

if __name__=='__main__': print(simulate())
