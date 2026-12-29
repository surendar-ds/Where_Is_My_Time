"""Where Is My Time? | Review model 4.0 | Python 3.10+ | standard library.

Run: python TrafficModel.py             synthetic event replay
     python TrafficModel.py --test      regression checks
     python TrafficModel.py --example   print JSON Lines for replay
     python TrafficModel.py --stream    consume JSON Lines from stdin

One illustrative origin/destination. No live provider, vehicle control or
dispatch. All route names, arrival rates and delay coefficients are synthetic.
Do not use this program for navigation. The stream is a trusted-adapter
boundary for simulation, NOT a way to verify real emergency identities.

Events use nonnegative seconds on one consistent clock. Use Unix seconds for
a real adapter. Send a tick every five seconds even when the feed is silent.
A traffic snapshot gives link:[observed minutes, effective remaining capacity
in car equivalents for the decision window, background people exposed].
The observed time already includes current background traffic. Exclude pending
requests from this feed. Keep raw observations separate from incident overlays.
Only send incremental incident penalties absent from that observation.
Use clear to remove a restriction after confirmation. A closure never silently
reopens. Each incident ID belongs to one incident. Supply allowed routes after
independent checks of access, dimensions and service rules. Send done when a
trip exits the planning window or its load has entered the observed feed.
"""
from collections import defaultdict
from itertools import product
from math import isfinite, prod
import argparse
import json
import sys

ROADS = {"A": ("west", "merge"), "B": ("east", "merge"), "C": ("bypass",)}
LINKS = set().union(*ROADS.values())
WEIGHT = {"bike": .5, "auto": .75, "car": 1., "taxi": 1., "bus": 2.5,
          "truck": 3., "ambulance": 1., "fire": 3., "police": 1.}
SERVICES = {"ambulance", "fire", "police"}
FRESH = 30         # illustrative seconds, not an operational standard
NOTICE = 120       # trip becomes a quick request at <= 2 min notice
HORIZON = 300      # seconds ahead to include pending demand
CHANGE_COST = .5   # minutes equivalent per commuter who changes plans
MAX_EXACT = 12000  # cap the number of complete assignments searched

def number(x, low=0):
    if type(x) not in (float, int) or not isfinite(x) or x < low:
        raise ValueError("invalid numeric input")
    return x

