from backend.routing.policy import *
import unittest,networkx as nx
class Policy(unittest.TestCase):
    def setUp(self):
        g=nx.DiGraph();self.a=((1,2),(2,3));self.b=((1,3),)
        for e in self.a:g.add_edge(*e,t0=3,cap=100)
        g.add_edge(1,3,t0=8,cap=100)
        self.p=Planner(g);self.t=Trip(1,'car',540,580,(self.a,self.b))
    def test_cost(self):
        self.assertEqual(costs(10,100,25),(11.5,17.5))
        self.assertEqual(background(40,9,3),28)
    def test_entry(self):
        t=replace(self.t,depart=554,probability=.4)
        p=self.p.assign(t,554)
        self.assertEqual([k[1] for k,w in p.slots],[36,37])
        self.assertEqual(self.p.booked[(self.a[1],37)],.4)
    def test_emergency(self):
        with self.assertRaises(PermissionError):replace(self.t,mode='fire')
        t=replace(self.t,mode='fire',key=2,verified=True)
        self.p.batch([self.t,t]);self.assertEqual(list(self.p.plans),[2,1])
    def test_bus(self):
        with self.assertRaises(ValueError):replace(self.t,mode='bus')
        t=replace(self.t,mode='bus',paths=(self.a,))
        self.p.assign(t);self.p.event(self.a[0],520,590)
        self.p.recheck([t],523,{self.a[0]})
        self.assertNotIn(t.key,self.p.plans)
    def test_shift(self):
        for e in self.a+self.b:self.p.external[(e,36)]=60
        self.assertEqual(self.p.assign(self.t,540).departure,555)
        self.assertEqual(self.p.assign(replace(self.t,due=550),510).departure,525)
    def test_deadline(self):
        self.assertIsNone(self.p.assign(replace(self.t,due=541),540))
    def test_credit(self):
        self.p.batch([self.t,replace(self.t,key=2,credit=4,booked=9)])
        self.assertEqual(list(self.p.plans),[2,1])
    def test_release(self):
        self.p.assign(self.t);self.p.assign(self.t);self.p.cancel(1);self.p.cancel(1)
        self.assertAlmostEqual(sum(self.p.booked.values()),0)
    def test_incident(self):
        self.p.assign(self.t);self.p.event(self.a[0],510,600)
        self.p.recheck([self.t],522,{self.a[0]})
        self.assertEqual(self.p.plans[1].path,self.b)
    def test_detour(self):
        self.p.g.edges[1,3]['t0']=14
        self.assertTrue(all(p.path==self.a for p in self.p.options(self.t,520)))
    def test_works(self):
        self.p.event(self.a[0],530,570,6)
        self.assertEqual(self.p.assign(self.t,540).path,self.b)
