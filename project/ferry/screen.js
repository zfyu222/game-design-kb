/* 操作和展示。只用 ledger.js 的规则推演，不读取玩家存档。 */
(() => {
  'use strict';
  const F = globalThis.Ferry;
  const get = id => document.getElementById(id);
  const el = (tag, str, name = '') => {
    const e = document.createElement(tag);
    if (str) e.textContent = str;
    if (name) e.className = name;
    return e;
  };
  const control = (fn, name) => {
    const b = el('button', '', name);
    b.type = 'button';
    b.addEventListener('click', fn);
    return b;
  };
  let source = 'sound', version = 'base', route = [], want = [];
  const shift = i => F.shifts[i];
  const titles = ids => ids.map(id => F.jobs[id]).join(' → ');
  const aim = (keys=want) => ['开渡', ...keys.map(k => F.goals[k])].join('、');
  const stage = i => shift(i)+' · '+F.jobs[route[i]];
  const verdict = run => run.future.possible
    ? (run.last.result ? '已达成' : '仍可达成')
    : run.firstLost === 0 ? '开局就无法兼得' : shift(run.firstLost-1)+'错过';
  const forecast = s => {
    const due = [];
    if (s.delivery > s.turn) due.push('巡夜人晚班送来 1 块');
    if (s.train === 0 && s.turn < 2) due.push('阿棠晚班交回 2 块');
    if (s.train > 0) due.push('阿棠的 2 块明天才到');
    return due.join('，');
  };
  const detail = (s, id) => ({
    train:s.turn ? '现在搭架，两块回料赶不上今晚。' : '现在搭架，晚班开始时收回两块。',
    box:'工账赶上午车，河对岸的工人如期领钱。',
    roof:'下雨之前给北棚的人留个干铺位。',
    idle:s.turn === 2 ? '直接交料，手上的木板都留着。' : '这班不接活，木板留到下一班。',
    saw:'占去晚班，拆下两块。匾上的名字再也认不全。',
    open:'交给渡工修船，今夜两岸通行。',
    sacrifice:'渡工补足缺的 '+(2-s.boards)+' 块。修好船，旧匾上的名字就认不全了。',
    close:s.boards < 2 ? '渡船系在岸边，过河的人要等一夜。' : '有板也能决定不开船，过河的人要等一夜。'
  })[id];
  const cost = id => ({
    idle:'留板', saw:'＋2', open:'−2', sacrifice:'拆匾', close:'留板'
  })[id] || '−1';

  for (const [id, arr] of Object.entries(F.starts)) get('source').add(new Option(arr[0], id));
  for (const [id, arr] of Object.entries(F.versions)) get('version').add(new Option(arr[0], id));
  get('preset').add(new Option('自己安排', ''));
  F.histories.forEach((s,i) => get('preset').add(new Option(s.title, String(i))));
  for (const [k, name] of Object.entries(F.goals)) {
    const label = el('label'), input = el('input');
    input.type = 'checkbox';
    input.value = k;
    input.addEventListener('change', () => {
      want = Object.keys(F.goals).filter(key => get('goals').querySelector('[value="'+key+'"]').checked);
      draw('保留排班，重新检查'+aim()+'。');
    });
    label.append(input, name);
    get('goals').append(label);
  }
  function rewind(i) {
    const msg = '回到'+stage(i)+'之前。';
    route = route.slice(0,i);
    draw(msg, true);
  }
  get('undo').onclick = () => { if (route.length) rewind(route.length-1); };
  get('clear').onclick = () => {
    route = [];
    draw('已回到早班。保留昨夜、今天的约定和所选目标。', true);
  };
  get('source').onchange = e => { source=e.target.value; draw('已换昨夜的传讯，重算送板时间。'); };
  get('version').onchange = e => { version=e.target.value; draw('按「'+F.versions[version][0]+'」重算。'); };
  get('preset').onchange = e => {
    const i = e.target.value;
    if (i === '') {route=[];want=[];draw('留用当前前情和规则，重新安排。');return;}
    const x = F.histories[Number(i)];
    source = x.source;
    version = x.version;
    route = [...x.route];
    want = [...x.want];
    draw(x.note,false,i);
  };

  function timetable(run) {
    const time = get('clock'), book = get('book'), opening = run.states[0];
    const row = text => book.append(el('li',text));
    time.replaceChildren();
    book.replaceChildren();
    row('开班有 1 块。'+(version==='extra'?'另外赠 1 块。':'')+
      (opening.delivery ? '巡夜人还在补觉，晚班送来 1 块。' : '巡夜人已送来 1 块。')+
      '早班共 '+opening.boards+' 块。');
    for (let i=0; i<4; i++) {
      const s = run.states[i], id = route[i], item = el('li');
      const current = s && !id;
      const e = id ? control(()=>rewind(i), 'past') : el('div');
      e.append(el('b',shift(i)),el('span',s?s.boards+' 块可用':'尚未轮到'),
        el('strong',id?F.jobs[id]:current?'待安排':'—'));
      if (current) item.setAttribute('aria-current','step');
      if (id) {
        const t = run.states[i+1];
        const receive = i===1 && s.delivery===2, trained = i===1 && s.train===0;
        const spent = id==='sacrifice' ? '拆下 '+(2-s.boards)+' 块补足，一并交出 2 块'
          : ['close','idle'].includes(id)?'未用板':cost(id)+' 块';
        e.append(el('span','回到这一步之前','sr'));
        e.title = '回到这一步之前';
        row(stage(i)+'，'+spent+'。'+(receive?'巡夜人送来 1 块。':'')+
          (trained?'阿棠交回 2 块。':'')+(id==='train' && i!==0?'回料赶不上今晚。':'')+
          (i<3?'到'+shift(i+1):'交料后')+'余 '+t.boards+' 块。');
      }
      item.append(e);
      time.append(item);
    }
  }
  function showChoices(run) {
    const s = run.last, box = get('choices'), now = get('now');
    box.replaceChildren();
    if (s.result) {
      now.textContent = s.result==='close' ? '今夜停渡，船灯熄了' : '两岸通行，船已离岸';
      const outcomes = [s.box?'账箱赶上了午车。':'工账要等下一班车。',s.roof?'北棚今夜不漏雨。':'北棚还有人挪铺避雨。',
        s.plaque?'匾上的名字还在。':'匾已拆，渡工的名字残缺了。'];
      box.append(el('p',outcomes.join(''),'ending'));
      box.append(el('p','点上方任一已办的事，回到那一步之前。','small'));
      return;
    }
    now.textContent = shift(s.turn)+(s.turn===3 ? ' · 渡船开不开' : ' · 这班做什么');
    if (s.turn === 3 && s.boards < 2 && s.version !== 'settle')
      box.append(el('p','还差 '+(2-s.boards)+' 块，今晚已无处补料。','notice'));
    if (s.turn < 3 && !s.boards && !F.list(s).includes('saw'))
      box.append(el('p','没有现板，这一班只能等。','notice'));
    for (const id of F.list(s)) {
      const t = F.step(s,id), future = F.solve(t,want);
      const yes = future.possible;
      const label = yes ? (t.result?'达成目标':'仍有路')
        : run.future.possible ? (id==='close'?'放弃开渡':'这步错过')
        : want.length && F.solve(t).possible ? '可开渡' : '无法开渡';
      const b = control(() => {
        route.push(id);
        draw('已选「'+F.jobs[id]+'」，余 '+t.boards+' 块。',true);
      },'job');
      const info = el('span');
      info.append(el('strong',F.jobs[id]),el('span',detail(s,id),'hint'));
      b.append(el('span',cost(id),'cost'),info,
        el('span',label,'tag '+(yes?'good':run.future.possible?'warn':'quiet')));
      box.append(b);
    }
  }
  function alternatives(run) {
    const panel = get('solution'), text = get('path'), title = get('suggestion');
    panel.open = false;
    panel.hidden = !!run.last.result && run.future.possible;
    text.replaceChildren();
    if (panel.hidden) return;
    if (run.future.possible) {
      title.textContent = '看一条可行的后续';
      text.append(el('p',titles(run.future.sample.route)));
      return;
    }
    const i = Math.max(0,run.firstLost - 1);
    if (run.firstLost===0) {
      title.textContent = '从早班重排，哪些事可以兼顾';
      for (const option of F.tradeoffs(run.states[0],want)) {
        const p = el('p');
        p.append(el('strong',aim(option.goals)),el('span',titles(option.sample.route)));
        text.append(p);
      }
      text.append(el('p','只比较勾选的事。要取舍哪一项，可在上方改选。','small'));
    } else {
      title.textContent = '回看最后一次能改主意的机会';
      const p = el('p');
      p.append(el('strong','从'+shift(i)+'重新选'),el('span',titles(F.solve(run.states[i],want).sample.route)));
      text.append(p);
    }
    if (route.length) {
      const undo = control(()=>rewind(i),'earlier');
      undo.textContent = '回到'+shift(i)+'再试';
      text.append(undo);
    }
  }
  function assess(run) {
    const s = run.last, yes = run.future.possible;
    const v = get('judgment');
    v.className = yes?'pass':'fail';
    const top = yes ? (s.result?'所选目标已达成':want.length?'还能一起办到':'今晚还能开渡') :
      run.firstLost===0 ? '从开局就无法兼得' : shift(run.firstLost-1)+'已错过机会';
    let why;
    if (yes) {
      const keeps = run.future.sample.end.plaque;
      why = s.result ? aim()+'。' : !s.plaque?'旧匾已拆。接下来仍能做到所选的事。'
        : keeps?'至少有一种安排可以保住旧匾。':'要保住所选目标，就得拆掉旧匾。';
    } else {
      const when = run.firstLost ? '选了「'+F.jobs[route[run.firstLost-1]]+'」后，' : '按当前前情和约定，';
      const main = F.solve(s).possible;
      why = when+(want.length?'无法同时做到'+aim()+'。':'已无法开渡。');
      if (want.length) why += main ? (s.result?'渡船已经开了。':'单看开渡仍有路。') : '现在也无法开渡。';
    }
    v.replaceChildren(el('strong',top),el('p',why));
    alternatives(run);
    const alt = get('others');
    alt.replaceChildren();
    for (const [key,[title]] of Object.entries(F.versions)) {
      if (key===version) continue;
      const trial = F.inspect(source,key,route,want);
      const b = control(() => {version=key;draw('按「'+title+'」重算。',true);},'variant');
      const label = trial.blocked ? shift(trial.states.length-1)+'无法照做' : verdict(trial);
      b.append(el('span',title),el('strong',label,
        trial.blocked?'quiet':trial.future.possible?'good':'warn'));
      b.title = '切换为'+title;
      alt.append(b);
    }
  }
  function draw(message, focus=false, preset='') {
    const run = F.inspect(source,version,route,want), s = run.last;
    if (run.blocked) {
      message += '原来的'+shift(run.states.length-1)+'「'+F.jobs[run.blocked]+'」无法照做，已回到这一步之前。';
      route = route.slice(0,run.states.length-1);
    }
    get('source').value = source;
    get('version').value = version;
    get('preset').value = preset;
    get('undo').disabled = !route.length;
    get('clear').disabled = !route.length;
    for (const c of get('goals').querySelectorAll('input')) c.checked = want.includes(c.value);
    get('stock').textContent = '现板 '+s.boards+' 块';
    const due=forecast(s);
    get('context').textContent = F.versions[version][1]+' '+
      (s.delivery===0 ? '昨夜换过岗，早班已送到。' : s.turn>=2 ? '巡夜人晚班送到。' : '昨夜无人换岗。')+
      (due?' '+due+'。':'');
    timetable(run);
    showChoices(run);
    assess(run);
    get('message').textContent = message;
    if (focus) {
      const heading = get('now');
      heading.focus({preventScroll:true});
      const r=heading.getBoundingClientRect();
      if (r.top<0 || r.bottom>window.innerHeight-70) get('day').scrollIntoView({block:'start'});
    }
  }
  draw('先按自己的想法排一班，或从「试一段」选一处争议。点击已排的班次可以回去重选。');
})();
