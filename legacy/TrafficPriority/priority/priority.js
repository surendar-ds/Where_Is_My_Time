// A responder is a probe of the same link times as cars. No speed multiplier.
function solve(s, pairs, pickup, allowed, delay){
 const n=s.before.loads.reduce((a,b)=>a+b),cars=n-pairs;
 const [fa,fb,fc]=s.fixed;
 if(pairs<0 || 2*pairs>n-fa-fb-fc)throw Error("Invalid pairing count");
 const T=[18,22,26].map((t,i)=>Float64Array.from({length:cars+1},(_,v)=>t*(1+.15*(v/s.capacities[i])**4)));
 const [A,B,C]=T;
 // For fixed road loads, seat second occupants on the shortest eligible
 // trips first. Each volunteer car has at most one extra seat.
 function seats(t,u,v,x,y,z){
    const loads=[x,y,z],times=[t,u,v],order=[0,1,2].sort((a,b)=>times[a]-times[b]);
    const seats=[0,0,0];let left=pairs;
    for(const i of order){seats[i]=Math.min(left,loads[i]-s.fixed[i]);left-=seats[i]}
    return seats;
 }
 // Same assignment, using scalar operations in the inner search loop.
 function extra(a,b,c,x,y,z){
    if(a>b){let t=a;a=b;b=t;t=x;x=y;y=t}
    if(b>c){let t=b;b=c;c=t;t=y;y=z;z=t}
    if(a>b){let t=a;a=b;b=t;t=x;x=y;y=t}
    const first=Math.min(x,pairs),second=Math.min(y,pairs-first);
    return first*a+second*b+(pairs-first-second)*c;
 }
 function scan(limit){
   const priority=limit!==undefined;
   let best=Infinity,eta=Infinity,bx,by;
   for(let x=fa;x<=cars-fb-fc;x++){
     const a=A[x],base=x*a+2*pairs*pickup;
     if(!priority&&base>best)continue;
     for(let y=fb,z=cars-x-y; z>=fc; y++,z--){
       const b=B[y],c=C[z];
       const cost=base+y*b+z*c+(pairs?extra(a,b,c,x-fa,y-fb,z-fc):0);
       if(priority?cost>limit+1e-7:cost>=best)continue;
       const e=Math.min(allowed[0]?a:Infinity,allowed[1]?b:Infinity,allowed[2]?c:Infinity);
       if(priority&&(e>eta || (e===eta&&cost>=best)))continue;
       eta=e;best=cost;bx=x;by=y;
     }
   }
   const loads=[bx,by,cars-bx-by],times=loads.map((q,i)=>T[i][q]);
   return {loads,times,seats:seats(...times,...loads),avg:best/n,eta,route:times.findIndex((t,i)=>allowed[i]&&t===eta)};
 }
 const normal=scan();
 const chosen=allowed.some(Boolean)&&delay>0?scan(n*(normal.avg+delay/60)):normal;
 return {normal,chosen};
}
if(typeof module!=='undefined')module.exports=solve;
