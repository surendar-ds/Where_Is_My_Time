from backend.network import ROOT,graph,candidates,PAIRS,demand
g=graph()
paths=[candidates(g,*pair) for pair in PAIRS]
assert all(3<=len(p)<=5 for p in paths)
def insert(table,rows):
    for i in range(0,len(rows),400):
        print('INSERT INTO '+table+' VALUES '+','.join(rows[i:i+400])+';')
print("BEGIN; SET LOCAL search_path=wimt,public;")
def xy(n):
    lat,lon=g.nodes[n]['pos'];return f'{lon} {lat}'
rows=[]
for u,v,e in g.edges(data=True):
    name=e['name'].replace("'","''")
    rows.append(f"({e['id']},{u},{v},'{name}',ST_GeomFromText('LINESTRING({xy(u)},{xy(v)})',4326),{e['t0']},{e['cap']})")
insert('road_segments',rows)
print("SELECT setval(pg_get_serial_sequence('road_segments','id'),max(id)) FROM road_segments;")
print("INSERT INTO users(subject,role,synthetic) SELECT 'demo-'||i,'commuter',true FROM generate_series(1,2075) i;")
rows=[]
for i,od,mode,m,x in demand():
    p=paths[od][0];dep=f"'2026-12-28 09:{m:02d}:00+05:30'::timestamptz"
    fixed='ARRAY'+str([g.edges[e]['id'] for e in p]) if mode=='bus' else 'NULL'
    if mode!='bus' and x>=.10:continue
    rows.append(f"({i},'synthetic-{i}',{p[0][0]},{p[-1][1]},'{mode}',{dep},{dep}+interval '40 minutes',{1 if mode=='bus' else .9},{fixed})")
insert('trips(owner,request_key,origin,destination,mode,departure,deadline,probability,fixed_route)',rows)
print("INSERT INTO segment_loads(segment,bucket,background,bus_pcu) SELECT id,b,0,0 FROM road_segments CROSS JOIN generate_series('2026-12-28 08:45+05:30'::timestamptz,'2026-12-28 10:45+05:30',interval '15 minutes') b;")
print("COMMIT;")
