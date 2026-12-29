"""Service minutes from local midnight. One in-memory planner per service day."""
from dataclasses import dataclass,replace
from collections import Counter
from math import isfinite
PCU={'bike':.5,'car':1,'auto':1,'cab':1,'truck':3,'bus':3,'ambulance':1,'fire':3,'police':1}
URGENT={'ambulance','fire','police'}
def background(observed,matched_app,matched_bus):
    if not all(isfinite(x) and x>=0 for x in (observed,matched_app,matched_bus)):raise ValueError('invalid traffic input')
    return max(0,observed-matched_app-matched_bus)
def costs(t0,hour,load):
    x=(load/(hour/4))**4
    return t0*(1+.15*x),t0*(1+.75*x)
@dataclass(frozen=True)
class Trip:
    key:int
    mode:str
    depart:float
    due:float
    paths:tuple
    probability:float=1
    verified:bool=False
    credit:float=0
    booked:int=0
    def __post_init__(self):
        if self.mode not in PCU or not 0<=self.probability<=1 or not self.paths or not all(self.paths):raise ValueError('invalid request')
        if not 0<=self.depart<=self.due or not isfinite(self.due) or not 0<=self.credit<=30:raise ValueError('time or credit')
        if self.mode=='bus' and len(self.paths)!=1:raise ValueError('fixed service only')
        if self.mode in URGENT and not self.verified:raise PermissionError('unverified responder')
@dataclass(frozen=True)
class Plan:
    path:tuple
    departure:float
    minutes:float
    score:float
    slots:tuple
    extra:float=0
class Planner:
    def __init__(self,graph,pcu=None):
        self.g=graph;self.pcu=PCU|dict(pcu or {})
        if not all(isfinite(v) and v>0 for v in self.pcu.values()):raise ValueError('invalid PCU')
        self.external=Counter();self.booked=Counter();self.plans={};self.events={};self.credits={}
    def event(self,edge,start,end,penalty=None):
        if not 0<=start<end or (penalty is not None and not 0<=penalty<1e6):raise ValueError('event')
        self.events.setdefault(edge,[]).append((start,end,penalty))
    def trace(self,path,departure,weight):
        now=departure;score=0;slots=[]
        for edge in path:
            e=self.g.edges[edge];key=(edge,int(now//15))
            t,mc=costs(e['t0'],e['cap'],self.external[key]+self.booked[key]+weight)
            for start,end,penalty in self.events.get(edge,()):
                if now<end and now+t>start:
                    if penalty is None:return None
                    t+=penalty;mc+=penalty
            slots.append((key,weight));now+=t;score+=mc
        return Plan(path,departure,now-departure,score,tuple(slots))
    def weight(self,t):
        return self.pcu[t.mode]*(1 if t.mode in URGENT or t.mode=='bus' else t.probability)
    def options(self,t,now):
        priority=t.mode in URGENT
        choices=[]
        for shift in ([0] if priority or t.mode=='bus' else [0,-15,15]):
            d=t.depart+shift
            if d<now or d>=t.due:continue
            for path in t.paths:
                p=self.trace(path,d,self.weight(t))
                if p and d+p.minutes<=t.due:
                    choices.append(replace(p,score=p.minutes if priority else p.score+.4*abs(shift)))
        if not choices:return []
        fastest=min(p.minutes for p in choices)
        return sorted([replace(p,extra=p.minutes-fastest) for p in choices if p.minutes<=fastest+max(5,.15*fastest)+1e-8],key=lambda p:(p.score,p.minutes,abs(p.departure-t.depart)))
    def cancel(self,key):
        old=self.plans.pop(key,None)
        if old:
            for k,w in old.slots:self.booked[k]-=w
        return old
    def commit(self,key,p):
        self.cancel(key)
        if p:
            self.plans[key]=p
            for k,w in p.slots:self.booked[k]+=w
        return p
    def accept(self,t):
        p=self.plans[t.key]
        return self.credits.setdefault(t.key,min(30,t.credit+p.extra))
    def assign(self,t,now=0,recheck=False):
        old=self.cancel(t.key)
        try:
            opts=self.options(t,now);p=opts[0] if opts else None
            if recheck and old and p:
                keep=next((x for x in opts if x.path==old.path and x.departure==old.departure),None)
                if keep and keep.minutes-p.minutes<2:p=keep
            return self.commit(t.key,p)
        except Exception:
            self.commit(t.key,old);raise
    def batch(self,trips,now=0):
        def order(t):
            fastest=min(sum(self.g.edges[e]['t0'] for e in p) for p in t.paths)
            return (0 if t.mode in URGENT else 1 if t.mode=='bus' else 2,t.due-t.depart-fastest,-t.credit,t.booked,t.key)
        for t in sorted(trips,key=order):self.assign(t,now)
    def recheck(self,trips,now,changed=None):
        if changed is None and now%5:return
        for t in trips:
            p=self.plans.get(t.key)
            if p and p.departure>=now and (changed is None or set(p.path).intersection(changed)):
                self.assign(t,now,True)
