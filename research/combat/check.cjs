// 离线复算教学页。用击数公式和逐毫秒检查对照页面的两个函数。
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const assert=require('node:assert/strict');
const page=fs.readFileSync(path.join(__dirname,'../../common/topics/combat/lab.html'),'utf8');
const api={};
vm.runInNewContext(page.match(/<script id="math">([\s\S]*?)<\/script>/)[1],api);
function values(id){
 const attrs=page.match(new RegExp('<input id="'+id+'"[^>]+>'))[0];
 const get=key=>Number(attrs.match(new RegExp(key+'="(\\d+)"'))?.[1]);
 const lo=get('min'),hi=get('max'),by=get('step')||1;
 assert(lo>=0&&hi>=lo&&by>0);
 return Array.from({length:1+Math.floor((hi-lo)/by)},(_,i)=>lo+i*by)
}
const [healthA,dmgA,healthB,dmgB,cues,locks]=['ha','da','hb','db','cue','free'].map(values);
let duels=0,blocks=0;
for(const ha of healthA)for(const da of dmgA)for(const hb of healthB)for(const db of dmgB){
 const na=Math.ceil(hb/da),nb=Math.ceil(ha/db),n=Math.min(na,nb);
 for(const order of ['a','b','both']){
  const {rows,win}=api.duel(ha,da,hb,db,order);
  const expected=na<nb?'甲胜':na>nb?'乙胜':{a:'甲胜',b:'乙胜',both:'双方倒下'}[order];
  assert.equal(win,expected);assert.equal(rows.length,n);
  for(let i=1;i<=n;i++){
   const r=rows[i-1],a=i===n&&nb===n&&order==='b'?i-1:i,b=i===n&&na===n&&order==='a'?i-1:i;
   assert.equal(r.ha,Math.max(0,ha-b*db));assert.equal(r.hb,Math.max(0,hb-a*da));
   assert.equal(r.a,a===i);assert.equal(r.b,b===i)
  }
  duels++
 }
}
for(const cue of cues)for(const free of locks)for(const tie of ['guard','hit']){
 let raised=0,ready;
 for(let t=0;t<=1000;t++){
  if(raised===140){ready=t;break}
  if(t>=free&&t-cue>=210)raised++
 }
 const result=api.guard(cue,free,tie);
 assert.equal(result.end,ready);assert.equal(result.margin,680-ready);
 assert.equal(result.ok,tie==='hit'?ready<680:ready<=680);
 blocks++
}
assert.equal(api.guard(200,560,'guard').margin,-20);
assert.equal(api.guard(100,560,'guard').margin,-20);
assert.equal(api.guard(100,500,'guard').margin,40);
assert.equal(api.guard(200,540,'guard').margin,0);
// 最多三次敌方出手就结束。救人动作限第二轮结束前，只能救一次。
function rescue(health,order,damage=4,shield=0){
 const wins=[];
 function round(me,foe,acts){
  for(const act of ['打','救']){
   if(act==='救'&&(acts.length>=2||acts.includes('救')))continue;
   let m=me,f=foe;
   for(const turn of order==='b'?['b','a']:['a','b']){
    if(order!=='both'&&(m<=0||f<=0))break;
    if(turn==='a'&&act==='打')f-=4;
    if(turn==='b'&&acts.length>=shield)m-=damage
   }
   if(m<=0)continue;
   if(f<=0){if((acts+act).includes('救'))wins.push(acts+act)}
   else round(m,f,acts+act)
  }
 }
 round(health,8,'');
 return wins
}
assert.deepEqual(rescue(9,'a'),['打救打','救打打']);
assert.deepEqual(rescue(9,'both'),[]);
for(let hp=9;hp<=13;hp++)assert.equal(rescue(hp,'b').length,hp===13?2:0);
assert.equal(rescue(9,'b',3).length,0);assert.equal(rescue(9,'b',4,1).length,2);
assert.equal([4,6].flatMap(x=>[4,6].map(y=>x+y)).filter(d=>d>=10).length,3);
console.log(duels+' 组决斗、'+blocks+' 组格挡、院子救人和随机伤害复算通过。');