class Model:
    def __init__(self):
        self.now = -1
        self.feed, self.incidents, self.trips = {}, {}, {}
        self.last = {}

    def apply(self, e):
        """One accepted update, one complete replan. Ignore out-of-order records."""
        t = number(e["t"])
        if t < self.now:
            raise ValueError("out-of-order event; state unchanged")
        kind = e["type"]
        if kind == "traffic":
            updates = {}
            for link, triple in e["links"].items():
                if link not in LINKS or len(triple) != 3:
                    raise ValueError("bad road observation")
                a, b, c = triple
                updates[link] = (t, number(a,.001), number(b,.001), number(c))
            self.feed.update(updates)
        elif kind == "incident":
            if e["link"] not in LINKS or e["reason"] not in ("accident","work","flood","closure"):
                raise ValueError("unknown link or restriction")
            factor = number(e.get("factor",1))
            if factor > 1:
                raise ValueError("capacity factor must be in [0,1]")
            self.incidents[e["id"]] = (e["link"], factor, number(e.get("extra",0)), e["reason"])
        elif kind == "clear":
            self.incidents.pop(e["id"],None)
        elif kind == "request":
            key, mode = e["id"], e["mode"]
            if not isinstance(key,str) or not key or key in self.trips or mode not in WEIGHT:
                raise ValueError("unknown mode or duplicate trip ID")
            if mode in SERVICES and e.get("verified") is not True:
                raise ValueError("unverified service request rejected")
            allowed = e.get("allowed", [] if mode in SERVICES else list(ROADS))
            if not isinstance(allowed,list) or not set(allowed)<=set(ROADS):
                raise ValueError("invalid route list")
            depart = t if mode in SERVICES else number(e.get("depart",t))
            people = e.get("people",1)
            if type(people)!=int or people<1:
                raise ValueError("positive integer occupancy required")
            self.trips[key] = dict(mode=mode, depart=depart, people=people,
                                   allowed=sorted(set(allowed)),quick=depart-t<=NOTICE)
        elif kind == "done":
            self.trips.pop(e["id"],None)
        elif kind != "tick":
            raise ValueError("unknown event type")
        self.now = t
        return self.replan()

    def snapshot(self):
        usable, blocked = {}, {}
        for link in sorted(LINKS):
            if link not in self.feed or self.now-self.feed[link][0]>FRESH:
                blocked[link]="missing or stale"
                continue
            _,base,cap,public=self.feed[link]
            for edge,factor,delay,reason in self.incidents.values():
                if edge==link:
                    cap*=factor
                    base+=delay
                    if not factor: blocked[link]=reason
            if cap>0: usable[link]=(base,cap,public)
        return usable,blocked

    def replan(self):
        roads,blocked=self.snapshot()
        options,waiting,unserved={},[],[]
        for k,r in sorted(self.trips.items()):
            if r["depart"]>self.now+HORIZON:
                waiting.append(k)
                continue
            choices=[a for a in r["allowed"] if all(l in roads for l in ROADS[a])]
            if choices: options[k]=choices
            else: unserved.append(k)
        urgent=[k for k in options if self.trips[k]["mode"] in SERVICES]
        normal=[k for k in options if k not in urgent]
        keys=urgent+normal
        def free(a):
            return sum(roads[l][0] for l in ROADS[a])
        # Compare to individual choices in request order. Each traveller sees
        # prior decisions and their own added load, but no future requests.
        independent={}
        used=defaultdict(float)
        for k in self.trips:
            if k not in options: continue
            weight=WEIGHT[self.trips[k]["mode"]]
            def own_time(a):
                return free(a)+sum(.15*roads[l][0]*((used[l]+weight)/roads[l][1])**4
                                   for l in ROADS[a])
            independent[k]=min(options[k],key=own_time)
            for l in ROADS[independent[k]]: used[l]+=weight
        # Evaluate both assignments at their final loads.

        def evaluate(plan):
            flow=defaultdict(float)
            for k,a in plan.items():
                for l in ROADS[a]: flow[l]+=WEIGHT[self.trips[k]["mode"]]
            # Residual congestion proxy. It is not calibrated to a real city.
            delay={l:.15*base*(flow[l]/cap)**4 for l,(base,cap,_) in roads.items()}
            eta={k:free(a)+sum(delay[l] for l in ROADS[a]) for k,a in plan.items()}
            public=sum(roads[l][2]*d for l,d in delay.items())
            # Minimise the worst responder trip, then the next worst, and so on.
            priority=tuple(sorted((eta[k] for k in urgent),reverse=True))
            person=sum(eta[k]*self.trips[k]["people"] for k in normal)
            changes=sum(self.trips[k]["people"] for k in normal
                        if self.last.get(k) in options[k] and self.last[k]!=plan[k])
            return (priority,person+public+CHANGE_COST*changes,public),eta,public

        before=evaluate(independent)

        def objective(plan):
            score,trip,public=evaluate(plan)
            # Outside an emergency, refuse delays to any pending commuter
            # or extra total delay to background traffic vs independent routing.
            if not urgent and (public>before[2]+1e-8 or
                               any(trip[k]>before[1][k]+1e-8 for k in normal)):
                return ((),float("inf"),float("inf"))
            return score

        count=prod(len(options[k]) for k in keys)
        if count<=MAX_EXACT:
            candidates=(dict(zip(keys,choice)) for choice in product(*(options[k] for k in keys)))
            best=min(candidates,key=objective)
            search="exact"
        else:
            # Bounded local search for larger prototypes, no optimality claim.
            best=independent.copy()
            score=before[0]
            for _ in range(4):
                improved=False
                for k in keys:
                    for a in options[k]:
                        trial=dict(best)
                        trial[k]=a
                        trial_score=objective(trial)
                        if trial_score<score:
                            best,score,improved=trial,trial_score,True
                if not improved: break
            search="local"
        _,eta,public=evaluate(best)
        report={}
        for k in keys:
            r=self.trips[k]
            report[k]=dict(mode=r["mode"],group="emergency" if k in urgent else
                           "quick" if r["quick"] else "scheduled",
                           usual=independent[k],planned=best[k],usual_min=round(before[1][k],3),
                           planned_min=round(eta[k],3),saved_min=round(before[1][k]-eta[k],3))
        self.last=best
        people=sum(self.trips[k]["people"] for k in normal)
        saved=sum((before[1][k]-eta[k])*self.trips[k]["people"] for k in normal)
        return dict(t=self.now,search=search,blocked=blocked,waiting=waiting,
                    unavailable=unserved,urgent_unavailable=[k for k in unserved if
                    self.trips[k]["mode"] in SERVICES],plans=report,
                    commuter_mean_saved_min=round(saved/people,3) if people else None,
                    public_extra_person_min=round(public-before[2],3),
                    commuters_worse_off=sum(self.trips[k]["people"] for k in normal
                                            if eta[k]>before[1][k]+1e-7))

