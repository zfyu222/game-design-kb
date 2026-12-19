// 用 node knowledge_base/design/research/order/check.cjs 复算。无第三方依赖，不改文件。
'use strict';
const assert = require('node:assert/strict');
const {start, actions, can, step, replay, ledger, linView, heView, reply, askAgain, examples} =
  require('../../project/whistle/rules.js');

const key = value => JSON.stringify(value);
const ids = Object.keys(actions);

// 独立从行动记录计算各人的见闻，避免用待检验的状态本身作答案。
function facts(path) {
  const did = id => path.includes(id);
  const leave = path.find(id => ['hand','flag','north','dusk'].includes(id));
  const sent = did('hand') || did('flag');
  const heard = did('give') && (!leave || path.indexOf('give') < path.indexOf(leave));
  return {
    lin: did('lin'), he: did('he'),
    word: did('vow') ? 'vow' : did('decline') ? 'decline' : 'none',
    whistle: did('give') ? 'back' : did('find') ? 'held' : 'lost',
    first: did('stamp') ? 'lin' : did('sign') ? 'he' : 'none',
    runner: sent ? leave : leave ? 'north' : 'here',
    heard, closed: did('dusk')
  };
}
function permitted(path) {
  if (path.includes('dusk')) return [];
  const did = id => path.includes(id);
  const offer = !did('find') && !did('vow') && !did('decline') && !did('hand') && !did('flag');
  const canRun = !['give','hand','flag','north'].some(did);
  const blank = !did('sign') && !did('stamp');
  const found = ['dusk'];
  if (!did('lin')) found.push('lin');
  else {
    if (offer) found.push('vow','decline');
    if (!did('find')) found.push('find');
    else if (!did('give')) found.push('give');
    if (canRun && blank) found.push('stamp');
    if (canRun && did('sign')) found.push('flag');
  }
  if (!did('he')) found.push('he');
  else {
    if (!['hand','flag','north'].some(did)) found.push('north');
    if (canRun && blank) found.push('sign');
    if (canRun && did('stamp')) found.push('hand');
  }
  return found.sort();
}
function camp() {
  const open = new Set(), closed = new Set(), edges = new Set(), endings = new Set();
  const seenLin = new Map(), seenHe = new Map();
  let count = 0, longest = 0, fetchedFirst = 0;
  const costs = {};
  // 同一组可见的事实，角色的记录和收场回应不能受隔岸私事影响。
  function agree(map, visible, text) {
    const k = key(visible);
    if (map.has(k)) assert.equal(map.get(k), text, k);
    else map.set(k, text);
  }
  function visit(path, s) {
    const history = facts(path);
    assert.deepEqual(s, history, path.join(' '));
    assert.equal(new Set(path).size, path.length);
    (s.closed ? closed : open).add(key(s));
    const {lin, he, first, word, runner, whistle, heard} = history;
    const said = runner === 'flag' || runner === 'hand';
    agree(seenLin, [lin,word,first === 'lin',runner,whistle === 'back',history.closed], key([linView(s),reply(s),askAgain(s, "林岚")]));
    agree(seenHe, [he,first === 'he',runner,heard], key([heView(s),askAgain(s, "禾青")]));
    assert.equal(Boolean(askAgain(s,'禾青')), !s.closed && he && runner === 'here');
    assert.equal(Boolean(askAgain(s,'林岚')), !s.closed && lin);
    assert.equal(/听见哨声/.test(heView(s)), heard);
    assert.equal(/北行/.test(linView(s)), runner === 'north');
    const legal = ids.filter(id => can(s, id)).sort();
    assert.deepEqual(legal, permitted(path));
    Object.freeze(s);
    for (const id of [...ids,'unknown']) {
      const next = step(s, id);
      if (!legal.includes(id)) {
        assert.equal(next, s);
        continue;
      }
      assert.notDeepEqual(next, s);
      edges.add(key([s,id,next]));
      if (id === 'dusk') assert.equal(actions.dusk.scene(s).includes('北行'), runner === 'here');
      visit([...path, id], next);
    }
    if (!s.closed) return;
    count++;
    longest = Math.max(longest, path.length);
    if (said && path.indexOf('find') >= 0 && path.indexOf('find') < path.indexOf(runner)) fetchedFirst++;
    const table = ledger(s);
    endings.add(key(table));
    assert.equal(table.length, 6);
    const reality = [said || whistle === 'back', !said, whistle === 'lost'];
    const display = [!table[0][1].includes('多守'),table[1][1].includes('赶上'),table[2][1].includes('保住')];
    assert.deepEqual(display, reality);
    const out = reality.map(Number).join('');
    costs[out] = (costs[out] || 0) + 1;
    assert.deepEqual(replay(path).state, s);
  }
  visit([], start());
  assert.deepEqual([open.size,closed.size,edges.size,count,longest,fetchedFirst], [104,75,264,896,8,128]);
  assert.deepEqual(costs, {'110':322,'101':34,'011':119,'100':196,'010':225});
  assert.equal(endings.size,47);
  for (const bad of ['give','lin stamp hand','he sign flag','he sign lin north flag','lin find give he sign',
                     'lin vow decline','lin he stamp sign','lin stamp he hand north','dusk lin']) {
    assert.throws(() => replay(bad.split(' ')), /这里不能执行/);
  }
  const differences = examples.map(({paths}) => {
    const [a,b] = paths.map(p => replay(p).state);
    assert(a.closed && b.closed);
    const values = s => [...ledger(s),['回应',reply(s)],['林岚',linView(s)],['禾青',heView(s)]];
    const right = values(b);
    return values(a).filter(([,x],i) => x !== right[i][1]).map(([k]) => k).join(' ');
  });
  assert.deepEqual(differences, [
    '南渡 铜哨', '跑单 林岚 禾青', '换岗 家书 跑单 林岚 禾青',
    '答复 回应 林岚', '换岗 家书 跑单 林岚 禾青', '禾青'
  ]);
  console.log('换岗之前', {open:open.size,closed:closed.size,edges:edges.size,count,longest,
                          ledgers:endings.size,fetchedFirst,costs,examples:examples.length});
}

