import json,unittest
from collections import Counter
from planner import initial,plan
from expansion import paths,edges,repairs

def check_time(flow,path,work):
    result=0
    for e in path:
        _,t,c,_=edges[e]
        if work and e in repairs:c/=2
        result+=t*(1+.15*(flow[e]*4/c)**4)
    return result

def all_times(loads,work):
    out=[]
    for row in loads:
        flow=Counter()
        for count,path in zip(row,paths):
            for e in path:flow[e]+=count
        out.append([check_time(flow,p,work) for p in paths])
    return out

class TestPilot(unittest.TestCase):
    def test_cases(self):
        with open('cases.json') as file:cases=json.load(file)
        self.assertEqual(len(cases),2400)
        self.assertEqual(cases['1800-50-0-0.5-0-1']['rows'],plan()['rows'])
        for key,data in cases.items():
            n,p,w,m,f,c=key.split('-')
            n,p,w,m,f,c=int(n),int(p),int(w),float(m),int(f),0 if c=='None' else int(c)
            start=[list(initial(v,w)) for v in ([n//4]*4 if f else [n//5,n*35//100,n//4,n//5])]
            old=all_times(start,w)
            new=all_times(data['loads'],w)
            changed=Counter()
            orig=[[0]*7 for _ in range(4)]
            final=[[0]*7 for _ in range(4)]
            b=a=0
            for s,i,d,j,num,t,u in data['rows']:
                self.assertGreater(num,0)
                orig[s][i]+=num
                final[d][j]+=num
                self.assertAlmostEqual(t,old[s][i])
                self.assertAlmostEqual(u,new[d][j])
                self.assertIn(s-d,[0,1] if c else [0])
                b+=num*t
                a+=num*(u+c*(s-d))
                self.assertLessEqual(u,t+1e-8)
                if (s,i)!=(d,j):
                    changed[s,i]+=num
                    self.assertGreaterEqual(t-u-c*(s-d),m-1e-8)
                    self.assertLessEqual(changed[s,i],start[s][i]*p//100)
            self.assertEqual(start,orig)
            self.assertLessEqual(a/n,data['previous']+1e-8)
            self.assertEqual(data['loads'],final)
            self.assertLessEqual(a/n,data['routeOnly']+1e-8)
            self.assertLessEqual(data['routeOnly'],b/n+1e-8)