def demo():
    links={"west":[5,9,10],"east":[7,8,8],"merge":[8,7,30],"bypass":[17,9,12]}
    yield dict(type="traffic",t=0,links=links)
    for i,mode in enumerate(["bus","truck","auto","taxi","car","car"]):
        yield dict(type="request",id="T"+str(i),mode=mode,people=18 if i==0 else 1,
                   t=i+1,depart=180,allowed=["A","C"] if i==0 else ["A","B","C"])
    yield dict(type="request",t=8,id="Q",mode="bike",depart=90)
    yield dict(type="incident",t=10,id="W",link="west",reason="work",factor=.6,extra=1)
    yield dict(type="request",t=12,id="AMB",mode="ambulance",verified=True,allowed=["A","B","C"])
    yield dict(type="traffic",t=15,links={**links,"east":[4,10,6]})
    yield dict(type="incident",t=16,id="X",link="merge",reason="accident",factor=0)
    yield dict(type="request",t=17,id="FIRE",mode="fire",verified=True,allowed=["A","B"])
    yield dict(type="clear",t=20,id="X")
    yield dict(type="request",t=21,id="POL",mode="police",verified=True,allowed=["A","B","C"])
    yield dict(type="done",t=22,id="AMB")
    yield dict(type="clear",t=23,id="W")
    yield dict(type="tick",t=46)

def test():
    model=Model()
    reports={e["t"]:model.apply(e) for e in demo()}
    assert reports[8]["plans"]["Q"]["group"]=="quick"
    assert reports[8]["commuters_worse_off"]==0
    assert reports[10]["public_extra_person_min"]<=0
    assert reports[8]["plans"]["T0"]["group"]=="scheduled"
    assert reports[12]["plans"]["AMB"]["saved_min"]>=0
    assert reports[15]["plans"]["AMB"]["planned"]=="B"
    assert reports[15]["plans"]["AMB"]["saved_min"]>0
    assert reports[15]["commuters_worse_off"]>0
    assert all(x["planned"]=="C" for x in reports[16]["plans"].values())
    assert reports[17]["urgent_unavailable"]==["FIRE"]
    assert "FIRE" in reports[20]["plans"] and "POL" in reports[21]["plans"]
    assert "AMB" not in reports[22]["plans"]
    assert not reports[46]["plans"] and len(reports[46]["blocked"])==4
    for event in [dict(type="request",id="fake",mode="police",t=47),
                  dict(type="tick",t=1)]:
        try:model.apply(event)
        except ValueError:pass
        else:raise AssertionError("bad event accepted")
    for i in range(10):
        model.apply(dict(type="request",id=str(i),mode="bike",t=47))
    r=model.apply({**next(demo()),"t":48})
    assert r["search"]=="local"
    print("Passed: replay, quick trips, priority, access, incidents, expiry, rejection, local search.")

def main():
    args=argparse.ArgumentParser(description=__doc__.splitlines()[0])
    modes=args.add_mutually_exclusive_group()
    for name in ["example","stream","test"]:
        modes.add_argument("--"+name,action="store_true")
    opts=args.parse_args()
    model=Model()
    if opts.test: return test()
    if opts.stream:
        for line in sys.stdin:
            try:
                event=json.loads(line.lstrip("\ufeff"))
                if not isinstance(event,dict):raise ValueError("expected an object")
                result=model.apply(event)
            except (TypeError,KeyError,ValueError,OverflowError) as exc:
                result={"error":str(exc)}
            print(json.dumps(result),flush=True)
        return
    for e in demo():
        if opts.example:
            print(json.dumps(e))
            continue
        r=model.apply(e)
        if e["t"]<8:continue
        print(f"\n+{e['t']:2}s {e['type']} {e.get('id','')} | {r['search']} | unavailable {r['unavailable']}")
        for k,x in r["plans"].items():
            if x["group"]!="scheduled":
                print(f" {k:5} {x['usual']} {x['usual_min']:6.2f} -> {x['planned']} {x['planned_min']:6.2f} min")
        print(" Commuter mean saved (min):",r["commuter_mean_saved_min"],
              "| Public added (person-min):",r["public_extra_person_min"],
              "| Commuters slower:",r["commuters_worse_off"])

if __name__=="__main__": main()
