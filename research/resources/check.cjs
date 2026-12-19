// 已知决定后还有什么能做到？用日终总账独立校验逐班推演。只需 Node.js。
'use strict';
const assert = require('node:assert/strict');
const camp = require('../../project/whistle/rules.js');
const f = require('../../project/ferry/ledger.js');

function* rows(alphabet, n) {
  if (!n) { yield []; return; }
  for (const a of alphabet) {
    for (const tail of rows(alphabet,n-1)) yield [a, ...tail];
  }
}

function verifyPreviousDay() {
  const endStates = new Set(), counts = [0,0,0,0];
  function visit(s) {
    if (s.closed) {
      endStates.add(JSON.stringify(s));
      const index = Number(s.whistle === 'back') + 2 * Number(['hand','flag'].includes(s.runner));
      counts[index]++;
      assert.equal(f.supply(s),index === 0 ? 2 : 0);
      return;
    }
    assert.throws(()=>f.supply(s));
    for (const a of Object.keys(camp.actions)) if (camp.can(s,a)) visit(camp.step(s,a));
  }
  visit(camp.start());
  assert.equal(endStates.size,75);
  assert.equal(counts.reduce((a,b)=>a+b),896);
  assert(counts.every(x=>x>0));
  console.log('暮钟',endStates.size,'种记录。未传、只吹哨、只送信、两种都到的走法',counts);
}

const slots = ['train','box','roof','saw','idle'];
const endings = ['open','sacrifice','close'];
const variants = ['base','extra','shift','settle'];
const tasks = ['box','roof','plaque'];
const subsets = [...rows([false,true],3)].map(mask=>tasks.filter((k,i)=>mask[i]));
const code = r => r.join('/');
const begins = (r, prefix) => prefix.every((v,i)=>r[i]===v);

// 不调用页面算账或列动作的函数。按已过班数与完整的首段历史重新计算库存和到货。
function balance(a, early, v) {
  return 1 + Number(v==='extra') + Number(early || a.length>=2)
    + 2 * Number(a[0]==='train' && a.length>=2)
    + 2 * Number(a.includes('saw'))
    - a.filter(x=>['box','roof','train'].includes(x)).length;
}

function enumerate(early,v) {
  const leaves = [];
  for (const a of rows(slots,3)) {
    if (a.some((x,i)=>x!=='idle' && a.indexOf(x)!==i)) continue;
    if (a[2]==='box') continue;
    if (a.includes('saw') && (v!=='shift' || a[2]!=='saw' || balance(a.slice(0,2),early,v)>=2)) continue;
    // 用板要在开班时付得起，不许挪用下一班的交货。
    if (a.some((x,i)=>x!=='idle' && x!=='saw' && balance(a.slice(0,i),early,v)<1)) continue;
    for (const e of endings) {
      const stock = balance(a,early,v);
      if (e==='open' && stock<2) continue;
      if (e==='sacrifice' && (stock>=2 || v!=='settle')) continue;
      leaves.push([...a,e]);
    }
  }
  return leaves;
}

