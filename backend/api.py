"""Loopback sandbox only. All actors, OTP delivery and road conditions are simulated."""
import secrets,time,hashlib
from collections import defaultdict,deque
from typing import Literal
from fastapi import FastAPI,Depends,HTTPException,Request,Query
from fastapi.security import HTTPBearer,HTTPAuthorizationCredentials
from pydantic import BaseModel,Field,ConfigDict
from backend.network import graph,candidates,PAIRS
from backend.routing.policy import Planner,Trip,URGENT
app=FastAPI(title='Where Is My Time? Synthetic sandbox',version='0.4')
g=graph();paths=[tuple(candidates(g,*pair)) for pair in PAIRS]
planner=Planner(g)
accounts={'demo':'commuter','second':'commuter','response':'responder','official':'government','review':'moderator'}
codes={};sessions={};trips={};reports=[];works=[];limits=defaultdict(deque);audit=deque(maxlen=1000)
def digest(v):return hashlib.sha256(v.encode()).hexdigest()
def limit(key,n):
    q=limits[key];now=time.monotonic()
    while q and q[0]<=now-60:q.popleft()
    if len(q)>=n:raise HTTPException(429,'Slow down')
    q.append(now)
class Input(BaseModel):
    model_config=ConfigDict(extra='forbid',allow_inf_nan=False)
class Login(Input):
    account:Literal['demo','second','response','official','review']
class Verify(Login):
    code:str=Field(pattern=r'^[0-9]{6}$')
@app.post('/auth/request')
async def request_code(body:Login,request:Request):
    limit(('request',request.client.host),10)
    code=f'{secrets.randbelow(1000000):06d}'
    codes[body.account]=(digest(code),time.monotonic()+120)
    print('LOCAL DEMO OTP',body.account,code,flush=True)
    return {'delivery':'local development terminal','expires':120}
@app.post('/auth/verify')
async def verify(body:Verify,request:Request):
    limit(('verify',request.client.host),20)
    pair=codes.pop(body.account,None)
    if not pair or pair[1]<time.monotonic() or not secrets.compare_digest(pair[0],digest(body.code)):raise HTTPException(401,'Expired or invalid')
    token=secrets.token_urlsafe(32)
    sessions[digest(token)]=(body.account,time.monotonic()+1800)
    return {'access_token':token,'token_type':'bearer'}
async def user(request:Request,auth:HTTPAuthorizationCredentials=Depends(HTTPBearer())):
    identity=sessions.get(digest(auth.credentials))
    if not identity or identity[1]<time.monotonic():raise HTTPException(401,'Sign in again')
    account=identity[0];limit(('actor',account),60)
    audit.append((time.time(),account,request.method,request.scope['route'].path))
    return account
class Booking(Input):
    journey:int=Field(ge=0,le=5)
    mode:Literal['car','bike','auto','cab','truck','ambulance','fire','police']
    now:int=Field(ge=0,lt=1440)
    departure:int=Field(ge=0,lt=1440)
    deadline:int=Field(ge=1,le=1440)
    key:str=Field(pattern=r'^[a-zA-Z0-9_-]{1,64}$')
@app.post('/plan_trip')
async def plan_trip(b:Booking,u=Depends(user)):
    if b.mode in URGENT and accounts[u]!='responder':raise HTTPException(403,'Responder only')
    if not b.now<=b.departure<b.deadline:raise HTTPException(422,'Invalid window')
    k=(u,b.key)
    if k in trips:
        prev,result=trips[k]
        if prev!=b or result is None:raise HTTPException(409,'Use a new request key')
        return result
    if any(owner==u and r is not None for (owner,_),(_,r) in trips.items()):raise HTTPException(409,'Cancel active demo trip first')
    t=Trip(k,b.mode,b.departure,b.deadline,paths[b.journey],verified=accounts[u]=='responder')
    p=planner.assign(t,b.now)
    if p is None:raise HTTPException(409,'No feasible route')
    result={'key':b.key,'depart':p.departure,'minutes':p.minutes,'segments':[g.edges[e]['id'] for e in p.path],'synthetic':True,'extra_minutes':p.extra}
    trips[k]=(b,result)
    return result
@app.delete('/cancel_trip/{key}')
async def cancel_trip(key:str,u=Depends(user)):
    k=(u,key)
    if k not in trips:raise HTTPException(404,'Unknown trip')
    planner.cancel(k);trips[k]=(trips[k][0],None)
    return {'cancelled':True}
@app.get('/get_traffic')
async def traffic(journey:int=Query(ge=0,le=5),minute:int=Query(ge=0,lt=1440),u=Depends(user)):
    return {'synthetic':True,'minutes':[p.minutes if p else None for p in (planner.trace(r,minute,0) for r in paths[journey])]}
class Issue(Input):
    segment:int=Field(ge=1,le=len(g.edges))
    kind:Literal['accident','flood','breakdown','protest','vip','works']
@app.post('/report_issue')
async def report_issue(b:Issue,u=Depends(user)):
    limit(('report',u),5)
    if (u,b) not in reports:reports.append((u,b))
    return {'status':'pending','routing_changed':False}
@app.get('/get_road_works')
async def get_road_works(u=Depends(user)):
    return {'synthetic':True,'works':works}