// 小型纸面问题。先由起点穷举，再从指定目标沿反向边找回所有仍有解的局面。
function inspect(initial, follow, win) {
  const all = new Map(), reverse = new Map(), reached = new Set(), todo = [initial];
  while (todo.length) {
    const s = todo.pop(), k = key(s);
    if (all.has(k)) continue;
    all.set(k,s);
    if (win(s)) reached.add(k);
    for (const next of follow(s)) {
      const k2 = key(next);
      if (!reverse.has(k2)) reverse.set(k2,new Set());
      reverse.get(k2).add(k);
      if (!all.has(k2)) todo.push(next);
    }
  }
  for (const current of reached)
    for (const previous of reverse.get(current) || []) reached.add(previous);
  return {states:[...all.values()], blocked:[...all].filter(([k])=>!reached.has(k)).map(([,s])=>s)};
}
function birds(middle, goal) {
  // 红窗打开后能一直照镜子。风铃从蓝窗背后移到中间，不会多出第二次取风。
  const after = ([order,bell,done]) => {
    const next = [], wind = 1 + Number(bell) - order.length;
    assert(wind >= 0);
    if (done) return next;
    if (order.includes('红')) next.push([order,bell,false]);
    if (wind) for (const c of '红蓝') if (!order.includes(c)) next.push([order+c,bell,false]);
    if (order && !bell && (middle || order.includes('蓝'))) next.push([order,true,false]);
    if (order.length === 2) next.push([order,bell,true]);
    return next;
  };
  return inspect(['',false,false],after,([order,,done])=>done && (!goal || order[0]===goal));
}
function hall(fix) {
  // 旧册、新排表、确认西厅、阿禾听过、单据进度。单据 0 未领，1 持有，2 已交。
  function next([old,fresh,known,heard,ticket]) {
    if (ticket === 2) return [];
    const out = [];
    if (!old) out.push([1,fresh,known,heard,ticket]);
    if (!fresh) out.push([old,1,1,heard,ticket]);
    if (!known) for (const present of [0,1]) out.push([old,fresh,1,present,1]);
    if (fix && known && !ticket) out.push([old,fresh,1,heard,1]);
    if (ticket) out.push([old,fresh,known,heard,2]);
    return out;
  }
  const g = inspect([0,0,0,0,0],next,s=>s[4]===2);
  assert.deepEqual([0,1,2].map(i=>g.states.filter(s=>s[4]===i).length),[4,8,8]);
  assert.equal(g.blocked.length,fix ? 0 : 2);
  assert.equal(g.blocked.filter(x=>next(x).length).length,fix ? 0 : 1);
  assert(g.blocked.every(x=>x[1] && !x[4]));
}
function exhibition() {
  // 拍、听后中断、复制、交甲、交乙、封版。封版或条件不成立均留在原地。
  const follow = ([a,b,closed]) => {
    const current = [a,b,closed];
    return closed ? Array(6).fill(current) : [
      a ? current : [1,b,0], b ? current : [a,1,0],
      b >= 2 ? current : [a,2,0], a === 1 ? [2,b,0] : current,
      b === 2 ? [a,3,0] : current, a === 2 || b === 3 ? [a,b,1] : current
    ];
  };
  const result = inspect([0,0,0],follow,s=>s[2]);
  assert.deepEqual([result.states.length,result.states.filter(x=>x[2]).length,result.blocked.length],[18,6,0]);
  assert.equal(result.states.flatMap(follow).length,108);
}
function otherCases() {
  // 交货后只付一次，老本可以掩盖漏付。收稿次数可能高估或低估收齐的种类。
  let orders = 0, missing = 0, cannotPay = 0;
  for (const made of [0,1,2]) for (const cash of [0,6]) for (const fix of [false,true]) {
    let balance = cash, stock = 2, complete = false;
    for (let i=0;i<2;i++) if (!complete && stock === 2) {
      stock -= 2;
      complete = true;
      if (fix || made === 2 || 2-made === 2) balance += 6;
    }
    orders++;
    if (balance === cash) missing++;
    if (balance < 6) cannotPay++;
    assert.equal(stock,0);
    assert.equal(balance-cash, !fix && made===1 ? 0 : 6);
  }
  assert.deepEqual([orders,missing,cannotPay],[12,2,1]);
  const bundles = [1,2,3];
  const routes = bundles.flatMap(x=>[[x],...bundles.map(y=>[x,y])]);
  const mistakes = routes.filter(path=>(path.reduce((a,b)=>a|b,0)===3)!==(path.length>=2));
  assert.deepEqual(mistakes,[[1,1],[2,2],[3]]);
  let early = 0, late = 0, turns = 0;
  for (const first of ['替班','领签','空']) for (const second of ['替班','领签','空']) {
    if (first === second && first !== '空') continue;
    turns++;
    const present = first === '替班', ticket = first === '领签' || second === '领签';
    if (present !== (present || second === '替班')) late++;
    if (present !== (present && ticket)) early++;
    assert.equal(present && ticket,first === '替班' && second === '领签');
  }
  assert.deepEqual([turns,late,early],[7,2,1]);
  function cinema([light,tape]) {
    const choices = [[light,tape]];
    if (tape === 1) return [...choices,[light,0],[light,2],[light,2]];
    if (!light) choices.push([true,tape]);
    if (!tape) choices.push([light,1]);
    if (tape === 2) choices.push([light,3]);
    return choices;
  }
  const theater = inspect([false,0],cinema,([light,tape])=>light && tape === 3);
  const upstairs = theater.states.filter(([,t])=>t!==1);
  assert.deepEqual([theater.states.length,upstairs.length,upstairs.filter(([,t])=>(t>=2)!==(t===3)).length],[8,6,2]);
}
camp();
for (const move of [false,true]) {
  const g = birds(move);
  assert.deepEqual([g.states.length,g.blocked.length],move ? [9,0] : [6,1]);
  assert.equal(birds(move,'红').blocked.some(([order])=>!order),!move);
  hall(move);
}
exhibition();
otherCases();
console.log('纸鸟、棋赛、展签、空白簿、校刊、花盆与试映带均通过。');
