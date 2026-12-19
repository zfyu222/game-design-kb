/* 排演层只接收可走的动作。旧事编辑与当前一局各用一份内存。 */
(function (L, C, F) {
  'use strict';
  const get = id => document.getElementById(id);
  function el(tag, cls, ...children) {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    node.append(...children.filter(x => x != null));
    return node;
  }
  const p = (txt, cls) => el('p',cls,txt);
  function action(label, cb, id, cls='', hint='') {
    const b = el('button',cls,el('span','',label),hint ? el('span','hint',hint) : null);
    b.type = 'button';
    b.dataset.id = id;
    b.addEventListener('click',cb);
    return b;
  }
  function select(label, items, current, cb) {
    const list = el('select');
    items.forEach((text,i) => list.add(new Option(text,i)));
    list.selectedIndex = current;
    list.addEventListener('change',()=>cb(list.selectedIndex));
    return el('label','pick',el('span','',label),list);
  }
  function details(title,...items) {
    return el('details','',el('summary','',title),...items);
  }
  function head(n,title) {
    const h = el('h2','',title);
    h.tabIndex=-1;
    return el('div','title',el('span','sceneNo',n),h);
  }
  function focusTitle(root) {
    const h=root.querySelector('h2');
    if (!h) return;
    h.focus({preventScroll:true});
    if (h.getBoundingClientRect().top < 0) get('act').scrollIntoView({block:'start'});
  }
  function note(name, value) {
    return el('div','pair',el('dt','',name),el('dd','',value));
  }
  const modeTitle = {today:'渡口', visit:'北驿', tomorrow:'次晨', end:'余音'};
  const whoAct = {lin:'林岚',he:'禾青',self:'你',skip:'阿棠'};
  const whoNext = {againLin:'林岚',againHe:'禾青',againSelf:'你'};
  let story = L.stories[0], ids = [], pairIndex = 0, comparing = false;
  let draft = null;
  function cast(s, who, after=false) {
    const v = after ? L.tomorrow(s,who) : L.view(s,who);
    return el('section','voice ' + who,
      el('h3','',el('span','seal',who==='lin'?'岚':'禾'),L.names[who],
        el('span','role',who==='lin'?'斥候':'驿脚')),
      p(v.line),v.fallback?p(v.fallback,'motion'):null);
  }
  function prologue(a,s) {
    const plaque = s.past.dayshift.plaque;
    a.append(head('七日后 · 午后','谁愿意替你等一回'),
      p('七天前，暮松营地等着换岗。今天轮到你守渡口的行李柜。阿棠值白班，点灯时你接手。'),
      p('老渡工的娘今天搭北车路过。开渡那年，她照着船票描了半宿，才把名字刻上旧匾。'
        +(plaque?'阿棠把那行歪字拓在纸上，仔细夹在木牌背面。':'旧匾已经拆作渡板。阿棠手里，只有一块空白的木牌。')),
      p('「我想请她给我的第一块工牌写个‘棠’。你能陪我去一趟北驿吗？」','quote'),
      p('北车只停一会儿。你问身边的两个人，谁能现在替阿棠守柜，等你赶回来接班。','muted'));
    for(const id of ids) {
      if (id==='permit') a.append(p('渡工把封柜牌交给你。「只借今晚。点灯时要是没人接班，拿牌的人就能落锁。晚来的脚夫只好明早再取铺盖。」','event'));
      if (id==='returnWhistle') a.append(p('你取出铜哨。林岚把它系回断绳，拽了两下。「这东西，终于回来了。」','event'));
    }
    a.append(el('div','cast',cast(s,'lin'),cast(s,'he')));
  }
  function visit(a,s) {
    a.append(head('北驿 · 日斜','还差最后一笔'),
      p('你朝'+whoAct[s.helper]+'说了那句「点灯前，我回来换你」。'+
        (s.permit?'封柜牌也留在了柜上。':'柜上没有封柜牌，得有人来换，她才能走。')),
      p('车把式把一只旧茶箱倒扣过来当桌子。老人把木牌往身边拨了拨，写下「棠」字的上半边。'),
      p('「我那年啊，背后也有这么多人等着。」','quote'),
      p(s.past.dayshift.plaque?'阿棠手里那张拓纸叫风掀了起来。上面还留着她当年落笔的轻重。'
        :'阿棠想比比当年的笔迹，摸了摸木牌背面，又把手收了回来。'),
      p('现在动身还来得及。阿棠认得回去的路，你不用等他。若多留一会儿，柜前的灯就该亮了。','muted'));
  }
  function evening(s) {
    const r = L.report(s);
    const a = el('div','evening');
    if (s.response==='skip') a.append(p('阿棠把木牌收进兜里，跟你换了班。北车远远打了一记铃。他朝那边站了好一会儿。'));
    if (s.response==='self') a.append(p('你提早接过簿子，让阿棠一个人去。傍晚他把新牌推到你眼前，手指一遍遍描着那个「棠」。'));
    if (s.response==='back') a.append(p('你在点灯前赶回渡口，'+whoAct[s.helper]+'把领牌簿递给你。阿棠后脚到。工牌上那个「棠」字，墨还没干。'));
    if (s.response==='listen') a.append(p('「后面有个大个子，忽然把手往我前面一撑。我还以为他要抢。结果他替我挡着风，让我慢慢描。」老人写完最后一笔。回去时，灯已经亮了。'));
    if (s.response==='copy') a.append(p('你压住拓纸一角。老人认出了那行字，握着阿棠的手，把当年歪向一边的那一撇临在牌背。正面那个「棠」还泛着墨光。回去时，灯已经亮了。'));
    if (r.locked) a.append(p('林岚按说好的时辰落了锁。脚夫们把空扁担搁在门边，约好天亮再来。','event'));
    if (r.waited) a.append(p((s.helper==='he' && s.permit?'禾青把封柜牌压在簿子底下。她':whoAct[s.helper])+
      '多等了你一阵。最后一副铺盖也领走了。','event'));
    if (r.firstLetter==='now') a.append(p('禾青那封等了七天的家书，今天终于上了北车。','muted'));
    return a;
  }
  function nextMorning(a,s) {
    a.append(head('渡口 · 掌灯','谁多等了一会儿'),evening(s),
      el('hr'),el('h3','sub','次晨，换一班再问'),
      p('阿棠要去渡工家'+(s.response==='skip'?'，想问问下次北车什么时候来。':'，把新牌给他瞧。')+
        '你若同去，还得有人守柜。今天没有封柜牌。你再问两人，能不能替你等到换班。'),
      el('div','cast',cast(s,'lin',true),cast(s,'he',true)));
  }
  function ending(a,s) {
    const r=L.report(s);
    a.append(head('次晨 · 渡口','簿子交到了'+whoNext[s.next]+'手里'),
      p(s.next==='againSelf'?'你在柜前坐定，朝阿棠扬扬手，让他先走。':
        whoNext[s.next]+'翻开簿子，在第一行写下时辰。你和阿棠沿着河堤，往渡工家去。'),
      p(({none:'木牌上还空着。阿棠在空中比了比，说要先学着自己写一遍。',
        written:r.heard?'风一吹，阿棠就伸出一只手替你挡着，像老人故事里那个大个子。':
          '阿棠用拇指蹭了蹭牌上的字，蹭出一个浅浅的墨印。',
        copy:'阿棠把牌翻过来给你看。背面的一撇歪得厉害，他却笑得很高兴。'})[r.keepsake],'quote'),
      p(r.locked?'昨夜没能取铺盖的几个人，赶早来排队了。':'脚夫们带着铺盖，已经下到河滩。','muted'),
      el('h3','sub','今早再问时，她们怎么说'),
      el('div','cast',cast(s,'lin',true),cast(s,'he',true)),
      p('这一页停在接班。往后守没守约，留给下一段故事。','muted'),
      el('div','actions',
        action('重走这一天',()=>setPath(story,[]),'over','choice'),
        action('对照两段往事',()=>toggle(true),'inspect','choice')));
  }
  function daySummary(s) {
    const n=s.past.prior, f=s.past.dayshift;
    const old = n.word==='vow'?'答应按时亲手交哨':n.word==='decline'?'当面回绝了请求':n.lin?'听过请求，没表态':'没和林岚说过话';
    const found = C.sounded(n)?'交还了哨':n.whistle==='held'?'拾到哨，没交还':'没拾到哨';
    const mail = C.sent(n)?'禾青上山传讯，家书迟了七天。':'禾青的信赶上了北车。';
    return [old+'。你'+found+'。'+mail,
      (f.delivery===0?'早班':'晚班')+'收到巡夜人的板。'+(f.result==='close'?'当晚没有开渡。':'当晚开了渡。')+
      (f.plaque?'旧匾还在。':'旧匾拆作渡板。')];
  }
  function download() {
    const link=el('a');
    const url=URL.createObjectURL(new Blob([L.manuscript(story,ids)],{type:'text/markdown;charset=utf-8'}));
    link.download='再留一盏灯-交接稿.md';
    link.href=url;
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(()=>URL.revokeObjectURL(url),30000);
    get('notice').textContent='已向浏览器请求下载这一局的交接稿。';
  }
  function notes(s) {
    const day=daySummary(s);
    const f=s.past.dayshift;
    const previous=details('两人各自经历了什么',
      p('林岚　'+C.linView(s.past.prior)+'。'),p('禾青　'+C.heView(s.past.prior)+'。'),
      p('渡口　'+s.past.dock.map(x=>F.jobs[x]).join(' → ')+'。'));
    previous.open=!!get('notes').querySelector('.paper details[open]');
    const log = el('ol','trail');
    for(const id of ids) log.append(el('li','',L.options[id][0]));
    const summary = el('div','paper',
      el('span','tag','前情笺'),el('h3','',story.title),
      el('dl','',note('七天前 · 换岗',day[0]),note('六天前 · 渡口',day[1])),
      previous);
    const live=el('div','log',el('h3','',ids.length?'这一趟':'柜前的约定'));
    if(ids.length) live.append(log);
    else live.append(p('先问一问，不算许诺。你若请人代守，就要亲口答应点灯前赶回来。','muted'));
    if(f.plaque && L.phase(s)==='visit') live.append(p('拓纸还在阿棠手里。','event'));
    const memory=details('给下一场的交接稿',...L.handoff(s).map(x=>p(x)),
      action('下载交接稿',download,'download','paperButton'),
      p('含文字与本局行程。用「换前情」可从这里接着走。','muted'));
    memory.open=!!get('notes').querySelector('.log details[open]');
    live.append(memory);
    get('notes').replaceChildren(summary,live);
  }
  function render(move=true) {
    const s=L.play(story,ids), a=get('story'), stage=L.phase(s);
    a.replaceChildren();
    const cursor = ['today','visit','tomorrow','end'].indexOf(stage);
    const pace=el('ol','pace');
    Object.entries(modeTitle).forEach(([k,name],i)=>{
      const skipped=k==='visit' && ['skip','self'].includes(s.response);
      const step=el('li',skipped?'skip':cursor===i?'now':i<cursor?'done':'',name);
      if (k===stage) step.setAttribute('aria-current','step');
      if (skipped) step.append(el('span','sr','未同行'));
      pace.append(step);
    });
    a.append(pace);
    ({today:prologue,visit, tomorrow:nextMorning,end:ending})[stage](a,s);
    if(stage!=='end'){
      const buttons=el('div','actions');
      for(const id of L.choices(s)) {
        const [name,hint]=L.options[id];
        buttons.append(action(name,()=>setPath(story,[...ids,id]),id,'choice'+(id==='permit'?' token':''),hint));
      }
      a.append(el('h3','choose','你怎么做'),buttons);
    }
    notes(s);
    get('undo').disabled=get('reset').disabled=ids.length===0;
    if(move) focusTitle(a);
  }
  function setPath(next,path) {
    story=next;
    pairIndex=0;
    ids=path.slice();
    if(comparing) toggle(false);
    else render();
    get('notice').textContent=ids.length ? '已选'+L.options[ids.at(-1)][0] : '从渡口开始';
  }
  function compare() {
    const page=get('review'), own=L.personal(story,ids);
    const pair=pairIndex===0 ? own : L.examples(pairIndex-1);
    const pick=select('挑一处差别',[own.title,...L.pairs.map(x=>x[0])],pairIndex,i=>{
      pairIndex=i; compare(); get('review').querySelector('select').focus({preventScroll:true});
    });
    const cols=el('div','panes');
    pair.paths.forEach(({story:other,ids:path},i)=>{
      const s=L.play(other,path), tag=i?'乙':'甲', day=daySummary(s);
      const say=who=>L.view(s,who);
      const yn=v=>v.yes?'肯守':'不守';
      const rows=el('dl','',note('换岗之夜',day[0]),note('渡口交料',day[1]),
        note('七日后',path.length?path.map(x=>L.options[x][0]).join(' → '):'只问两人，尚未托付。'),
        note('林岚 · '+yn(say('lin')),say('lin').line),
        note('禾青 · '+yn(say('he')),say('he').line));
      if(L.phase(s)==='visit') rows.append(note('北驿可选',L.choices(s).map(x=>L.options[x][0]).join('、')));
      if(s.response){
        const r=L.report(s);
        rows.append(note('掌灯',r.locked?'柜子落锁，脚夫白跑。':r.waited?'有人多等，脚夫拿到铺盖。':'按时换班。'),
          note('次日再问',['lin','he'].map(who=>L.names[who]+yn(L.tomorrow(s,who))).join('，')+'。'),
          note('林岚怎么说',L.tomorrow(s,'lin').line));
      }
      cols.append(el('section','panel',el('h3','',tag+'路 · '+other.title),rows,
        action('从'+tag+'路接着走',()=>setPath(other,path),'test'+i,'choice','替换本页正在走的那一局。')));
    });
    page.replaceChildren(head('这一局与七组示例','换一段过去，谁会改口'),pick,p(pair.note,'event'),cols,
      p('切换对照不会改动正在走的故事。点「走一遍」可原样回去。只有点「接着走」才会换成示例。','muted'));
  }
  function toggle(on) {
    comparing=on;
    get('act').setAttribute('aria-pressed',String(!on));
    get('compare').setAttribute('aria-pressed',String(on));
    get('run').hidden=on;
    get('review').hidden=!on;
    document.querySelector('.tools').hidden=on;
    if(on){compare();focusTitle(get('review'));}
    else render();
  }
  function drawDraft(focus=false) {
    const wrap=get('draft'), d=draft;
    const {state,events}=C.replay(d.night);
    let f=state.closed ? L.dockStart(state) : null;
    if(f) for(const job of d.dock) f=F.step(f,job);
    const field=select('从一段经历起步',['正在编辑的经历',...L.stories.map(x=>x.title)],d.preset,i=>{
      if(i){
        const sample=L.stories[i-1];
        draft={night:sample.night.slice(),dock:sample.dock.slice(),preset:i};
        drawDraft();
        wrap.querySelector('select').focus();
      }else{
        d.preset=0;drawDraft();wrap.querySelector('select').focus();
      }
    });
    const line=el('div','steps',
      el('h3','','换岗之夜'),
      p(events.map(x=>x.title).join(' → ')||'营火刚燃起。'),
      f?el('h3','','次日渡口 · 交料拆匾'):null,
      f?p(d.dock.map(x=>F.jobs[x]).join(' → ')||'还没开工。'):null);
    const changes=el('div','editorTools');
    const rollback=action('撤回上一步',()=>{
      (d.dock.length?d.dock:d.night).pop();d.preset=0;drawDraft(true);
    },'pop');
    rollback.disabled=!d.night.length;
    const clearDock=action('只重排渡口',()=>{d.dock=[];d.preset=0;drawDraft(true);},'dock');
    clearDock.disabled=!d.dock.length;
    changes.append(rollback,clearDock,
      action('从营火重排',()=>{draft={preset:0,night:[],dock:[]};drawDraft(true);},'blank'));
    const area=el('div','build');
    const h=el('h3','',!f?'下一步去哪里':f.result?'前情已备好':F.shifts[f.turn]+' · 现有 '+f.boards+' 板');
    h.tabIndex=-1;
    const opts=el('div','options');
    if(!f){
      area.append(p('两边都能先去。只有亲手交哨或请禾青传讯，巡夜人才赶得上明早送板。随时可以让暮钟响起。','muted'));
      for(const id of Object.keys(C.actions)){
        if(!C.can(state,id)) continue;
        const a=C.actions[id];
        opts.append(action(a.title,()=>{d.night.push(id);d.preset=0;drawDraft(true);},'night-'+id,'choice',a.hint));
      }
    }else if(!f.result){
      area.append(p('每班做一件或空等。早班教阿棠，两板在晚班回来。工账最迟午班封。交料时少于两板可拆匾补足，也可停渡。','muted'));
      for(const id of F.list(f)){
        opts.append(action(F.jobs[id],()=>{d.dock.push(id);d.preset=0;drawDraft(true);},'dock-'+id,'choice'));
      }
    }else{
      const end=L.play(d);
      area.append(p(daySummary(end).join(' '),'event'));
      opts.append(action('带着这段前情重来',()=>{
        const other=d.preset?L.stories[d.preset-1]:{title:'自己走过的前两天',night:d.night.slice(),dock:d.dock.slice()};
        get('composer').close();
        setPath(other,[]);
      },'use','apply'));
    }
    area.prepend(h);area.append(opts);
    wrap.replaceChildren(field,line,changes,area);
    if(focus) h.focus();
  }
  function openEditor() {
    draft={night:story.night.slice(),dock:story.dock.slice(),preset:L.stories.indexOf(story)+1};
    get('fromNote').open=false;
    get('itinerary').value='';
    get('restoreError').textContent='';
    drawDraft();
    get('composer').showModal();
    get('draft').querySelector('select').focus();
  }
  get('resume').addEventListener('click',()=>{
    const field=get('itinerary');
    let result;
    try { result=L.restore(field.value.trim()); }
    catch(err) {
      get('restoreError').textContent=err.message+' 当前一局和草稿都还在。';
      field.focus();
      return;
    }
    get('composer').close();
    setPath(result.story,result.ids);
  });
  get('itinerary').addEventListener('input',()=>{get('restoreError').textContent='';});
  get('past').addEventListener('click',openEditor);
  get('cancel').addEventListener('click',()=>get('composer').close());
  get('composer').addEventListener('close',()=>{draft=null;});
  get('undo').addEventListener('click',()=>setPath(story,ids.slice(0,-1)));
  get('reset').addEventListener('click',()=>setPath(story,[]));
  get('act').addEventListener('click',()=>toggle(false));
  get('compare').addEventListener('click',()=>toggle(true));
  render(false);
})(globalThis.Lamp,globalThis.CampStudy,globalThis.Ferry);
