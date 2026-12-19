/* 初见排演。浏览器和离线复核共用一次记录的解释。游戏事实仍由 rules.js 决定。 */
(function (root) {
  'use strict';
  const node = typeof module !== 'undefined' && module.exports;
  const rules = node ? require('./rules.js') : root.CampStudy;
  const version = 'camp-first-1';
  const wording = {
    A: '要是找不着，还能请禾青跑一趟。',
    B: '不必先找哨，也能请禾青跑一趟。'
  };
  const questions = {
    intent: '刚才为什么这么做？按下那一步时，你以为接下来会怎样？',
    other: '当时还想过哪些做法？你是从什么时候想到的？',
    memory: '当时你觉得，得先找过铜哨才能请禾青上山吗？如果她去了，你以为会怎样？'
  };
  const asks = {askLin:'林岚', askHe:'禾青'};
  const keyMoves = ['find','north','hand','flag','dusk'];
  const maxAnswer = 600;
  function need(test, msg) {
    if (!test) throw new Error(msg);
  }
  // 局号是本页随机编号的前八位，主持人可经同意只抄局号，事后再核对缺失。
  function groupFor(code) {
    need(typeof code==='string' && /^[0-9a-f]{8}$/i.test(code),'局号应为八位十六进制数');
    return parseInt(code,16)%2 ? 'B':'A';
  }
  // 只有林岚在禾青尚可出发时的首次请求随分组改变。其他提示完全沿用原稿。
  function say(s, id, group) {
    const line = rules.actions[id].scene(s);
    if (id !== 'lin' || s.runner !== 'here') return line;
    need(line.includes(wording.A), '林岚的原话已改变，请更新排演版本');
    return line.replace(wording.A, wording[group]);
  }
  function replay(events, group) {
    need(typeof group==='string' && Object.hasOwn(wording,group), '版本不符');
    need(Array.isArray(events), '缺少步骤');
    let state = rules.start(), phase = 'camp', first = null, last = null, cue = null;
    const prompts = [];
    const moves = [];
    for (const id of events) {
      need(typeof id==='string' && phase!=='finish', '有多余的步骤');
      if (phase!=='camp') {
        if (phase==='result') {
          need(id==='recall','应先看结果');
          phase='memory';
        } else {
          need(id===phase, '提问次序不符');
          prompts.push(id);
          phase = id==='intent' ? 'other' : id==='memory' ? 'finish' : state.closed ? 'result' : 'camp';
        }
        continue;
      }
      if (Object.hasOwn(asks,id)) {
        const who=asks[id], line=rules.askAgain(state,who);
        need(line, '当前无法再问');
        last={title:'再问问'+who, line};
        continue;
      }
      need(rules.can(state,id),'当前行动不可用');
      if (id==='lin' && state.runner==='here') cue=moves.length;
      last={title:rules.actions[id].title, line:say(state,id,group)};
      state=rules.step(state,id);
      moves.push(id);
      if (!first && keyMoves.includes(id)) {
        first=id;
        phase='intent';
      } else if (state.closed) phase='result';
    }
    const before=first ? moves.slice(0,moves.indexOf(first)) : moves;
    return {state,phase,last,first,prompts,moves,cue,before};
  }
  // 导出只含分组、随机编号、已发生的步骤和自愿保留的回答。提示是否读懂由人判断。
  function record(run, group, events, answers=null) {
    const {phase}=replay(events,group);
    const row={version,run,group,events:[...events],status:phase==='finish'?'finish':'stop',answers};
    check(row);
    return row;
  }
  function check(row) {
    const obj = x => x!==null && typeof x==='object' && !Array.isArray(x);
    need(obj(row) && Object.keys(row).sort().join(',')==='answers,events,group,run,status,version','记录字段不完整或多余');
    need(row.version===version, '不是本轮初见记录');
    need(typeof row.run==='string' && /^[a-f0-9]{24}$/.test(row.run),'编号不符');
    need(groupFor(row.run.slice(0,8))===row.group,'局号与分组不符');
    const x=replay(row.events,row.group);
    need(row.status===(x.phase==='finish'?'finish':'stop'),'停止位置不符');
    if (row.answers!==null) {
      need(obj(row.answers) && Object.keys(row.answers).length===x.prompts.length,'回答数量不符');
      for (const key of x.prompts)
        need(Object.hasOwn(row.answers,key) && typeof row.answers[key]==='string'
          && row.answers[key].length<=maxAnswer,'缺少回答或文字太长');
    }
    return x;
  }
  const api={version,wording,questions,asks,keyMoves,maxAnswer,groupFor,replay,record,check};
  if (node) module.exports=api;
  else root.CampFirst=api;
})(globalThis);
