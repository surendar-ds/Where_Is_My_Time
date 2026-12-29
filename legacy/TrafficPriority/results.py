"""Export matched scenarios. All times include the chosen schedule cost."""
import csv,json
from benchmark import minutes
with open('cases.json') as f:data=json.load(f)
with open('results.csv','w',newline='') as f:
    out=csv.writer(f)
    out.writerow('cars participation_percent roadworks minimum_saving flat_demand schedule_cost original_minutes five_route_minutes chosen_minutes saved_pct_original saved_pct_five_routes shifted_drivers'.split())
    for key,d in data.items():
        n,p,w,m,flat,c=key.split('-')
        original=sum(r[4]*r[5] for r in d['rows'])/int(n)
        selected=minutes(d,None if c=='None' else int(c))/int(n)
        old=d['previous']
        out.writerow([n,p,w,m,flat,c,original,old,selected,100*(1-selected/original),100*(1-selected/old),sum(r[4] for r in d['rows'] if r[0]!=r[2])])
