// Run from any directory. No external packages.
const fs=require('node:fs'), path=require('node:path'), vm=require('node:vm'), assert=require('node:assert/strict');
const text=fs.readFileSync(path.resolve(__dirname,'../../common/topics/revisit/lab.html'),'utf8');
const api={};
vm.runInNewContext(text.split('<script id="rules">')[1].split('</script>')[0]+'\nthis.logs=visits;',api);
const {logs,counted,chance,fees,turns,waves,market}=api;
const close=(a,b)=>assert.ok(Math.abs(a-b)<1e-10,[a,b]);
for(const [win,kind,expected] of [['day','open','甲乙'],['day','play','乙'],['hours','open','乙丙'],['hours','play','乙丙']]){
  assert.equal(logs.filter(([,s,b,p])=>counted(s,b,p,win,kind)).map(r=>r[0]).join(''),expected);
}
for(const offset of [1439,1440,2879,2880]){
 const ok=offset===1440||offset===2879;
 assert.equal(counted(60,offset+60,true,'hours','play'),ok);
 assert.equal(counted(60,offset,true,'day','open'),ok);
}
for(const mode of ['take','put','pity']){
 for(const [k,delta,ever,missing] of chance(mode)){
   const remaining=n=>mode==='take'?1-n/4:mode==='pity'&&n===4?0:(3/4)**n;
   close(missing,remaining(k));close(delta,remaining(k-1)-remaining(k));close(ever,1-missing);
 }
}
for(let k=1;k<=50;k++)for(const mode of ['rise','flat','odd']){
 let cash=0;
 for(const [level,total,cost,rate,n,rest] of fees(k,mode)){
   assert.equal(cost,2*k*(level-1));assert.equal(total,k*level*(level-1));
   assert.equal(rate,mode==='odd'?7:mode==='flat'?5:({2:5,3:10,4:30})[level]);
   let count=0;do {count++;cash+=rate}while(cash<cost);
   cash-=cost;assert.equal(n,count);assert.equal(rest,cash);
 }
}
for(const [skip,hold,picks] of [[true,false,'147'],[false,false,'1357'],[true,true,'36'],[false,true,'357']]){
 assert.equal(turns(skip,hold).map((b,i)=>b?i+1:'').join(''),picks)
}
for(const cap of [2,4,6])for(const clear of [true,false]){
 const rows=waves(cap,clear);
 assert.equal(rows.at(-1)[0],clear?20*Math.ceil(5/cap):20);
 assert.equal(rows.reduce((a,r)=>a+r[2],0),15);
 assert.equal(Math.max(...rows.map(r=>r[3])),clear?5:5+2*Math.max(5-cap,0));
}
for(const [mode,night,bad] of [['raw',.5,.25],['retry',1/3,0],['fixed',.5,0]]){
 const rows=market(mode),prob=pick=>rows.filter(pick).reduce((s,r)=>s+r[3],0);
 close(prob(()=>true),1);close(prob(r=>r[0]),night);close(prob(r=>!r[2].length),bad);
 assert.equal(rows.map(r=>r[2].length).join(''),'2110');
}
// Independent tiny cases from the lessons and the source notes.
const paths=['LL','LR','RL','RR'];
assert.equal(paths.filter(p=>p==='RR').length,1);
assert.equal(((.75**10)*100).toFixed(2),'5.63');
for(const p of ['LR','RL']){
 const lights=[0,0];for(const action of p)lights[Number(action==='R')]^=1;
 assert.deepEqual(lights,[1,1]);
}
for(const [grid,at,delay] of [[500,510,490],[250,510,240],[500,500,0]])assert.equal(Math.ceil(at/grid)*grid-at,delay);
for(const row of [[0,-1,2],[1,0,-1],[-2,1,0]])close(row[0]/4+row[1]/2+row[2]/4,0);
let prev=0;for(const [i,expected] of [.5,.25,.125].entries()){
 const ever=1-.5**(i+1);close(ever-prev,expected);prev=ever;
}
console.log('通过回访口径和边界、三种抽签、150 组学费、四套冷却、六种波次、三种送药分布，以及点灯、对拍和矩阵算例。');
