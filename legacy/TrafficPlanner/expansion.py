"""Find alternative corridors using the previous model's peak link volumes."""
from collections import Counter
from functools import lru_cache
from network import edges,shortest
from engine import paths as first_five, repairs
from legacy import plan as reference_plan

paths=list(first_five)
flow=Counter()
for path,v in zip(paths,reference_plan(3000,50,False,None)['loads'][1]):
    for edge in path: flow[edge]+=4*v
weights=Counter({e:.375*(q/edges[e][2])**4 for e,q in flow.items()})
for _ in range(2):
    alternative=shortest(weights)
    assert alternative not in paths
    paths.append(alternative)
    weights.update(alternative)

groups={}
for e in sorted(set().union(*paths)):
    key=tuple(i for i,path in enumerate(paths) if e in path)
    groups.setdefault(key,[]).append(e)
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
