/* 渡板 · 仅供策划排演。昨日的交接用《换岗之前》原有规则重放。 */
(function (root, camp) {
  'use strict';
  const shifts = ['早班', '午班', '晚班', '交料'];
  const versions = {
    base: ['原案', '开工自带一块，巡夜人另送一块。交料只认现板。'],
    extra: ['多送一板', '只在开局多给一块现板。其余和原案相同。'],
    shift: ['晚班拆匾', '晚班开工时不足两块，可占用整班把旧匾改成两板。'],
    settle: ['交料拆匾', '三班结束仍缺板时，可请渡工拆匾补足，不再占班。']
  };
  const starts = {
    sound: ['铜哨交还', ['lin','find','give','dusk']],
    runner: ['禾青传讯', ['he','sign','lin','flag','dusk']],
    both: ['口信与哨声', ['lin','stamp','he','hand','find','give','dusk']],
    missed: ['无人传讯', ['lin','vow','find','dusk']]
  };
  const goals = {plaque:'保留旧匾', box:'送出账箱', roof:'修好北棚'};
  const jobs = {
    train: '教阿棠拆船', box: '封装工账', roof: '补北棚', idle: '留板等一班',
    saw: '晚班拆匾', open: '交板开渡', sacrifice: '拆匾开渡', close: '今夜停渡'
  };
  const histories = [
    {title:'午车等不了', source:'missed', version:'base', route:['train'], want:['box'],
      note:'先试昨晚有人传讯的同一步。总共还是两块，哪一班有人送来？'},
    {title:'多一块仍不够', source:'runner', version:'extra', route:['box','train'], want:[],
      note:'午班才教，阿棠的两块板何时到？回到早班，把前两步对调。'},
    {title:'两件都想做', source:'sound', version:'shift', route:['train','box','roof'], want:[],
      note:'早、午、晚都有人用板。切到交料拆匾，再试着连旧匾也保住。'}
  ];

  function supply(previous) {
    if (!previous.closed) throw Error('必须先让暮钟响起。');
    return camp.sounded(previous) || camp.sent(previous) ? 0 : 2;
  }
  function start(source, version) {
    if (!Object.hasOwn(starts, source) || !Object.hasOwn(versions, version)) throw Error('未知的前情或规则');
    const previous = camp.replay(starts[source][1]).state;
    const delivery = supply(previous);
    return {
      source, version, delivery, turn:0,
      boards:1 + Number(version === 'extra') + Number(delivery === 0),
      train:-1, box:false, roof:false, plaque:true, result:null
    };
  }
  function list(s) {
    if (s.result) return [];
    const choices = [];
    if (s.turn === 3) {
      if (s.boards >= 2) choices.push('open');
      else if (s.version === 'settle') choices.push('sacrifice');
      return [...choices, 'close'];
    }
    if (s.boards > 0) {
      if (s.train < 0) choices.push('train');
      if (!s.box && s.turn < 2) choices.push('box');
      if (!s.roof) choices.push('roof');
    }
    if (s.turn === 2 && s.boards < 2 && s.version === 'shift') choices.push('saw');
    return [...choices, 'idle'];
  }
  function step(s, id) {
    if (!list(s).includes(id)) throw Error('这时不能执行 ' + id);
    const next = {...s};
    if (s.turn === 3) {
      if (id === 'open') next.boards -= 2;
      if (id === 'sacrifice') {
        next.boards = 0;
        next.plaque = false;
      }
      next.result = id;
      return next;
    }
    if (id === 'saw') {
      next.plaque = false;
      next.boards += 2;
    } else if (id !== 'idle') {
      next.boards--;
      if (id === 'train') next.train = s.turn;
      else next[id] = true;
    }
    next.turn++;
    if (next.turn === s.delivery) next.boards++;
    // 午班或晚班才开拆，回料都在交料之后。此处只发早班的两块。
    if (next.turn === 2 && next.train === 0) next.boards += 2;
    return next;
  }
  function walk(source, version, route) {
    const states = [start(source,version)];
    for (const id of route) {
      const prev = states.at(-1);
      if (!list(prev).includes(id)) return {states, blocked:id, last:prev};
      states.push(step(prev,id));
    }
    return {states, blocked:null, last:states.at(-1)};
  }
  function reaches(s, want) {
    if (want.some(k => !Object.hasOwn(goals,k))) throw Error('不认识的附加目标');
    return (s.result === 'open' || s.result === 'sacrifice') && want.every(k => s[k]);
  }
  // 得到一条合法后续即可证明存在。列全以核对无解，也可比较会不会牺牲旧匾。
  function all(s, route = []) {
    if (s.result) return [{route, end:s}];
    return list(s).flatMap(id => all(step(s, id), [...route, id]));
  }
  function solve(s, want = []) {
    const results = all(s).filter(r => reaches(r.end, want));
    const sample = results.find(r => r.end.plaque) || results[0] || null;
    return {possible:results.length > 0, sample, count:results.length};
  }
  // 给定还想做的事，只展示再也不能多保一项的组合。保留性质不同的取舍。
  function tradeoffs(s, want) {
    const candidates = [];
    for (const {end} of all(s)) {
      if (!reaches(end,[])) continue;
      const kept = want.filter(k=>end[k]);
      if (candidates.some(x=>kept.every(k=>x.includes(k)))) continue;
      for (let i=candidates.length-1;i>=0;i--) {
        if (candidates[i].every(k=>kept.includes(k))) candidates.splice(i,1);
      }
      candidates.push(kept);
    }
    return candidates.map(goals=>({goals, sample:solve(s,goals).sample}));
  }
  function inspect(source, version, route, want = []) {
    const trip = walk(source, version, route);
    const firstLost = trip.states.findIndex(s => !solve(s, want).possible);
    return {...trip, firstLost, future:solve(trip.last, want)};
  }
  const api = {shifts, versions, starts, goals, jobs, histories, supply, start, list,
               step, walk, reaches, all, solve, tradeoffs, inspect};
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.Ferry = api;
})(globalThis, typeof module !== 'undefined' && module.exports
  ? require('../whistle/rules.js') : globalThis.CampStudy);
