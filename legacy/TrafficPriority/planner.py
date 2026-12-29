"""Four 15-minute demand buckets. Assign groups, then verify every cohort."""
from functools import lru_cache
from expansion import model
from engine import summary
from previous import baseline

@lru_cache(None)
def initial(n,work):
    # Scale the hourly rate and round to whole drivers using largest remainders.
    raw=baseline(n*4,work)
    x=[v//4 for v in raw]+[0]*4
    for i in sorted(range(3),key=lambda i:-(raw[i]%4))[:n-sum(x)]: x[i]+=1
    return tuple(x)

@lru_cache(50000)
def times(x,work):
    return summary([4*v for v in x],model(work))['times']

def plan(n=1800,share=50,work=False,cost=1,minimum=0.5,flat=False):
    sizes=[n//4]*4 if flat else [n//5,n*35//100,n//4,n//5]
    assert sum(sizes)==n
    loads=[list(initial(v,work)) for v in sizes]
    before=[times(tuple(row),work) for row in loads]
    # Each [slot, route] cohort may stay or be split once per driver.
    remaining=[[v*share//100 for v in row] for row in loads]
    staying=[row.copy() for row in loads]
    incoming=[{} for _ in loads]

    def evaluate(src,dst,moves):
        slots={src,dst}
        trial={s:loads[s].copy() for s in slots}
        for i,j,count in moves:
            trial[src][i]-=count
            trial[dst][j]+=count
        new={s:times(tuple(trial[s]),work) for s in slots}
        for s in slots:
            for i,num in enumerate(staying[s]):
                if num and new[s][i]>before[s][i]+1e-9: return
            for (origin,i,j) in incoming[s]:
                if new[s][j]+(cost if origin!=s else 0)+minimum>before[origin][i]+1e-9: return
        penalty=cost if src!=dst else 0
        for i,j,count in moves:
            if new[dst][j]+penalty+minimum>before[src][i]+1e-9: return
        gain=sum(sum(v*t for v,t in zip(loads[s],times(tuple(loads[s]),work))) -
                 sum(v*t for v,t in zip(trial[s],new[s])) for s in slots)
        return gain-penalty*sum(m[2] for m in moves)

    def search(pairs):
        for batch in (8,2,1):
            while True:
                best=1e-7
                choice=None
                for src,dst in pairs:
                    donors=[i for i,r in enumerate(remaining[src]) if r>=batch]
                    for j in range(7):
                        eligible=[i for i in donors if (src!=dst or i!=j) and
                                  before[src][i]>=times(tuple(loads[dst]),work)[j]+minimum+(cost if src!=dst else 0)-1e-8]
                        # Joint transfers can clear shared bottlenecks.
                        for mask in range(1,1<<len(eligible)):
                            moves=[(i,j,batch) for k,i in enumerate(eligible) if mask>>k&1]
                            candidates=[moves]
                            if len(moves)==2 and src==dst:
                                for a,b in [(0,1),(1,0)]:
                                    i=moves[a][0]
                                    for factor in (2,3,4,5,8):
                                        if remaining[src][i]>=factor*batch:
                                            candidates.append([(i,j,factor*batch),moves[b]])
                            for trial in candidates:
                                gain=evaluate(src,dst,trial)
                                if gain and gain>best:
                                    best=gain
                                    choice=src,dst,trial
                if not choice: break
                src,dst,moves=choice
                for i,j,count in moves:
                    remaining[src][i]-=count
                    staying[src][i]-=count
                    loads[src][i]-=count
                    loads[dst][j]+=count
                    key=src,i,j
                    incoming[dst][key]=incoming[dst].get(key,0)+count

    same=[(s,s) for s in range(4)]
    search(same)
    route_only=sum(sum(x*t for x,t in zip(row,times(tuple(row),work))) for row in loads)/n
    if cost is not None:
        search([(s,s-1) for s in range(1,4)])
        search(same)
    rows=[]
    after=[times(tuple(row),work) for row in loads]
    for s,row in enumerate(staying):
        groups=[(s,i,i,v) for i,v in enumerate(row) if v]
        groups+=[(*key,v) for key,v in incoming[s].items()]
        for origin,i,j,num in groups:
            rows.append([origin,i,s,j,num,before[origin][i],after[s][j]])
    return dict(rows=rows,routeOnly=route_only,loads=loads)

if __name__=='__main__':
    for n in (1200,1800,2400,3000):
        a=plan(n)
        print(n,a['routeOnly'],sum(r[4]*r[5] for r in a['rows'])/n,sum(r[4]*r[6] for r in a['rows'])/n,sum(r[4] for r in a['rows'] if r[0]!=r[2]))
        if n==1800:print(a)
