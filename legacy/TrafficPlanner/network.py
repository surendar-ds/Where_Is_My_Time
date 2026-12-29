"""Read the included OpenStreetMap extract and find three diverse directed paths."""
import json, gzip, math, heapq
from pathlib import Path
from collections import defaultdict,Counter

raw=json.loads(gzip.decompress(Path(__file__).with_name('roads.json.gz').read_bytes()))
points={}
edges={}
graph=defaultdict(list)
streets=[]
def xy(p):
    return ((p['lon']-77.595)*108.5,(12.945-p['lat'])*111.2)

for way in raw['elements']:
    tags=way['tags']
    nodes=way['nodes']
    points.update(zip(nodes,map(xy,way['geometry'])))
    kind=tags['highway'].split('_')[0]
    streets.append((kind,nodes))
    if kind not in ('primary','secondary','tertiary','trunk','motorway'): continue
    if tags.get('motorcar',tags.get('motor_vehicle',tags.get('vehicle',tags.get('access','yes')))) in ('private','no','destination'): continue
    direction=tags.get('oneway','yes' if kind=='motorway' or tags.get('junction')=='roundabout' else 'no')
    speed,capacity={'tertiary':(22,620),'secondary':(26,800),'primary':(30,1050),'trunk':(35,1250),'motorway':(40,1400)}[kind]
    for a,b in zip(nodes,nodes[1:]):
        length=math.dist(points[a],points[b])
        for u,v in [(a,b),(b,a)]:
            if (u==a and direction=='-1') or (u==b and direction in ('yes','1','true')): continue
            edges[u,v]=(length,length*60/speed,capacity,tags.get('name','Connector'))
            graph[u].append(v)

def snap(lat,lon):
    return min(graph,key=lambda n:math.dist(points[n],xy(dict(lat=lat,lon=lon))))

start=snap(12.9166,77.6101)
end=snap(12.9365,77.6245)

def shortest(weights):
    queue=[(0,start)]
    dist={start:0}
    parent={}
    while queue:
        cost,u=heapq.heappop(queue)
        if cost!=dist[u]: continue
        if u==end:
            path=[]
            while u!=start:
                path.append((parent[u],u))
                u=parent[u]
            return path[::-1]
        for v in graph[u]:
            new=cost+edges[u,v][1]*(1+weights[u,v]*2)
            if new<dist.get(v,float('inf')):
                dist[v]=new
                parent[v]=u
                heapq.heappush(queue,(new,v))
    raise ValueError("No directed route")

paths=[]
weights=Counter()
for _ in range(12):
    path=shortest(weights)
    weights.update(path)
    if path not in paths: paths.append(path)
    if len(paths)==3: break
if __name__=='__main__':
    for path in paths:
        print(len(path),sum(edges[e][0] for e in path),sum(edges[e][1] for e in path),list(dict.fromkeys(edges[e][3] for e in path)))
    print(points[start],points[end],Counter(tuple(i for i,p in enumerate(paths) if e in p) for e in weights))
