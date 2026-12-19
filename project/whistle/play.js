/* 两条排演各存一份行动顺序，所有文字和后果都由同一套规则复算。 */
(function (rules) {
  'use strict';
  const $ = selector => document.querySelector(selector);
  const game = $('#game'), review = $('#review');
  const names = ['甲路', '乙路'], routes = [[], []];
  const icons = {
    fire: '<path d="M14 2c1 7-5 8-4 13-2-1-3-3-3-5-7 10 1 15 7 15 6 0 11-4 8-12l-2 4C21 10 17 4 14 2Z"/><path d="M13 25c-4-2-1-5 2-8 0 3 5 6 1 8"/>',
    shed: '<rect x="3" y="6" width="22" height="16" rx="2"/><path d="m4 7 10 8L24 7M4 21l7-8m13 8-7-8"/>',
    forest: '<path d="M19 3 14 12h2l-5 8h15l-5-8h3ZM18 20v5M8 6l-5 9h3l-4 6h7m0 0v4"/>'
  };
  let current = 0, reviewing = false, preset = -1;
  let confirmAction = null;
  const same = (a, b) => a.length === b.length && a.every((id, i) => b[i] === id);
  const beforeDusk = ids => ids.filter(id => id !== 'dusk');
  const end = s => s.closed ? '已到暮钟' : '暮钟未响';

  function ask(title, message, onYes) {
    $('#confirm-title').textContent = title;
    $('#warning').textContent = message;
    const dialog = $('#confirm');
    dialog.returnValue = 'no';
    confirmAction = onYes;
    dialog.showModal();
  }
  $('#confirm').addEventListener('close', e => {
    const callback = confirmAction;
    confirmAction = null;
    if (e.target.returnValue === 'yes' && callback) callback();
  });

  // 插入的正文仅来自固定规则和本地常量。排演不读取地址栏、表单文字或外部内容。
  function choicesAt(at, state) {
    return Object.entries(rules.actions)
      .filter(([id, a]) => a.at === at && rules.can(state, id))
      .map(([id, a]) => {
        const type = ['hand','flag','north','find'].includes(id) ? 'cost'
          : ['lin','he'].includes(id) ? 'start' : '';
        return `<button data-act="${id}" class="choice ${type}">
          <strong>${a.title}</strong><small>${a.hint}</small></button>`;
      }).join('');
  }
  function place(state, area, at, tag, note, name = "") {
    const actions = choicesAt(at, state);
    const response = rules.askAgain(state, name);
    return `<section class="place ${area}"><header><span class="icon" aria-hidden="true">
      <svg viewBox="0 0 28 28">${icons[area]}</svg></span>
      <div><h3>${at}</h3><p class="tag">${tag}${name ? " · " + name : ""}</p></div></header>
      ${note ? `<p class="info">${note}</p>` : ''}
      ${actions ? `<div class="choices">${actions}</div>` : ''}
      ${response ? `<details class="again"><summary>再问问${name}</summary><p>${response}</p></details>` : ''}</section>`;
  }
  function places(s) {
    const fireNote = !s.lin ? '林岚守着火，没法离开。她手里捏着一截断绳。'
      : rules.sounded(s) ? '山谷有了回应。林岚把铜哨系在身边。'
      : s.whistle === 'held' ? '哨还在你手上。她在营火旁等。'
      : rules.sent(s) ? '驿脚上山了。还可以把失物送回来。'
      : s.first === 'lin' && s.runner === 'here' ? '单上有林岚的印。你还没把单递给禾青。'
      : s.runner === 'north' ? '北行牌已翻。她还在等哨声。'
      : '林岚在等。你可以先去别的地方。';
    const shedNote = rules.sent(s) ? '「上山」牌翻着。禾青已经走远了。'
      : s.runner === 'north' ? '「北行」牌翻着。禾青去赶车了。'
      : rules.sounded(s) ? '哨声已经传到这边。驿棚旁的车灯还亮着。'
      : !s.he ? '禾青抱着家书。隔河听不清营火旁的话。'
      : s.first === 'he' ? '禾青签过字，在等对岸的黄旗。'
      : '她要是还在这里，暮钟一响就会赶去寄信。';
    const forestNote = !s.lin ? '林路绕远。先去营火旁问问林岚。'
      : s.whistle === 'lost' ? '' : '你已经跑过一趟。南渡的船灯越漂越远。';
    return `<div class="places">${place(s, "fire", "营火", "斥候", fireNote, "林岚")}
      ${place(s, "shed", "驿棚", "驿脚", shedNote, "禾青")}
      ${place(s, "forest", "林缘", "西北小径", forestNote)}</div>`;
  }
  function scene(last, n) {
    return `<div class="scene"><span class="caption">${last ? `第 ${n} 步　·　${last.at}` : "日落前　·　暮松营地"}</span>
      <p>${last ? last.scene : "暮钟前，若哨声和驿脚的口信都没到，巡夜人就得再守一夜。"}</p></div>`;
  }
  function ledger(s) {
    const dusk = rules.actions.dusk;
    return `<section class="sheet"><h3>${s.closed ? "这一晚" : "眼下的安排"}</h3>
      <dl class="meter">${rules.ledger(s).map(([key, val]) => `<div><dt>${key}</dt><dd>${val}</dd></div>`).join("")}</dl>
      ${s.closed ? "" : `<button class="solid dusk" data-act="dusk">${dusk.title}</button><small>${dusk.hint}</small>`}</section>`;
  }
  function history(events, open) {
    if (!events.length) return '';
    return `<details class="history"${open ? " open" : ""}><summary>回看走过的 ${events.length} 步</summary><ol>
      ${events.map(e => `<li><b>${e.at}　${e.title}</b><p>${e.scene}</p></li>`).join("")}</ol></details>`;
  }
  function outcome(state, last, n) {
    return `<section class="sheet outcome">${scene(last, n)}
      <div><span class="caption">回到营火旁</span><p>${rules.reply(state)}</p></div>
      <p>这一晚，你原本想保住什么？现在的结果有让你意外的地方吗？</p>
      <details class="glance"><summary>看两人各自知道什么</summary>
      <b>林岚</b><p>${rules.linView(state)}</p><b>禾青</b><p>${rules.heView(state)}</p></details>
      <div class="row"><button class="solid" id="finish-compare">对照两路</button>
      <button class="plain" data-choose="${1-current}">去${names[1-current]}</button></div>
      </section>`;
  }
  function playScreen() {
    const {state, events} = rules.replay(routes[current]);
    const last = events.at(-1), n = events.length, other = names[1-current];
    const hasChoice = Object.keys(rules.actions).some(id => id !== 'dusk' && rules.can(state, id));
    const open = !!$('.history[open]');
    const copy = beforeDusk(routes[current]).length ?
      `<button class="outline" id="copy">沿用这几步，另试${other}</button>` : '';
    game.innerHTML = `<div class="topline row"><h2 tabindex="-1">${names[current]}　·　${state.closed ? "暮钟已响" : !hasChoice ? "只等暮钟" : n ? "接下来去哪儿" : "先去哪里"}</h2>
      ${copy}</div><div class="grid">
      <div class="stack">${state.closed ? outcome(state, last, n) : scene(last, n) + places(state)}</div>
      <aside class="side" aria-label="手记">${ledger(state)}${history(events, open)}</aside></div>`;
  }
  function column({events, state}, label) {
    const steps = events.length ? `<ol>${events.map(e => `<li>${e.title}</li>`).join("")}</ol>` : '<p class="fine">尚未动身</p>';
    return `<section class="route"><h3>${label}　<span class="tag">${end(state)}</span></h3>${steps}</section>`;
  }
  function facts(s) {
    return [['进度', end(s)], ...rules.ledger(s),
      ['林岚回应', rules.reply(s)], ['林岚所知', rules.linView(s)], ['禾青所知', rules.heView(s)]];
  }
  function compareScreen() {
    const example = rules.examples[preset], pair = (example ? example.paths : routes).map(rules.replay);
    const [one, two] = pair.map(p => facts(p.state));
    const count = one.filter(([,v], i) => v !== two[i][1]).length;
    const options = rules.examples.map((p, i) =>
      `<option value="${i}"${preset === i ? " selected" : ""}>示例 ${i+1}　${p.title}</option>`).join('');
    const intro = example ? example.notes : '在两路试不同的走法，也可以只退一步比较。任选一组示例预览，不会改动自己的排演。';
    const status = count ? `下表有 ${count} 处记录不同。` : '下表的记录相同，走过的过程仍可能有别。';
    const rows = one.map(([key, a], i) => `<tr${a === two[i][1] ? "" : ' class="diff"'}>
      <th scope="row">${key}</th><td>${a}</td><td>${two[i][1]}</td></tr>`).join('');
    review.innerHTML = `<div class="review-pane"><div class="row review-title">
       <h2 tabindex="-1">${example ? "示例对照" : "我的两条路"}</h2>
       <select id="example" aria-label="选择一组路线"><option value="-1">我的两条路</option>${options}</select></div>
       <p class="review-intro">${intro}</p>
       <div class="pair">${pair.map((p, i) => column(p, names[i])).join("")}</div>
       <p class="info">${status}「林岚回应」按此刻再去问她推演。所知只列与今晚有关的事。</p>
       <table><caption class="screen-reader">两路的安排、回应与各自所知</caption>
       <thead><tr><th scope="col">核对项</th><th scope="col">甲路</th><th scope="col">乙路</th></tr></thead>
       <tbody>${rows}</tbody></table>
       <div class="row"><button class="solid" id="back">回到我的${names[current]}</button>
       ${example ? '<button class="outline" id="own">对照我的两路</button>' : ""}</div></div>`;
    return intro + status;
  }
  function render(focus = true, keepSelect = false) {
    game.hidden = reviewing;
    review.hidden = !reviewing;
    document.querySelectorAll('.switch button').forEach((b,i) => b.setAttribute('aria-pressed', String(!reviewing && current === i)));
    $('#undo').disabled = $('#clear').disabled = reviewing || !routes[current].length;
    $('#compare').innerHTML = reviewing ? '回到排演' : '对照两路 <span aria-hidden="true">↗</span>';
    $('#compare').setAttribute('aria-pressed', String(reviewing));
    let notice;
    if (reviewing) notice = compareScreen();
    else {
      playScreen();
      notice = names[current] + '。' + $('#game .scene p').textContent;
    }
    if (focus) {
      const target = keepSelect ? $('#example') : reviewing ? $('#review h2') : $('#game h2');
      target.focus({preventScroll: true});
      const bounds = target.getBoundingClientRect();
      if (bounds.top < 0 || bounds.bottom > innerHeight)
        $('.nav').scrollIntoView({block: 'start'});
      $('#notice').textContent = notice;
    }
  }
  function switchTo(index) {
    current = index;
    reviewing = false;
    render();
  }
  function compare(index = -1) {
    preset = index;
    reviewing = true;
    render();
  }

  $('main').addEventListener('click', e => {
    const button = e.target.closest('button');
    if (!button || button.disabled) return;
    const {act, choose} = button.dataset;
    if (choose !== undefined) return switchTo(Number(choose));
    if (act) {
      const path = routes[current];
      if (rules.can(rules.replay(path).state, act)) {
        path.push(act);
        render();
      }
      return;
    }
    switch (button.id) {
      case 'undo': routes[current].pop(); render(); break;
      case 'help': $('#guide').showModal(); break;
      case 'clear':
        ask('重走' + names[current], '只会清空' + names[current] + '的记录，保留另一条路。', () => {
          routes[current] = []; render();
        });
        break;
      case 'copy': {
        const next = 1 - current, steps = beforeDusk(routes[current]);
        const copy = () => { routes[next] = steps; switchTo(next); };
        if (!routes[next].length || same(steps, routes[next])) copy();
        else ask('另试' + names[next], '这会替换' + names[next] + '原来的记录。只沿用暮钟响起前的行动。', copy);
        break;
      }
      case 'finish-compare': case 'own': compare(); break;
      case 'compare': reviewing ? switchTo(current) : compare(); break;
      case 'back': switchTo(current); break;
    }
  });
  review.addEventListener('change', e => {
    if (e.target.id === 'example') {
      preset = Number(e.target.value);
      render(true, true);
    }
  });
  render(false);
})(window.CampStudy);
