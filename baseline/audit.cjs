const fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path');
const html=fs.readFileSync(path.join(__dirname,'CityTrafficV6.html'),'utf8');
const src=html.split('<script>')[1].split('const $=id=>')[0];
const run=new Function(src+';return {simulate,improve,stats,sum,edges}');
const {simulate,improve,stats,sum,edges}=run();
async function audit(){
 console.log('scenario,share,regular,participants,before_min,v5_min,v6_min,buses_moved,buses_total,slower,save_5_min,unserved');
 for(const [name,share] of [['Morning',100],['Peak',100],['Emergency',100],['Work',100],['Crash',100],...[1,5,10,30,50].map(v=>['Morning',v])]){
 const s={counts:name==='Peak'?[1000,750,550,350,300,350]:[550,425,350,250,200,250],qod:1,quick:50,em:name==='Emergency'?[0,1,2]:[-1,-1,-1],bus:18,guard:true,capacity:100,share,strict:true,work:name==='Work',repair:false,crash:name==='Crash'};
 const b=simulate(s),m=await improve(b,s,450,()=>true),reg=m.rows.filter(g=>!g.urgent);
 const v=stats(b.rows.filter(g=>!g.urgent)),z=stats(reg),count=f=>sum(reg,g=>f(g)?g.n:0);
 assert.equal(z.n+m.miss.filter(g=>!g.urgent).length,s.counts.reduce((a,b)=>a+b)+50);
 assert(z.now<=v.now+1e-7);assert.equal(z.slow,0);
 assert(m.rows.every(g=>g.opts.includes(g.j)&&(g.opt||g.j===g.r)));
 for(const e of m.links)assert.equal(e.q,sum(m.rows,g=>e.paths.includes(g.j)?g.w*g.n:0));
 console.log([name,share,z.n,count(g=>g.opt),z.old.toFixed(5),v.now.toFixed(5),z.now.toFixed(5),count(g=>g.k===4&&g.j!==g.r),count(g=>g.k===4),z.slow,z.five,m.miss.length].join(','))
 }
}
audit().catch(e=>{console.error(e);process.exitCode=1});