function achieves(r,goals) {
  return r[3]!=='close' && goals.every(k=>k==='plaque' ?
    !r.includes('saw') && !r.includes('sacrifice') : r.includes(k));
}
function expectedState(r,source,early,v) {
  const a = r.slice(0,3), result = r[3] || null;
  const stock = balance(a,early,v);
  return {source,version:v,delivery:early?0:2,turn:a.length,
    boards:result==='sacrifice'?0:stock-2*Number(result==='open'),
    train:a.indexOf('train'),box:a.includes('box'),roof:a.includes('roof'),
    plaque:!a.includes('saw') && result!=='sacrifice',result};
}
function checkRoutes(source,early,v) {
  const leaves = enumerate(early,v);
  assert.deepEqual(f.all(f.start(source,v)).map(r=>code(r.route)).sort(),leaves.map(code).sort());
  const tree = new Map();
  for (const r of leaves) for (let i=0; i<=4; i++) {
    const a=r.slice(0,i), k=code(a);
    if (!tree.has(k)) tree.set(k,{a,routes:[]});
    tree.get(k).routes.push(r);
  }
  let rescued=0;
  for (const {a,routes} of tree.values()) {
    const last = expectedState(a,source,early,v);
    const play = f.walk(source,v,a);
    assert.equal(play.blocked,null);
    assert.deepEqual(play.last,last);
    assert.deepEqual(play.states,a.concat(['end']).map((_,i)=>expectedState(a.slice(0,i),source,early,v)));
    const legal = [...new Set(routes.map(r=>r[a.length]).filter(Boolean))];
    assert.deepEqual(f.list(last).sort(),legal.sort());
    for (const key of [...slots,...endings]) {
      if (legal.includes(key)) {
        assert.deepEqual(f.step(Object.freeze({...last}),key),expectedState([...a,key],source,early,v));
      } else {
        assert.throws(()=>f.step(last,key));
        const stop = f.walk(source,v,[...a,key,'close']);
        assert.equal(stop.blocked,key);
        assert.deepEqual(stop.last,last);
      }
    }
    if (a.length<4 && routes.some(r=>achieves(r,[]))) rescued++;
    for (const goals of subsets) {
      const valid = routes.filter(r=>achieves(r,goals));
      const {firstLost,future} = f.inspect(source,v,a,goals);
      const lost = play.states.findIndex((_,i)=>!leaves.some(r=>begins(r,a.slice(0,i)) && achieves(r,goals)));
      assert.equal(firstLost,lost);
      assert.equal(future.count,valid.length);
      assert.equal(future.possible,valid.length>0);
      // 从目标的各子集反查，和页面按结局归纳的取舍比较。
      const doable = subsets.filter(keys=>keys.every(k=>goals.includes(k)) && routes.some(r=>achieves(r,keys)));
      const maximal = doable.filter(keys=>!doable.some(other=>other.length>keys.length && keys.every(k=>other.includes(k))));
      const options=f.tradeoffs(last,goals);
      assert.deepEqual(options.map(x=>code(x.goals)).sort(),maximal.map(code).sort());
      for (const option of options) {
        const path = [...a,...option.sample.route];
        assert(routes.some(r=>code(r)===code(path)) && achieves(path,option.goals));
        assert.deepEqual(option.sample.end,expectedState(path,source,early,v));
      }
      if (valid.length) {
        const end = [...a,...future.sample.route];
        assert(valid.some(r=>code(r)===code(end)));
        assert.deepEqual(future.sample.end,expectedState(end,source,early,v));
        assert.equal(future.sample.end.plaque,valid.some(r=>achieves(r,['plaque'])));
      } else assert.equal(future.sample,null);
    }
  }
  const totals = [tree.size-leaves.length,rescued,leaves.length,leaves.filter(r=>achieves(r,[])).length,
    leaves.filter(r=>achieves(r,['plaque'])).length];
  const complete = leaves.filter(r=>achieves(r,tasks));
  assert.equal(complete.length>0,v==='extra');
  return {totals,leaves,complete};
}
function testQuay() {
  assert.deepEqual(Object.keys(f.versions),variants);
  assert.deepEqual(Object.keys(f.starts),['sound','runner','both','missed']);
  assert.deepEqual(Object.keys(f.goals).sort(),[...tasks].sort());
  const expected = [
    [[42,12,29,5,5],[45,27,40,13,13],[51,32,47,14,5],[42,42,48,24,5]],
    [[29,8,20,3,3],[45,27,40,13,13],[34,20,30,8,3],[29,29,34,17,3]]
  ];
  let checked=0;
  console.log('来料 / 版本 / 交料选择前的历史 / 其中能开渡 / 所有结局路线 / 其中开渡 / 其中留匾');
  for (const [i,v] of variants.entries()) {
    const atDawn = checkRoutes('sound',true,v);
    for (const s of ['runner','both']) assert.deepEqual(checkRoutes(s,true,v),atDawn);
    const delayed = checkRoutes('missed',false,v);
    for (const [j,r] of [atDawn,delayed].entries()) {
      assert.deepEqual(r.totals,expected[j][i]);
      const [prefix,ok,ends]=r.totals;
      assert.equal(prefix===ok,v==='settle');
      checked+=(prefix+ends)*subsets.length*(j===0?3:1);
      console.log(j?'晚班':'早班',v,...r.totals);
      const {leaves}=r;
      if (v==='settle' || v==='shift') {
        const saved = leaves.filter(x=>achieves(x,['plaque'])).map(code);
        assert.deepEqual(saved,enumerate(!j,'base').filter(x=>achieves(x,[])).map(code));
      }
    }
    assert.equal(JSON.stringify(atDawn.leaves)===JSON.stringify(delayed.leaves),v==='extra');
  }
  for (const [i,h] of f.histories.entries()) {
    const t=f.inspect(h.source,h.version,h.route,h.want);
    assert.equal(t.blocked,null);
    assert.equal(t.firstLost,[0,2,3][i]);
  }
  const lost = (src,v,a,goals=[]) => f.inspect(src,v,a,goals).firstLost;
  const both = ['train','box','roof'];
  assert.equal(lost('sound','base',['train','box','idle','open'],['box']),-1);
  assert.equal(lost('missed','base',[],['box']),0);
  assert.equal(lost('missed','settle',['train'],['box']),1);
  assert.equal(lost('missed','settle',['box','idle','roof','sacrifice'],['box','roof']),-1);
  assert.equal(lost('sound','settle',both,['plaque']),3);
  assert.equal(lost('sound','settle',[...both,'sacrifice'],['box','roof']),-1);
  for (const s of ['sound','missed']) {
    assert.equal(lost(s,'extra',['box','train']),2);
    assert.equal(lost(s,'extra',[...both,'open'],tasks),-1);
  }
  console.log('排演检查',checked,'组前情、版本、历史与目标');
}

