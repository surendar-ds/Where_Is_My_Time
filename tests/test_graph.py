import unittest
from backend.network import graph,PAIRS,candidates,demand
class Network(unittest.TestCase):
    def test_demand(self):
        self.assertEqual(list(demand()),list(demand()))
    def test_routes(self):
        g=graph()
        for pair in PAIRS:
            ps=candidates(g,*pair)
            self.assertEqual(len(set(ps)),4)
            for p in ps:
                self.assertTrue(all(a[1]==b[0] for a,b in zip(p,p[1:])))
                self.assertTrue(all(g.edges[e]['cap']>0 and g.edges[e]['t0']>0 for e in p))
