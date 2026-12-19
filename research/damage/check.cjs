// 用六次完整抽取和累计伤害复算页面的五枚签。比较每次首次过线及受击次数。
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const html = fs.readFileSync(path.join(__dirname,'../../common/topics/damage/lab.html'),'utf8');
assert.doesNotMatch(html, /<script[^>]*\bsrc=/i);
const source = html.match(/<script id="rules">([\s\S]*?)<\/script>/)[1];
const {run} = vm.runInNewContext(source+'\n;({run})');

const flips = Array.from({length:64},(_,i)=>i.toString(2).padStart(6,'0').split('').reverse().map(v=>v==='0'?4:6));
function actions(mode,raw){
  switch(mode){
    case 'fixed':return Array(6).fill(5);
    case 'independent':return raw;
    case 'alternate':return Array(3).fill([raw[0],10-raw[0]]).flat();
    case 'floor':return raw.slice(0,5).every(x=>x===4)?[4,4,4,4,5,raw[5]]:raw;
    default:throw new Error(mode);
  }
}
const sum=xs=>xs.reduce((a,b)=>a+b,0);
let checked=0;
for(let hp=16;hp<=24;hp++) for(const first of [true,false]) for(const target of [4,5]){
  for(const mode of ['fixed','independent','alternate','floor']){
    const data=run(hp,first,mode,target);
    assert.equal(data.rows.length,32);
    let passes=0,taken=0;
    flips.forEach((raw,i)=>{
      const path=actions(mode,raw);
      const totals=path.map((_,j)=>sum(path.slice(0,j+1)));
      const length=totals.findIndex(n=>n>=hp)+1;
      assert.ok(length>0);
      const r=data.rows[i%32];
      assert.equal(r.hits.length,length);
      assert.deepEqual([...r.remaining],totals.slice(0,length).map(n=>Math.max(0,hp-n)));
      r.hits.forEach((v,j)=>{
        if(v==='≥4')assert.ok(j===5&&path[j]>=4&&hp-totals[4]<=4);
        else assert.equal(v,path[j]);
      });
      // 编排双方的出手，木人倒下时截断，检查第 target 刀是否出现。
      const order=first?'我木'.repeat(6):'木我'.repeat(6);
      let total=0,attacks=0,enemy=0;
      for(const who of order){
        if(who==='木')enemy++;
        else total+=path[attacks++];
        if(total>=hp)break;
      }
      assert.equal(enemy,r.received);
      if(enemy<target)passes++;
      taken+=enemy;
    });
    assert.equal(data.safe,passes/2);
    assert.equal(data.avg,taken/64);
    checked++;
  }
}
for(const [hp,a,b] of [[19,32,22],[20,32,22],[21,0,10],[22,0,10],[23,0,2]]){
  assert.equal(run(hp,true,'fixed',4).safe,a);
  assert.equal(run(hp,true,'independent',4).safe,b);
}
assert.equal(run(20,true,'independent',4).avg,3.3125);
assert.equal(run(21,true,'independent',5).avg,3.71875);
assert.equal(run(21,true,'independent',5).safe,31);
assert.equal(run(21,true,'floor',5).safe,32);
assert.equal(run(21,true,'floor',4).safe,10);
const fruit=flips.map(f=>sum(f.slice(0,4)));
assert.equal(sum(fruit)/64,20);
assert.equal(sum(fruit.map(n=>Math.min(n,20)))/64,19.25);
// 原书两种骰子的总体方差。
const die=[1,2,3,4,5,6];
const variance=xs=>sum(xs.map(x=>(x-7)**2))/xs.length;
assert.equal(variance(die.flatMap(a=>die.map(b=>a+b))),35/6);
assert.equal(variance(Array.from({length:11},(_,i)=>i+2)),10);
console.log('通过 '+checked+' 组规则，每组 64 条完整序列。击倒、受击、达标、保底、果园与骰子算例均通过。');
