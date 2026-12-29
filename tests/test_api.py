from fastapi.testclient import TestClient
from backend import api
import unittest
from unittest.mock import patch
class Api(unittest.TestCase):
    def setUp(self):
        self.c=TestClient(api.app)
        for d in (api.limits,api.sessions,api.codes,api.trips,api.reports):d.clear()
        api.planner=api.Planner(api.g)
        self.b=dict(mode='car',journey=0,now=540,departure=540,deadline=590,key='ride')
    def login(self,name='demo'):
        with patch('builtins.print') as mock:
            self.c.post('/auth/request',json={'account':name})
            code=mock.call_args.args[2]
        payload=dict(account=name,code=code)
        r=self.c.post('/auth/verify',json=payload)
        self.assertEqual(self.c.post('/auth/verify',json=payload).status_code,401)
        return {'Authorization':'Bearer '+r.json()['access_token']}
    def test_auth(self):
        self.assertIn(self.c.get('/get_road_works').status_code,[401,403])
        self.assertEqual(self.c.get('/get_road_works',headers=self.login()).status_code,200)
    def test_ownership(self):
        h=self.login()
        a=self.c.post('/plan_trip',json=self.b,headers=h)
        self.assertEqual(a.status_code,200)
        self.assertEqual(a.json(),self.c.post('/plan_trip',json=self.b,headers=h).json())
        self.assertEqual(self.c.delete('/cancel_trip/ride',headers=self.login('second')).status_code,404)
        for _ in range(2):self.assertEqual(self.c.delete('/cancel_trip/ride',headers=h).status_code,200)
        self.assertAlmostEqual(sum(api.planner.booked.values()),0)
    def test_role(self):
        self.b['mode']='ambulance'
        for name,expected in [('demo',403),('response',200)]:
            self.assertEqual(self.c.post('/plan_trip',json=self.b,headers=self.login(name)).status_code,expected)
    def test_limits(self):
        h=self.login()
        a=self.c.get('/get_traffic?journey=0&minute=540',headers=h)
        self.assertEqual(a.status_code,200)
        for i in range(6):
            r=self.c.post('/report_issue',json={'segment':1,'kind':'flood'},headers=h)
            self.assertEqual(r.status_code,200 if i<5 else 429)
        self.assertEqual(len(api.reports),1)
        self.assertEqual(a.json(),self.c.get('/get_traffic?journey=0&minute=540',headers=h).json())
