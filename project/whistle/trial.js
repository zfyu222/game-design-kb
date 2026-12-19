/* 单次初见。无网络请求、存档或后台采集。 */
(() => {
  'use strict';
  const r = window.CampStudy, m = window.CampFirst;
  const screen = document.getElementById('screen');
  const leave = document.getElementById('leave');
  const ticket = document.createElement('span');
  ticket.className='ticket';
  const el = (tag, cls, ...children) => {
    const item = document.createElement(tag);
    if (cls) item.className = cls;
    item.append(...children);
    return item;
  };
  function button(label, cls, action) {
    const b = el('button', cls, label);
    b.type = 'button';
    b.onclick = action;
    return b;
  }
  const note = line => el('p', 'fine', line);
  const stop = () => button('停在这里', 'plain', () => {
    leave.returnValue = 'no';
    leave.showModal();
  });
  let session;
  function show(content, first=false) {
    screen.replaceChildren(content);
    ticket.remove();
    if (session) {
      ticket.textContent='局号 '+session.run.slice(0,8).toUpperCase();
      const head=content.querySelector('.scene-top') || content.querySelector('.row');
      if (head && !content.classList.contains('ending')) head.insertBefore(ticket,head.lastElementChild);
      else content.querySelector('.caption').append(ticket);
    }
    if (!first) {
      const h = screen.querySelector('h2');
      h.tabIndex = -1;
      h.focus({preventScroll:true});
      const target = screen.getBoundingClientRect().top + scrollY - 14;
      window.scrollTo(0, document.body.scrollWidth<=680 ? target : 0);
    }
  }
  function start() {
    const bytes = crypto.getRandomValues(new Uint8Array(12));
    const run = [...bytes].map(n => n.toString(16).padStart(2,'0')).join('');
    session = {run,group:m.groupFor(run.slice(0,8)),events:[],answers:{}};
    render();
  }
  function advance(id) {
    session.events.push(id);
    render();
  }
  function opening() {
    const help = el('section','sheet start-sheet',
      el('span','caption','入夜前　/　不限时'),
      el('h2',null,'这一个傍晚，由你安排。'),
      el('p',null,'点选一句话或一个行动，事情就会发生，不能撤回。没有倒计时。想收场时，选择「让暮钟响起」。'),
      el('p',null,'途中会停下来问问你当时在想什么。没有标准答案，问题都可以跳过。随时可以停下。'),
      el('div','privacy', el('strong',null,'只在这台设备上'),
        note('开始时随机分组。经你同意，主持人可记下临时局号，核对开始了多少局。步骤和选填回答只在本页，你决定是否另存。请勿填写个人信息。')),
      el('div','row',button('开始这一晚　→','solid',start),note('不想参加可直接关闭本页。')));
    show(help,true);
  }
  function camp(x) {
    const s=x.state;
    const box = el('div','stack');
    const heading = el('h2',null,x.last ? x.last.title : '你想先做什么？');
    const top = el('div','row scene-top',heading,stop());
    box.append(top);
    if(x.last) box.append(el('div','scene',el('p',null,x.last.line)));
    const cards = el('div','sites');
    const ids=Object.keys(r.actions).filter(id=>id!=='dusk' && r.can(s,id));
    for (const [place,person,ask] of [['营火','林岚','askLin'],['驿棚','禾青','askHe'],['林缘','','']]) {
      const here = ids.filter(id=>r.actions[id].at===place);
      const canAsk = person && r.askAgain(s,person);
      if (!here.length && !canAsk) continue;
      const head = el('div','row',el('h3',null,place));
      if(canAsk) {
        const again = button('再问问'+person, 'again-link',()=>advance(ask));
        again.dataset.step=ask;
        head.append(again);
      }
      const placeCard = el('section','sheet place',head);
      if (here.length) {
        const choices=el('div','choices');
        for(const id of here) {
          const a=r.actions[id];
          const b=button(el('strong',null,a.title),'choice',()=>advance(id));
          b.append(el('small',null,a.hint));
          b.dataset.step=id;
          choices.append(b);
        }
        placeCard.append(choices);
      }
      cards.append(placeCard);
    }
    if (cards.childElementCount) box.append(cards);
    const a = r.actions.dusk;
    const finish = button(a.title, 'outline',()=>advance('dusk'));
    finish.dataset.step='dusk';
    box.append(el('div','row bell',finish,note('就此收场。暮钟一响，不能再作安排。')));
    show(box);
  }
  function ask(x) {
    const key=x.phase;
    const late=key==='memory';
    const area=el('textarea');
    area.maxLength=m.maxAnswer;
    area.rows=4;
    area.id='words';
    area.autocomplete='off';
    area.spellcheck=false;
    area.setAttribute('aria-labelledby','question');
    area.setAttribute('aria-describedby','guidance');
    const title=el('h2',null,m.questions[key]);
    title.id='question';
    const help=note('选填，最多 600 字。没想过或记不清也可以。不用写个人信息。');
    help.id='guidance';
    function done(text) {
      session.answers[key]=text;
      advance(key);
    }
    const send=button(key==='intent'?'下一问':late?'完成回顾':'继续这一晚','solid',()=>done(area.value.trim()));
    const skip=button('跳过这问','plain',()=>done(''));
    send.disabled=true;
    area.oninput=()=>{ send.disabled=!area.value.trim(); };
    const controls=el('div','row',skip,send);
    show(el('section','sheet question',
      el('div','row',el('span','caption',late?'钟响以后　/　最后一问':key==='intent'?'停一停　/　第一问':'停一停　/　第二问'),stop()),
      el('p','reference',(late?'那一步　':'刚才　')+r.actions[x.first].title),
      title,area,help,controls));
  }
  function outcome(x) {
    const sheet=el('section','sheet outcome',
      el('div','row',el('h2',null,'暮钟响了'),stop()),
      el('div','scene',el('p',null,x.last.line)));
    const list=el('dl','meter');
    for(const [label,value] of r.ledger(x.state).slice(0,3))
      list.append(el('div',null,el('dt',null,label),el('dd',null,value)));
    sheet.append(list,button('回望这一晚　→','solid',()=>advance('recall')));
    show(sheet);
  }
  function render() {
    const x=m.replay(session.events,session.group);
    if (x.phase==='camp') return camp(x);
    if (x.phase==='result') return outcome(x);
    if (x.phase==='finish') return summary();
    ask(x);
  }
  function summary() {
    const {run,group,events,answers}=session;
    const x=m.replay(events,group);
    const done=x.phase==='finish';
    const page=el('section','sheet ending',
      el('span','caption',done?'这一晚已经结束':'已停止，未完成全部回顾'),
      el('h2',null,done?'谢谢你走过这一晚。':'就停在这里。'),
      el('p',null,done?'这次想了解，你在什么情况下会想到可以请人代为传话。按自己的心意做决定就好。':'你可以不保存，直接清空本次记录。'));
    const preview=el('details','preview',el('summary',null,'核对步骤和已填写的回答'));
    const steps=el('ol');
    for(const id of events) {
      let title;
      if (Object.hasOwn(r.actions,id)) title=r.actions[id].title;
      else if (Object.hasOwn(m.asks,id)) title='再问问'+m.asks[id];
      else if (id==='recall') title='查看结果后回顾';
      else title=m.questions[id]+'　'+(answers[id]||'已跳过');
      steps.append(el('li',null,title));
    }
    preview.append(steps.childElementCount?steps:note('还没有做出行动。'));
    const include=el('input');
    include.type='checkbox';
    const hasWords=Object.values(answers).some(Boolean);
    const choice=el('label','opt',include,'在文件中附上选填回答');
    choice.hidden=!hasWords;
    const status=el('p','fine');
    status.setAttribute('role','status');
    const download=button('另存这次记录','solid',()=>{
      const row=m.record(run,group,events,include.checked?answers:null);
      const blob=new Blob([JSON.stringify(row,null,2)+'\n'],{type:'application/json'});
      const a=el('a');
      a.href=URL.createObjectURL(blob);
      a.download='camp-'+run+'.json';
      document.body.append(a);
      a.click();
      a.remove();
      setTimeout(()=>URL.revokeObjectURL(a.href),10000);
      status.textContent=include.checked?'已请求下载，包含选填回答。':'已请求下载，未附回答。';
    });
    const discard=button('清空本页记录','outline',()=>{
      session=null;
      show(el('section','sheet ending',el('h2',null,'本页记录已清空。'),
        el('p',null,'可以关闭本页了。已另存的文件不受影响。')));
    });
    page.append(preview,
      note('可选下载 JSON 文件。包含临时编号、分组 '+group+'、行动和停止位置，默认不含回答。只把自己愿意分享的内容交给主持人。'),
      choice,el('div','row',download,discard),status);
    show(page);
  }
  leave.addEventListener('close',()=>{if (leave.returnValue==='yes') summary();});
  opening();
})();
