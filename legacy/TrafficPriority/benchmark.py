"""Keep a matched comparison with the five-route planner."""
import json
from pathlib import Path
from functools import lru_cache
from legacy import plan as old
from planner import plan
from expansion import paths
from network import edges

def minutes(d,cost):
    return sum(k*(new+(cost or 0)*(s-dst)) for s,i,dst,j,k,t,new in d['rows'])

def matched(n,p,w,m,f):
    # Shifts only affect the objective if a commuter gains at least m + cost.
    # A scheduled plan can never displace a better fixed-time alternative.
    same=plan(n,p,w,None,m,f)
    old_same=old(n,p,w,None,m,f)
    for c in (None,1,5,15):
        prior=old_same if c is None else old(n,p,w,c,m,f)
        fresh=same if c is None else plan(n,p,w,c,m,f)
        best=min((same,fresh,prior,old_same),key=lambda d: minutes(d,c))
        result=dict(best)
        result['loads']=[row+[0]*(7-len(row)) for row in best['loads']]
        result['routeOnly']=min(minutes(same,None),minutes(old_same,None))/n
        result['previous']=minutes(prior,c)/n
        yield f'{n}-{p}-{w}-{m}-{f}-{c}',result

def batch(n):
    data={}
    for p in (0,25,50,75,100):
        for w in (0,1):
            for m in (.5,1,2):
                for f in (0,1):
                    data.update(matched(n,p,w,m,f))
    return data
