import gzip,json,math,random
from pathlib import Path
from collections import Counter
import networkx as nx
ROOT=Path(__file__).resolve().parents[1]
PLACES=[(12.9166,77.6101),(12.9365,77.6245),(12.9176,77.6229),(12.9245,77.6201),(12.9108,77.6253),(12.925,77.6087),(12.943,77.6019)]
PAIRS=[(0,1),(4,1),(2,6),(3,1),(0,3),(5,1)]
def graph():
    g=nx.DiGraph()
    with gzip.open(ROOT/'data/roads.json.gz') as f:
        ways=json.load(f)['elements']
    for way in ways:
        t=way['tags'];typ=t['highway'].split('_')[0]
        limits={'tertiary':(22,620),'secondary':(26,800),'primary':(30,1050),'trunk':(35,1250),'motorway':(40,1400)}
        if typ not in limits or next((t[k] for k in ['motorcar','motor_vehicle','vehicle','access'] if k in t),'yes') in ('private','no','destination'):continue
        speed,cap=limits[typ]
        one=t.get('oneway','yes' if typ=='motorway' or t.get('junction')=='roundabout' else 'no')
        ns=list(zip(way['nodes'],[(p['lat'],p['lon']) for p in way['geometry']]))
        for (a,p),(b,q) in zip(ns,ns[1:]):
            km=math.hypot((p[0]-q[0])*111.2,(p[1]-q[1])*108.5)
            if not km or a==b:continue
            g.add_node(a,pos=p);g.add_node(b,pos=q)
            for u,v in ((a,b),(b,a)):
                if (u==a and one=='-1') or (u==b and one in ('yes','true','1')):continue
                g.add_edge(u,v,km=km,t0=km*60/speed,cap=cap,name=t.get('name','Connector'))
    for i,e in enumerate(sorted(g.edges),1):g.edges[e]['id']=i
    return g
def candidates(g,a,b):
    def snap(p):
        return min((n for n in g if g.out_degree(n)),key=lambda n:math.dist(g.nodes[n]['pos'],p))
    src,dst=snap(PLACES[a]),snap(PLACES[b])
    freq=Counter();out=[]
    for _ in range(20):
        ns=nx.shortest_path(g,src,dst,weight=lambda u,v,e:e['t0']*(1+2*freq[u,v]))
        p=tuple(zip(ns,ns[1:]));freq.update(p)
        if all(sum(g.edges[e]['km'] for e in set(p)-set(q))>.16 for q in out):out.append(p)
        if len(out)==4:break
    return out
def demand(n=2075,seed=731):
    rng=random.Random(seed)
    for i in range(n):
        yield (i+1,rng.choices(range(6),[550,475,350,250,200,250])[0],rng.choices(['bike','car','auto','cab','bus','truck'],[37,30,12,10,5,6])[0],rng.randrange(60),rng.random())