function testPress() {
  // 观测后再选章面。未露角时不准对两张暗牌分别给出依赖牌色的第一步。
  function outcome(card,side,gilt,variant='original') {
    const need=2+Number(gilt)+Number(card!==side);
    if (need<=3+Number(variant==='extra')) return [1,Number(gilt)];
    return variant==='instant' && gilt ? [1,0] : [0,0];
  }
  const cards=[0,1];
  const total = results=>results.reduce(([a,b],[pass,star])=>[a+pass,b+star],[0,0]);
  for(const side of cards) {
    const pair=(x,b=true)=>total(cards.map(c=>outcome(c,side,b,x)));
    assert.deepEqual(pair('original',false),[2,0]);
    assert.deepEqual(pair('original'),[1,1]);
    assert.deepEqual(pair('late'),[1,1]);
    assert.deepEqual(pair('extra'),[2,2]);
    assert.deepEqual(pair('instant'),[2,1]);
    assert.deepEqual(total(cards.map(c=>outcome(c,c,true))),[2,2]);
  }
  // 牌背共有三类观察，无提示、红角、蓝角。每类可用四种操作，列出全部 64 种固定策略。
  const choices=[...rows(cards,2)];
  const strategies=[...rows(choices,3)].map(plan=>total([...rows(cards,2)].map(([c,seen])=>{
    const [side,gilt]=plan[seen?c+1:0];
    return outcome(c,side,!!gilt);
  })));
  assert.equal(strategies.length,64);
  assert.equal(Math.max(...strategies.map(p=>p[1])),3);
  assert.equal(Math.max(...strategies.filter(p=>p[0]===4).map(p=>p[1])),2);
  console.log('双色印台　64 种策略。求稳可得星 2/4，最多得星 3/4');
}

function testNumbers() {
  const close=(x,y)=>assert(Math.abs(x-y)<1e-10, x+' vs '+y);
  // 扩产、累计点数、订单与提前获知。
  const stock = t=>[50+4*t,6*t];
  assert.deepEqual([20,22,25,30].map(stock),[[130,120],[138,132],[150,150],[170,180]]);
  assert.equal(Math.ceil(130/6),22);
  assert.deepEqual([204800,153600].map(goal=>[1,2].map(n=>goal-102400-25600*n)),[[76800,51200],[25600,0]]);
  assert.deepEqual([4,6].map(p=>[2,3,4].map(speed=>Math.ceil(p/speed))),[[2,2,1],[3,2,2]]);
  assert.deepEqual([0,10,20].map(cost=>(10+10+cost)/2-10),[0,5,10]);
  assert.deepEqual([3,4].map(n=>2*n-(3+n)),[0,1]);
  // 渡口赶工。胜负序列按整段预抽，提前达标不使用剩余项。
  function rush(limit,late,help) {
    const n=Math.floor((limit-2*Number(help))/(late?3:2));
    const goal=late?48:12, reward=late?16:4;
    let p=0;
    for (const seq of rows([0,1],n)) {
      const k=seq.reduce((a,b)=>a+b);
      if (k*reward>=goal) p+=0.8**k*0.2**(n-k);
    }
    return [n,p];
  }
  for (const [limit,late,values] of [
    [10,false,[[5,0.94208],[4,0.8192]]],[10,true,[[3,0.512],[2,0]]],
    [11,true,[[3,0.512],[3,0.512]]],[12,true,[[4,0.8192],[3,0.512]]]
  ]) values.forEach(([n,p],i)=>{const r=rush(limit,late,!!i);assert.equal(r[0],n);close(r[1],p);});
  close(0.8**5,0.32768);
  close(0.8**10,0.1073741824);
  // 缺页：找不到时每次得到一枚残片。两枚兑换。另需交件或跑柜台的动作各记一次。
  const pages = (deliver,trade) => [...rows([0,1],3)].filter(sequence=>{
    const tries=3-deliver, first=sequence.indexOf(1);
    if (first>=0 && first<tries) return true;
    return trade!==null && tries>=2+trade;
  }).length;
  assert.deepEqual([pages(0,null),pages(1,null),pages(1,0),pages(1,1)],[7,6,8,6]);
  const price=15+(7-6)/(2/5+3/5);
  assert.equal(price,16);
  close(6+(price-15)*2/5,7-(price-15)*3/5);
  console.log('扩产、成长与切换、交期、随机与保底、供需示意交点通过');
}

verifyPreviousDay();
testQuay();
testPress();
testNumbers();
