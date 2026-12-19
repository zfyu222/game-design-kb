// 独立从终局反推两种机会，再核对初见页面何时停下来。仅使用 Node 标准库。
'use strict';
const assert = require('node:assert/strict');
const r = require('../../project/whistle/rules.js');
const m = require('../../project/whistle/trial-model.js');
const {count,describe} = require('./records.cjs');
const ids = Object.keys(r.actions);
const available = s => ids.filter(id=>r.can(s,id));
const memo=new Map();
// 从这里可能得到哪些结果？保住船位并换岗，保住家书并换岗，派禾青上山，只交哨。
function goals(s) {
  const key=JSON.stringify(s);
  if (memo.has(key)) return memo.get(key);
  const possible=new Set();
  if (s.closed) {
    const ran = r.sent(s), called = r.sounded(s);
    const watch = ran || called, ferry = s.whistle==='lost', letter = !ran;
    assert(!(watch && ferry && letter));
    if (watch && ferry) possible.add('ferry');
    if (watch && letter) possible.add('letter');
    if (ran) possible.add('send');
    if (!ran && called) possible.add('give');
  } else {
    for (const id of available(s))
      for (const result of goals(r.step(s,id))) possible.add(result);
  }
  memo.set(key,possible);
  return possible;
}
function open(s) {
  const g=goals(s);
  return {trade:g.has('ferry')&&g.has('letter'), routes:g.has('send')&&g.has('give')};
}
const stats={prefixes:0,endings:0,first:{},second:{},before:0,both:0,direct:0,late:0,boatLostLater:0,ask:0,quiz:0};
const plus=(obj,k)=>obj[k]=(obj[k]||0)+1;
function walk(s, path, events, tradeEnd, routeEnd) {
  stats.prefixes++;
  const current = open(s);
  assert.equal(current.trade,!tradeEnd);
  assert.equal(current.routes,!routeEnd);
  const a = m.replay(events,'A'), b = m.replay(events,'B');
  for (const x of [a,b]) {
    assert.deepEqual(x.state,s);
    assert.deepEqual(x.moves,path);
    assert.equal(x.phase,s.closed?'result':'camp');
    assert.equal(x.first,tradeEnd);
    assert.equal(x.cue!==null,x.before.includes('lin'));
  }
  // 只有指定句不同，原规则、显示其他话与合法动作不变。
  if(a.last){
    const raw=r.replay(path).events.at(-1);
    assert.equal(a.last.line,raw.scene);
    assert.equal(b.last.line,raw.scene.replace(m.wording.A,m.wording.B));
    assert.equal(a.last.title,b.last.title);
  }
  for(const [id,who] of Object.entries(m.asks)){
    const value=r.askAgain(s,who);
    if(!value) {
      assert.throws(()=>m.replay(events.concat(id),'A'));
      continue;
    }
    stats.ask++;
    for(const group of ['A','B']) {
      const x=m.replay(events.concat(id,id),group);
      assert.deepEqual(x.state,s);
      assert.equal(x.last.line,value);
      assert.equal(x.first,tradeEnd);
      assert.equal(x.phase,'camp');
    }
  }
  if(s.closed) {
    stats.endings++;
    plus(stats.first,tradeEnd);
    plus(stats.second,routeEnd);
    stats.before+=Number(a.cue!==null);
    stats.direct+=Number(path[0]==='lin');
    stats.both+=Number(a.before.includes('lin') && a.before.includes('he'));
    stats.late+=Number(tradeEnd==='find' && r.sent(s));
    stats.boatLostLater+=Number(['hand','flag'].includes(tradeEnd) && path.includes('find'));
    for (const group of ['A','B']) {
      const end=events.concat('recall','memory');
      const row=m.record(group==='A'?'0123456689abcdef01234567':'0123456789abcdef01234567',group,end,{intent:'',other:'',memory:''});
      assert.equal(row.status,'finish');
      assert.deepEqual(m.check(row).prompts,['intent','other','memory']);
      assert.throws(()=>m.replay(end.concat('dusk'),group));
    }
    return;
  }
  for(const id of available(s)) {
    const next=r.step(s,id), future=open(next);
    const tradeLoss = current.trade && !future.trade;
    const routeLoss = current.routes && !future.routes;
    const tail=events.concat(id);
    if (tradeLoss) {
      stats.quiz++;
      const x=m.replay(tail,'A');
      assert.equal(x.first,id);
      assert.equal(x.phase,'intent');
      assert.throws(()=>m.replay(tail.concat('other'),'A'));
      assert.equal(m.replay(tail.concat('intent'),'B').phase,'other');
      tail.push('intent','other');
    }
    walk(next,path.concat(id),tail,tradeLoss?id:tradeEnd,routeLoss?id:routeEnd);
  }
}
walk(r.start(),[],[],null,null);
console.log('独立状态',memo.size,'路径（含起点与各前缀）',stats);
assert.equal(stats.endings,896);
assert.deepEqual(stats.first,{hand:57,north:194,find:547,dusk:53,flag:45});
assert.deepEqual(stats.second,{hand:133,north:344,give:183,dusk:139,flag:97});
assert.deepEqual([stats.before,stats.direct,stats.both,stats.late,stats.boatLostLater],[873,598,708,128,68]);
assert.equal(memo.size,179);
assert.deepEqual(open(r.replay(['lin','find']).state),{trade:false,routes:true});
assert.deepEqual(open(r.replay(['lin','find','give']).state),{trade:false,routes:false});
assert.deepEqual(open(r.replay(['lin','stamp','he']).state),{trade:true,routes:true});
assert.deepEqual(open(r.replay(['he','sign','north']).state),{trade:false,routes:false});
assert.equal(m.wording.A.length,m.wording.B.length);
assert.notEqual(m.wording.A,m.wording.B);
// 检查中断和错误文件。回答可以不附，不能替人补出未问过的话。
const blank='000000000000000000000000';
const partial=m.record(blank,'A',['he','north','intent'],{intent:'临时核验，不显示这一段'});
const after=m.record('4'.repeat(24),'A',['lin','find','intent','other','he','sign','flag','dusk','recall','memory']);
const noAction=m.record('1'.repeat(24),'B',[]);
const last=m.record('3'.repeat(24),'B',['dusk','intent','other']);
const report=count([partial,partial,after,noAction,last]);
assert.equal(report.repeats,1);
const starts=['00000000','44444444','11111111','33333333','DEADBEEF'];
const tracked=count([partial,after,noAction,last],starts);
assert.equal(tracked.groups.A.starts,2);
assert.equal(tracked.groups.B.starts,3);
assert.match(describe(tracked),/未收记录 1 局/);
assert.throws(()=>count([partial],starts.slice(1)),/不在开始表/);
assert.throws(()=>count([],starts.concat('deadbeef')),/重复/);
assert.throws(()=>count([partial,{...partial,run:blank.slice(0,23)+'1'}]),/撞局号/);
assert.throws(()=>m.check({...partial,group:'B'}),/分组不符/);
assert.equal(report.groups.A.runs,2);
assert.equal(report.groups.A.clause,1);
assert.equal(report.groups.A.withText,1);
assert.equal(report.groups.A.sentLater,1);
assert.equal(report.groups.A.first.north,1);
assert.equal(report.groups.B.stop,2);
assert.equal(report.groups.B.first.none,1);
assert.equal(report.groups.B.ended,1);
assert.equal(report.groups.B.finish,0);
assert(!describe(report).includes('不显示这一段'));
assert.throws(()=>count([partial,{...partial,answers:null}]),/同一编号/);
for(const changed of [
  {status:'finish'},{version:'old'},{group:'C'},{events:['he','hand']},
  {events:['he','north','intent','other','askHe']},{run:'missing'},{answers:{other:'没问'}},
  {answers:{intent:'字'.repeat(601)}},{events:['dusk','he']},{extra:1},{events:['toString']},
  {events:['lin','lin']},{events:['__proto__']},{events:null}
]) assert.throws(()=>m.check({...partial,...changed}));
console.log('两版判定时机、动作、重问、三次回顾、中止、重复和无效记录核验通过。');
