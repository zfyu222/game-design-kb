// 两道新题的核对。与网页的规则复算分开，这里只接受原答卷与明确的纸面假设。
'use strict';
const assert = require('node:assert/strict');
const {createHash} = require('node:crypto');
const data = require('./transfer.json');
const hash = s => createHash('sha256').update(s,'utf8').digest('hex');
assert.equal(data.question_sha256, '1c4d255cce65fe65acdb8230fe68f72f589ea923811d7026fc443d2561766478');
assert.equal(hash(JSON.stringify(data.questions,null,2)),data.question_sha256);
assert.deepEqual(data.questions.map(q=>[q.id,q.checks.length]),[['A',3],['B',3]]);
assert.deepEqual(data.deliveries.map(r=>r.id),['A','B']);
for (const row of data.deliveries) {
  assert.equal(hash(row.answer),row.answer_sha256);
  assert.equal([...row.answer].length,row.answer_chars);
  assert.equal(hash(data.skill_at_test),row.calls[0].hash);
  assert.equal(row.read_chars,row.calls.reduce((n,v)=>n+v.chars,0));
  console.log(row.id, row.calls.length, '次查阅，共',row.read_chars,'字符。答卷',row.answer_chars,'字符');
}

// 只计从全空档走到第一次回港的合法航行。停留和无效点按不计。
function bay(early) {
  const ring = 'HABCDE', all = [];
  function visit(p, power, cargo, log) {
    if (p === 'H' && log.length) {
      all.push({cargo, power, log});
      return;
    }
    const x = ring.indexOf(p);
    const loads = [cargo];
    if ('ABC'.includes(p) && !cargo.includes(p)) loads.push(cargo + p);
    for (const after of loads) {
      const cost = after.includes('A') ? 2 : 1;
      if (cost > power) continue;
      const exits = [ring[(x+1)%6],ring[(x+5)%6]];
      if (p === 'C' && early && after.includes('B')) exits.push('H');
      for (const dest of exits)
        visit(dest, power-cost, after, [...log,p+(cargo===after?'':'*')+'('+power+')']);
    }
  }
  visit('H',7,'',[]);
  return all.filter(t=>t.cargo.length === 3);
}

const ordinary = bay(false), extra = bay(true);
const route = t => t.log.map(x=>x.split('(')[0]).join(' ')+' H';
assert.deepEqual(ordinary.map(route).sort(),[
  'H A B C* B* A* H', 'H A B* C* B A* H', 'H E D C* B* A* H'
].sort());
assert.equal(extra.length,4);
assert.deepEqual(extra.filter(e=>!ordinary.some(o=>route(o)===route(e))).map(route),['H A* B* C* H']);
assert(extra.every(x=>!x.power));
console.log('正常规则下同船得章的点按路线',ordinary.map(route),'吊闸轮即开通时增至',extra.length,'条');

// 逐趟验收。到港先结算，失航只撤销本趟。星号表示手动吊货。
function trip(saved, route) {
  let cargo = '', p = 'H', power = 7;
  const log = [power];
  for (const leg of route.split(' ')) {
    const dest = leg[0];
    const d = Math.abs('HABCDE'.indexOf(dest)-'HABCDE'.indexOf(p));
    const gate = saved.includes('B') && [p,dest].sort().join('')==='CH';
    assert(d===1 || d===5 || gate, p+'→'+dest);
    power -= cargo.includes('A') ? 2 : 1;
    assert(power>=0);
    log.push(power);
    p = dest;
    if (p==='H') return {log,saved:[...(saved+cargo)].sort().join(''),gold:cargo.length===3};
    if (power < (cargo.includes('A')?2:1)) return {log,saved,tow:true};
    if (leg[1]==='*') {
      assert('ABC'.includes(dest) && !(saved+cargo).includes(dest));
      cargo+=dest;
    }
  }
  throw Error('路线没有回港或失航');
}
assert.deepEqual(trip('','A* B* A H'),{log:[7,6,4,2,0],saved:'AB',gold:false});
assert.deepEqual(trip('AB','C* H'),{log:[7,6,5],saved:'ABC',gold:false});
assert.deepEqual(trip('','A B* C* B A* H'),{log:[7,6,5,4,3,2,0],saved:'ABC',gold:true});
assert.deepEqual(trip('','A* B* C* D'),{log:[7,6,4,2,0],saved:'',tow:true});
assert.deepEqual(trip('','A B* A H'),{log:[7,6,5,4,3],saved:'B',gold:false});
assert.deepEqual(trip('B','A* B C* H'),{log:[7,6,4,2,0],saved:'ABC',gold:false});
assert.deepEqual(trip('B','A* B C* D'),{log:[7,6,4,2,0],saved:'B',tow:true});
assert.throws(()=>trip('','A* B* C* H'),/C→H/);

// 题 B 只核文本预算及最关键的一条反例。模型假定句末可离开。
const rows = data.deliveries[1].answer.split('\n').filter(r=>/^\|\d\d\|/.test(r));
assert.deepEqual(rows.map(r=>Number(r.split('|')[1])),Array.from({length:18},(_,i)=>i+1));
assert.equal(new Set(rows.map(r=>r.split('|')[3])).size,18);
// 主角先在柜台确认，见过夏芦。选 10 后，分别在 12、13、14、15 说完时离开。
// 原稿只有试成与否，01→02 由未试成放行。改稿把 13 完成后的样票留在她手里。
function returnToWashhouse(last, fixed) {
  const agreed = last >= 15;
  const kept = fixed && last >= 13;
  return {canRepeat02:!(agreed || kept),canRepeat10:!(agreed || kept),canChoose16:agreed,
          canResume:kept && !agreed};
}
const stops = [12,13,14,15];
for (const fix of [false,true]) {
  const repeats = stops.filter(n=>n>=13 && returnToWashhouse(n,fix).canRepeat02);
  assert.deepEqual(repeats,fix ? [] : [13,14]);
  assert.deepEqual(stops.filter(n=>returnToWashhouse(n,fix).canChoose16),[15]);
  if (fix) assert.deepEqual(stops.filter(n=>returnToWashhouse(n,fix).canResume),[13,14]);
  console.log(fix ? '样票留在手中' : '按未试成重置', '见过示范却仍能选回 02 的离开点',repeats);
}
console.log('两道题的档案、航行路线、十八句及四个离场时点核对通过。');
