// 用逐格预期核对演示。node verify.cjs
const assert = require('node:assert/strict');
const {travel, pay} = require('./rules.js');
// 列依次为烧面板守约、分食、劈桌、冷饼。每格依次是全被、车和全被、桌和全被。
const rows = {
 O:['11?','11?','100','11?'],
 A:['11?','00?','100','11?'],
 B:['111','110','100','111'],
 E:['10?','00?','100','11?'],
 F:['10?','00?','100','10?']
};
// B 的三个目标分别问能不能做到，保车、保桌并不在同一条路线。
for(const [v,cases] of Object.entries(rows)){
 const signature=cases.map((expected,i)=>{
  const r=travel(v,i);
  const bits=r.goals.map(b=>b===null?'?':Number(b)).join('');
  assert.equal(bits,expected,v+' '+i);
  assert.equal(r.basin,i!==1);
  assert.equal(r.bridge,i!==2&&(v!=='E'||i===3));
  assert(r.routes.length>0);
  return bits;
 });
 console.log(v,signature.join(' '));
}
let count=0;
for(const v of ['O','A','B','C','E']){
 for(let talk=0;talk<4;talk++)for(const onStage of [false,true])for(const take of [0,1,2]){
  const r=pay(v,talk,onStage,take);
  const accepted=talk===3;
  const getsMoney = {O:accepted&&take!==0,A:accepted&&take===2,
      B:take===2,C:accepted&&take===2,E:accepted&&take===2&&onStage}[v];
  assert.equal(r.fee,take!==0);
  assert.equal(r.paid,getsMoney);
  assert.equal(r.proof,getsMoney||(v==='C'&&onStage&&take===2));
  assert.equal(r.invented,v==='B'&&take===2&&!accepted);
  if(r.paid && v!=='O') assert(r.known);
  assert.equal(r.refused,v==='E'&&!onStage&&accepted&&take===2);
  count++;
 }
}
console.log('PASS · 20 种过沟情形，'+count+' 种领钱情形');
