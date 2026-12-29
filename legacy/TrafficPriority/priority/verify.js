// Optional Node.js checks. The simulator itself runs in a browser.
const solve=require('./priority.js'), cases=require('./cases.json'),assert=require('node:assert/strict');
let checked=0;
for(const [k,s] of Object.entries(cases)){
 const [n,p]=k.split('-').map(Number);
 const mask=[true,true,true],pairs=Math.floor(n*p*30/20000);
 const {normal,chosen}=solve(s,pairs,2,mask,10);
 const total=a=>a.reduce((x,y)=>x+y,0);
 for(const a of [normal,chosen]){
    assert.equal(total(a.loads)+total(a.seats),n);
    assert.equal(total(a.seats),pairs);
    assert(a.loads.every((x,i)=>x>=s.fixed[i]+a.seats[i]));
    assert(Math.abs(a.avg-(total(a.times.map((t,i)=>t*(a.loads[i]+a.seats[i])))+4*pairs)/n)<1e-7);
    assert.equal(a.eta,Math.min(...a.times));
 }
 assert(chosen.eta<=normal.eta+1e-8);
 assert((chosen.avg-normal.avg)*60<=10+1e-6);
 if(!p)assert.deepEqual(chosen.loads,s.before.loads);
 if(p===100){
    const solo=solve(s,0,2,mask,0);
    assert(Math.abs(solo.normal.avg-s.after.average)<1e-7);
 }
 checked++;
}
console.log(checked,'scenarios passed');
