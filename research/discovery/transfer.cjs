// 复算出题档案、雪场的两种分母和矿城最早能看见的内容。没有真人数据。
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const {createHash} = require('node:crypto');
const hash = s => createHash('sha256').update(s).digest('hex');
const text = fs.readFileSync(require.resolve('./transfer.json'), 'utf8').replaceAll('\r\n','\n').trim();
assert.equal(hash(text), '9f633626fd6577d2b72dbbb85ec7ad5fd903625c1a865350bc9c562cd5b580ce');
const d = JSON.parse(text);
assert.equal(hash(JSON.stringify(d.questions, null, 2)), d.question_sha256);
assert.deepEqual(d.questions.map(q=>[q.id,q.checks.length]), [['A',3],['B',3]]);
assert.deepEqual(d.deliveries.map(x=>x.id), ['A','B']);
for (const r of d.deliveries) {
  assert.equal(hash(r.answer),r.answer_sha256);
  assert.equal([...r.answer].length,r.answer_chars);
  assert.equal(hash(d.skills_at_test[r.id]),r.calls[0].hash);
  assert.equal(r.read_chars,r.calls.reduce((n,c)=>n+c.chars,0));
  console.log(r.id, r.calls.length, '次查阅，共', r.read_chars, '字符。原稿',r.answer_chars,'字符');
}
function course(reach, turn) {
  return [500-reach,reach,turn,100*turn/500,100*turn/reach];
}
assert.deepEqual(course(400,40),[100,400,40,8,10]);
assert.deepEqual(course(250,50),[250,250,50,10,20]);
const p=40/500, q=50/500;
const delta=1.96*Math.sqrt(p*(1-p)/500+q*(1-q)/500);
assert.deepEqual([-delta,delta].map(x=>((q-p+x)*100).toFixed(1)),['-1.5','5.5']);
// 构造两个与观察总数都相容的情景。每行依次为抵达、知道能走、实际进入。
for(const [[n1,k1,t1],[n2,k2,t2]] of [
    [[400,80,40],[250,100,50]], [[400,400,40],[250,250,50]]]) {
  assert(n1>=k1 && k1>=t1 && n2>=k2 && k2>=t2);
  assert.deepEqual([n1,t1,n2,t2],[400,40,250,50]);
  console.log('假定知道可走的人占到达者', k1/n1,k2/n2,'其中进林', t1/k1,t2/k2);
}
// 矿城只查“有没有给出证人席的方向”，不把有机会看当成看懂。
// 面板上若另有可见的法官原话，可以补上视线和音频都落空的那一种。
// 下面只枚举界面条件，不能拿组合数量估计实际玩家比例。
const missed = inline => {
  const rows=[];
  for(const sees of [false,true]) for(const hears of [false,true])
    if(!(sees || hears || inline)) rows.push([sees,hears]);
  return rows;
};
assert.deepEqual(missed(false),[[false,false]]);
assert.deepEqual(missed(true),[]);
// 没读线索也能敲。只测题干三种直接结案，辩论分支假设胜出。
for(const clue of [false,true]) for(const act of ['赦免','辩论','敲钵']){
  const canAct=closed=>!closed;
  const s={clue,closed:false,pardon:1};
  assert(canAct(s.closed));
  if(act==='赦免') s.pardon--;
  s.closed=true;
  assert.equal(s.pardon,Number(act!=='赦免'));
  assert(!canAct(s.closed));
}
console.log('题档、两种分母、两组解释、线索可能全漏的条件与六次纸面结案核对通过。');
