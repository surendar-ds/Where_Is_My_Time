"""Simulate a one-hour assignment, counting all cars on shared links."""
from functools import lru_cache
from network import paths,edges

groups={}
for e in set().union(*paths):
    users=tuple(i for i,path in enumerate(paths) if e in path)
    groups.setdefault(users,[]).append(e)

def model(work):
    # Edges with the same set of routes have the same flow. Sum their
    # constant and fourth-power coefficients to avoid recomputing every edge.
    result=[]
    for users,links in groups.items():
        base=power=0
        for e in sorted(links):
            _,t,c,name=edges[e]
            if work and users==(0,) and name=='Outer Ring Road': c/=2
            base+=t
            power+=0.15*t/c**4
        result.append((users,base,power))
    return result

def times(load,parts):
    minutes=[0.0]*3
    for users,base,power in parts:
        q=sum(load[i] for i in users)
        for i in users: minutes[i]+=base+power*q**4
    return minutes

def total(load,parts):
    return sum(x*t for x,t in zip(load,times(load,parts)))

@lru_cache(None)
def baseline(n,work):
    parts=model(work)
    loads=[0]*3
    for _ in range(n):
        costs=[0.0]*3
        for users,base,power in parts:
            q=sum(loads[i] for i in users)
            for i in users: costs[i]+=base+power*(q+1)**4
        loads[costs.index(min(costs))]+=1
    return tuple(loads)

def equal_split(n,fixed,parts):
    """Level route counts subject to fixed traffic. Break ties by travel time."""
    from itertools import combinations
    low, high = 0, n//3+1
    while high-low>1:
        mid=(low+high)//2
        if sum(max(mid,f) for f in fixed)<=n:
            low=mid
        else:
            high=mid
    base=[max(f,low) for f in fixed]
    eligible=[i for i,x in enumerate(base) if x==low]
    options=([x+int(i in extra) for i,x in enumerate(base)]
             for extra in combinations(eligible,n-sum(base)))
    return min(options,key=lambda loads:total(loads,parts))


def simulate(n=1800,p=50,work=False):
    if type(n)!=int or n<1 or not 0<=p<=100: raise ValueError
    parts=model(work)
    before=baseline(n,work)
    target=[x*(100-p)/100 for x in before]
    fixed=list(map(int,target))
    for i in sorted(range(3),key=lambda j:fixed[j]-target[j])[:n-round(n*p/100)-sum(fixed)]:
        fixed[i]+=1
    # Begin with the original allocation. Move one willing driver at a time,
    # only when the network's total driver-minutes decrease.
    plan=list(before)
    score=total(plan,parts)
    while True:
        best=plan
        for i in range(3):
            if plan[i]<=fixed[i]: continue
            for j in range(3):
                if i==j: continue
                trial=plan.copy()
                trial[i]-=1
                trial[j]+=1
                value=total(trial,parts)
                if value<score-1e-8:
                    score,best=value,trial
        if best is plan: break
        plan=best
    def summary(x):
        return dict(loads=x,times=times(x,parts),average=total(x,parts)/n)
    return dict(before=summary(before),after=summary(plan),equal=summary(equal_split(n,fixed,parts)),fixed=fixed)

if __name__=='__main__':
    for w in (False,True): print(simulate(work=w))
