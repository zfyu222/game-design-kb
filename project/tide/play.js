/* 帮阿棠拓字 · 无联网、无自动存档。只把已经核过的动作和预写文案排到纸面上。 */
(function (T,L) {
  'use strict';
  const $=id=>document.getElementById(id);
  const sample='34110';
  const num=['零','一','两','三'];
  const percent=v=>{
    const raw=100*v, rounded=Number(raw.toFixed(4));
    return (Math.abs(raw-rounded)>1e-8?'约 ':'')+rounded+'%';
  };
  // 窄屏的五个目标并排时只保留一位小数。下方逐项的走法仍给出较精确的数。
  const cell=v=>{
    const full=percent(v);
    const compact=Number((100*v).toFixed(1))+'%';
    return full===compact?full:'<span class="exact">'+full+'</span><span class="compact" title="'+full+'">'+compact+'</span>';
  };
  let cfg, path, lab=null, resumeAt='', oldSteps=[];
  const roleName=r=>r==='none'?'外行':T.roles[r][0];
  const isSample=()=>cfg.seed===sample;
  function adopt(code,seed=sample,mode='fresh') {
    const old=T.previous(code);
    resumeAt=code;
    oldSteps=[];
    cfg={code,role:null,mode,limit:L.phase(old)==='end'?T.facts(old).limit:2,seed};
    path=[];
    lab=null;
  }
  function begin(code) {
    if (code.startsWith('CGT1/')) {
      const restored=T.restore(code);
      adopt(restored.cfg.code,restored.cfg.seed);
      cfg=restored.cfg;
      path=restored.path;
    } else adopt(code,cfg.seed,lab?.mode??cfg.mode);
  }
  function seed() {
    const b=crypto.getRandomValues(new Uint8Array(5));
    return Array.from(b,(n,i)=>i<3?(n%4)+1:n%2).join('');
  }
  function refreshFocus() {
    const header=$(lab?'studyTitle':'headline');
    header.focus({preventScroll:true});
    const top=$('main').getBoundingClientRect().top;
    if (top<0 || top>window.innerHeight*.52) $('main').scrollIntoView({block:'start'});
  }
  const card=(attr,title,note,lead='',trail='')=>
    '<button class="card" '+attr+'>'+lead+'<span class="cardcopy"><span class="topline"><strong>'+title+
    '</strong>'+(trail?'':'<span class="go" aria-hidden="true">→</span>')+'</span><small>'+note+'</small></span>'+trail+'</button>';
  function menu(id,s) {
    const chance=T.odds(s,id);
    const sure=s.mode==='known' && chance!==null;
    const badge=sure?'整张':id==='split'?'分揭':chance!==null?percent(chance):
      id==='draw'||id==='delegate'?'勾本':id==='patch'?'接缝':id==='ask'?'问名':'';
    const below=sure?'必成':id==='split'?'待接':chance!==null?'整张原拓':id==='ask'?'用一回合':'必成';
    const tail=badge?'<span class="odds">'+badge+'<small>'+below+'</small></span>':'';
    const str=card('data-act="'+id+'"',T.caption(s,id),T.cost(s,id),'',tail);
    return id==='stop'?str.replace('class="card"','class="card quiet"'):str;
  }
  function title(step,name) {
    return '<div class="eyebrow">'+step+'</div><h2 id="headline" tabindex="-1">'+name+'</h2>';
  }
  const para=s=>'<p class="bodyText">'+s+'</p>';
  const hint=s=>'<p class="hint">'+s+'</p>';
  const quote=s=>'<blockquote>'+s+'</blockquote>';
  const question=s=>'<div class="question">'+s+'</div>';
  // 自绘「渡」。先只见水下石纹。揭纸后才区分原拓、接缝和仅有轮廓的摹本。
  function impression(s) {
    const early=!s || s.phase==='water' || s.item==='empty';
    const item=s?s.item:'empty';
    const outline=item==='outline', seam=item==='seam';
    const partial=early && (cfg.mode==='known' || (s && s.attempt));
    const pathD='M12 18 Q23 20 28 27 Q29 35 24 34 L11 22 Z M6 48 Q16 48 23 53 Q24 61 18 60 L5 51 Z M7 92 L13 89 31 56 Q31 64 22 90 L22 102 Q18 108 13 101 Z '+
      'M57 8 Q72 9 72 18 L68 22 56 11 Z M35 26 L89 23 L100 20 108 26 102 29 44 32 Q44 76 26 96 L24 94 Q37 65 35 26 Z '+
      'M44 44 L87 40 97 38 105 43 102 45 46 49 Z M53 32 L61 35 64 55 79 54 80 29 89 33 84 60 58 62 Z '+
      'M45 68 L81 64 88 62 94 68 78 86 Q63 99 35 104 L33 102 Q66 91 81 70 L51 74 Z M51 75 Q74 90 112 96 L101 104 Q75 99 50 78 Z';
    const medium=early?'#1c4548':outline?'#f3dfa2':'#f6e9c7';
    const color=early?'#afd3c2':outline?'#91402b':'#203e38';
    return '<div class="picture"><svg viewBox="0 0 300 146" aria-hidden="true" focusable="false">'+
      '<defs><pattern id="freckle" width="24" height="31" patternUnits="userSpaceOnUse"><path stroke="#927547" opacity=".34" stroke-width=".72" d="M7 2l2 1M0 6h.8m3 10h2m3 8h1m5-11h1m6 9h.7m-5-4h2"/></pattern>'+
      '<pattern id="curl" width="64" height="25" patternUnits="userSpaceOnUse"><path d="M0 22q32-32 64 0M0 28q32-32 64 0M0 34q32-32 64 0" stroke="#a7c6b7" stroke-width=".75" fill="none"/></pattern></defs>'+
      '<rect width="300" height="146" fill="'+medium+'"/>'+
      (early?'<path fill="#315c5c" d="M0 29L97 7 228 1 300 20V119L258 140 52 146 0 123z"/><path fill="#396662" d="M0 48L79 35 129 18 218 16 190 26 298 28 300 120 24 136 0 105z"/><path d="M0 29L96 7 228 1M4 126l198-18 37 3 61-12" fill="none" stroke="#8bb6a5" opacity=".54"/>':
        '<rect x="9" y="9" width="282" height="128" fill="none" stroke="#be9568"/><path d="M0 15h300M16 0v146M284 0v146M0 131h300" fill="none" stroke="#d6ba89" stroke-width=".7"/>')+
      '<g transform="translate(84 9) rotate(-4 58 60) scale(1.1)">'+
      '<path d="'+pathD+'" fill="'+(outline?'none':color)+'" stroke="'+color+'" stroke-width="'+(outline?1.25:.25)+'" stroke-linejoin="round"/></g>'+
      (early?'<g fill="none" stroke="#d7d9b3" stroke-opacity=".67"><path d="M8 82l50-4 30 1 47-5m6 22 82-6 75 1M62 124l46-4 22 2 140-7M222 54l39-2 39 2M14 54l20-4 55 2"/></g><path fill="#123942" opacity=".55" d="M0 87Q53 69 138 87T300 80V146H0Z"/><rect x="0" y="89" width="300" height="57" fill="url(#curl)" opacity=".46"/>':'')+
      '<rect width="300" height="146" fill="url(#freckle)" opacity=".77"/>'+
      (seam||partial?'<path d="M0 63L69 52 81 58 115 55 127 60 170 52 189 55 236 44 252 51 300 42" fill="none" stroke="'+(early?'#163535':'#c59f68')+'" stroke-width="'+(partial?5:2)+'" stroke-linejoin="round"/>':'')+
      (!early?'<g transform="translate(243 89) rotate(-5)"><rect x="1" y="1" width="27" height="29" fill="none" stroke="#9f3d22" stroke-width="1.7"/><text x="14" y="23" font-family="KaiTi,serif" font-size="22" font-weight="bold" fill="#992e1b" text-anchor="middle">'+(seam?'接':outline?'摹':'拓')+'</text></g>':'')+
      '</svg></div>';
  }
  function folio(f,s) {
    const left=s?s.left:cfg.limit;
    const status=!s?'水下石阶':s.phase==='water'?s.divided?'揭下的两片':s.attempt?'破开的纸':'水下石阶':T.items[s.item];
    let html='<div class="bookhead"><h3>渡口手记</h3><span>'+status+'</span></div>'+impression(s);
    const row=(label,value)=>'<div><dt>'+label+'</dt><dd>'+value+'</dd></div>';
    const live=!s || s.phase==='water';
    const dots='<span class="dots" aria-hidden="true">'+Array.from({length:cfg.limit},(_,n)=>'<i class="'+(n<left?'':'blank')+'"></i>').join('')+'</span>';
    html+='<dl class="facts">'+
      (live?row('潮水',dots+'还剩'+num[left]+'回合'):'')+
      row(live?'石阶边':'清早在石阶',f.here?'你和阿棠':'阿棠独去')+
      row(live?'柜前':'早班守柜',f.desk+'当班')+
      (f.here && s? row('你的手艺',roleName(s.role)):'')+
      (live?row('拓字',T.modes[cfg.mode][0]):row('这份字',s.sent==='north'?'已托北车捎去':s.sent==='shelf'?'留在柜前':T.items[s.item]))+
      row('那个人',s && s.named?'陶九':live && left===cfg.limit?'还没问':'没问到')+'</dl>';
    html+='<details id="facts"><summary>前一夜留下的事</summary>'+T.situation(f).map(x=>'<p>'+x+'</p>').join('')+'</details>';
    if (live && cfg.mode==='known') html+='<p class="sample">这局不抽签。纸会不会破，动手前就看得出来。</p>';
    else if (live) html+='<p class="sample">'+(isSample()?'第一次试玩的结果已固定，方便对比。':'重新走一遍会用相同的随机结果。')+
      '想换一组随机结果，点「重新随机」。</p>';
    return html;
  }
  function oldScene(old) {
    const phase=L.phase(old);
    const desk=phase==='tomorrow';
    const body=L.handoff(old).slice(0,-1);
    let html=title('上一段 · 再留一盏灯',desk?'第二天，谁来值班？':phase==='visit'?'现在赶回去吗':'谁肯代守到点灯');
    html+='<div class="prequel">'+body.slice(-3).map(para).join('')+'</div>';
    if (phase==='today') html+=para(L.view(old,'lin').line)+para(L.view(old,'he').line);
    if (desk) html+=para('林岚　'+L.tomorrow(old,'lin').line)+para('禾青　'+L.tomorrow(old,'he').line);
    $('scene').innerHTML=html+question('接着这条行程走')+'<div class="list">'+L.choices(old).map(id=>
      card('data-old="'+id+'"',...L.options[id])).join('')+'</div>';
    $('folio').innerHTML='<div class="bookhead"><h3>上回的行程</h3></div>'+body.map(x=>'<p class="hint">'+x+'</p>').join('');
  }
  function jobText(id,note,f) {
    if (cfg.mode==='known') {
      if (id==='none') return f.plaque?'独自揭纸会裂，请阿棠按纸就能留下整张。':'你和阿棠都没练过按纸，留不下这个字。可以让他去问名。';
      if (id==='steady') return '独自按住裂口，就能揭下一张完整的原拓。';
      if (id==='mend') return cfg.limit===1?'先揭再接要两回合，今天来不及了。':'用两回合，先分两片揭纸，再接成一张有缝的原拓。';
    }
    if (id==='none' && !f.plaque) return '头一次独自拓字有一半把握。阿棠也没练过按纸。';
    if (id==='mend' && cfg.limit===1) return '失手后能接起残纸，另用一回合。这回来不及了。';
    return note;
  }
  function opening(f) {
    const lead=f.here?f.desk+'在柜台值班，你和阿棠一起去渡口。':'今天你值班，阿棠一个人来见老渡工。';
    const prior='老渡工说，石阶上的「渡」字是他妈妈当年刻的。';
    const time='涨潮前有'+num[cfg.limit]+'回合。每人每回合做一件事，拿到一份字样就结束。';
    let html=title('清早　·　老渡口','拓字和问人，能一起办吗？')+
      para(lead+prior)+
      quote('阿棠说「我想把这个字印在纸上，送给他妈妈。还想问问，跟她一起干活的那个人叫什么？」')+
      para(time+'船在第一回合结束时开走。只有阿棠能喊到船上。');
    if (cfg.mode==='known') html+=hint('这局不用抽签。'+T.modes.known[1]);
    if (cfg.limit!==f.limit) html+=hint('本次改为'+num[cfg.limit]+'回合，原来有'+num[f.limit]+'回合。');
    else if (f.queued) html+=hint('昨晚脚夫没能领到铺盖，今早回来堵住石阶。绕这一段，少了一回合。');
    if (f.here) {
      html+=question('你擅长什么？')+'<div class="cards">'+
        Object.entries(T.roles).map(([id,[label,note,icon]])=>card('data-role="'+id+'"',label,
          jobText(id,note,f),
          '<span class="stamp" aria-hidden="true">'+icon+'</span>')).join('')+'</div>';
      html+=hint(f.plaque?'阿棠在旧匾上练过，能帮忙按纸。'+(f.short?'你知道怎么帮他把问话缩成一句。':'他一搭手，就顾不上问名字了。'):
        '旧匾拆了，阿棠没练过按纸。你得靠自己。');
    } else {
      html+=para('今天跟着阿棠走。你留在渡口的手艺，不能替他办事。')+
        '<button class="primary" data-role="none">替阿棠作决定</button>';
    }
    return html;
  }
  function riverside(s,log) {
    const first=log.length===0;
    let html=title('石阶　·　还剩'+num[s.left]+'回合',first?(s.f.here?'渡工马上就走，怎么分工？':'阿棠先问人还是先拓字？') :
      s.divided?'要把两张纸接起来吗？':s.attempt?'纸破了，接起来还是重试？':'话听到了，还来得及拓吗');
    if (first) {
      const lines=T.situation(s.f);
      if (s.f.here) html+=para((s.f.plaque?lines[2]:'旧匾拆了，阿棠没机会练习拓字。')+' '+lines[4]);
      else html+=para('你在柜台值班，只能靠阿棠自己去问。'+lines[2]);
      if (s.f.keepsake==='copy') html+=para(lines[3]);
      html+=quote('「我马上就开船了。你想问什么？」');
    } else {
      html+='<div class="current">'+log.at(-1).text+'</div>';
      html+=para((s.named?'阿棠记住了陶九的名字。':'老渡工走了，今天问不到名字了。')+
        (s.role==='mend' && s.attempt?'你把裂开的纸对了对，三点水还在。':'潮水已经漫过下面一级。'));
      const blocked=s.attempt && T.odds(s,'press')===0;
      if (blocked) html+='<p class="message">石面和刚才一样湿。照旧独自拓，仍会失败。'+
        (T.options(s).includes('pair')?'换阿棠来按住纸边，还有机会。':'')+'</p>';
    }
    if (s.mode==='known' && T.options(s).every(id=>id==='ask'||id==='stop')) {
      html+=hint('凭在场的人手和余下的时间，留不下字样。'+(first?'还赶得上问名字。':''));
    }
    if (first && s.mode!=='known') html+='<p class="mobile-note">重玩时随机结果不变。百分比是事先的成功率。</p>';
    html+=hint(T.modes[s.mode][1]+(s.f.here?' 你的职业是'+roleName(s.role)+'。':'')+
      (cfg.limit!==s.f.limit?' 已把原来的'+num[s.f.limit]+'回合改成'+num[cfg.limit]+'回合。':''));
    html+=question(first?'第一回合做什么？':'还有'+num[s.left]+'回合，做什么？');
    return html;
  }
  function after(s,log) {
    if (s.phase==='paper') {
      let html=title('离岸　·　'+(s.left?(s.item==='empty'?'收了手':'收了纸'):'潮水涨了'),{
        empty:'这一次，没留下字',whole:'拓成了，纸是完整的',outline:'字描好了，纸上没有石纹',seam:'纸接好了，能看见接缝'
      }[s.item])+'<div class="current">'+log.at(-1).text+'</div>';
      if (s.named && !log.at(-1).text.includes('陶九')) html+=para('字以外，阿棠还带回了一个名字，陶九。');
      if (!s.named) html+=para('渡船已经走远。那个人的名字，今天没问到。');
      if (s.item!=='empty') {
        html+=quote('阿棠问「要不要把这张纸寄给老人？寄走了，店里就没得看了。」');
        html+=question('这一份'+T.items[s.item]+'，只留一处');
      } else html+=question('回去吧');
      return html;
    }
    if (s.phase==='evening') {
      return title('傍晚　·　渡口柜前','女孩的本子只剩一行')+
        para(log.at(-1).text+(s.f.here?'你和阿棠回到柜台前。':'你守了一天柜。阿棠回来，把经过讲给你听。'))+
        quote('「我要给班里讲渡口的故事。本子只剩一行了，你们觉得我该记哪件事？」')+
        para('一个小姑娘踮起脚，把册子和笔一起放在柜台上。'+
          (s.sent==='north'?'那张纸已经捎走，柜上没留底。':'')+(s.named?'阿棠还记得，渡工说那人叫陶九。':''))+
        question('让她记什么？');
    }
    const ending=T.ending(s);
    return title('尾声　·　末班船',ending.title)+quote(ending.line)+
      para((s.sent==='north'?'北驿的信袋已经系好。老人会不会认出自己的字，还没有人知道。':
        s.sent==='shelf'?'人走了，玻璃底下的「渡」还在。':'石头又回到水底。')+
        (s.named && s.final!=='name'?'阿棠在心里又念了一遍陶九的名字。':''))+
      question('这一局走过的事')+'<ol class="history">'+log.map(r=>'<li>'+r.label+
        (r.chance!==null?'　'+percent(r.chance):'')+'</li>').join('')+'</ol>'+
      '<button class="primary" data-link="study">'+(s.f.here?'保留开局，换个技能':'再多一回合会怎样')+'</button> '+
      '<button class="second" data-link="repeat">'+(s.mode==='known'?'照原条件重演':'用相同条件重玩')+'</button>';
  }
  function render(change=true) {
    $('stage').hidden=false;
    $('compare').hidden=true;
    $('walk').setAttribute('aria-pressed','true');
    $('study').setAttribute('aria-pressed','false');
    const old=T.previous(cfg.code);
    const ready=L.phase(old)==='end';
    $('study').disabled=!ready;
    $('undo').disabled=cfg.role===null && !oldSteps.length;
    $('repeat').disabled=cfg.role===null && !oldSteps.length;
    $('shuffle').disabled=!ready || cfg.mode==='known';
    $('handoff').hidden=cfg.role===null;
    $('handoff').open=false;
    if (!ready) oldScene(old);
    else {
      const f=T.facts(old);
      const r=cfg.role===null?null:T.run(cfg,path);
      if (!r) $('scene').innerHTML=opening(f);
      else {
        const {s,log}=r;
        const content=s.phase==='water'?riverside(s,log):after(s,log);
        const choices=s.phase==='end'?'':'<div class="list">'+T.options(s).map(id=>menu(id,s)).join('')+'</div>';
        $('scene').innerHTML=content+choices;
        $('notes').textContent=T.manuscript(cfg,path);
      }
      const wasOpen=$('facts')?.open;
      $('folio').innerHTML=folio(f,r?.s);
      $('facts').open=Boolean(wasOpen);
    }
    if (change) refreshFocus();
  }
  function undo() {
    if (path.length) path.pop();
    else if (cfg.role!==null) cfg.role=null;
    else if (oldSteps.length) cfg.code=oldSteps.pop();
    render();
  }
  function restart(fresh) {
    const n=fresh?seed():cfg.seed;
    if (oldSteps.length && !fresh) adopt(resumeAt,n,cfg.mode);
    else {cfg={...cfg,role:null,seed:n};path=[];}
    $('notice').textContent=fresh?'已重新随机，回到石阶。':cfg.mode==='known'?'仍按原条件，不抽签。':'沿用原来的随机结果。';
    render();
  }
  function select(id,title,choices,value) {
    return '<label>'+title+'<select id="'+id+'">'+Object.entries(choices).map(([key,option])=>
      '<option value="'+key+'"'+(String(value)===key?' selected':'')+'>'+option[0]+'</option>').join('')+'</select></label>';
  }
  function route(start,goal) {
    const result=T.plan(start,goal);
    if (!result.best) return '此时没有可行办法。';
    const branch=[];
    const minimum=T.earliest(start,goal);
    let s=minimum?T.initial(start.f,start.role,start.mode,minimum):start;
    const chosen=minimum?T.plan(s,goal).ways[0]:result.ways[0];
    while (s.phase==='water') {
      const best=T.plan(s,goal);
      if (!best.best) {
        branch.push('已错过这个目标');
        break;
      }
      const id=best.ways[0];
      const p=T.odds(s,id);
      const label=id==='split'?T.caption(s,id):id==='press' && s.f.here && s.left===s.limit?'独自拓，让阿棠问名':
        id==='delegate' && !s.f.here?'独自勾字':T.actions[id];
      branch.push(label+(p!==null && s.mode!=='known'?'（'+percent(p)+'）':''));
      if (p===null) {
        s=T.transition(s,id);
        if (s.phase==='water') branch.push('接着');
      } else {
        if (p===1) break;
        s=T.transition(s,id,false);
        if (s.phase==='water') branch.push('失手再看');
      }
    }
    const sentence=branch.join(' → ').replaceAll(' → 失手再看 → ','，失手后').replaceAll(' → 接着 → ','，再');
    const others=result.ways.filter(id=>id!==chosen).map(id=>T.caption(start,id));
    return (minimum?'最快'+num[minimum]+'回合。':'')+sentence+'。'+
      (others.length?'<br><span class="muted">'+(minimum?'也能办到的起手有':'同样好的起手还有')+others.join('、')+'。</span>':'');
  }
  function comparison() {
    lab={limit:cfg.limit,mode:cfg.mode,goal:'evidence'};
    const f=T.facts(T.previous(cfg.code));
    $('stage').hidden=true; $('compare').hidden=false; $('handoff').hidden=true;
    $('walk').setAttribute('aria-pressed','false'); $('study').setAttribute('aria-pressed','true');
    ['undo','shuffle','repeat'].forEach(id=>$(id).disabled=true);
    const times=Object.fromEntries([1,2,3].map(n=>[n,[num[n]+'回合'+(n===f.limit?'（开局）':'')]]));
    $('compare').innerHTML='<div class="eyebrow">策划对照　·　沿用这一局的开局</div>'+
      '<h2 id="studyTitle" tabindex="-1">'+(f.here?'换个技能，哪个任务还能完成？':'你留在柜台，阿棠能带回什么？')+'</h2>'+
      para(T.situation(f).slice(0,3).join('')+(f.short?'你能提醒他只问一句。':'')+
        (f.keepsake==='copy'?'阿棠也学会了勾字。':''))+
      '<div class="set">'+select('beats','涨潮前有几回合',times,lab.limit)+select('regime','怎样判定拓印',T.modes,lab.mode)+
      select('goal','最想完成哪个目标',T.goals,lab.goal)+'</div>'+
      '<p id="studyInfo"></p><div id="results" class="results"></div>'+
      '<details id="mixPanel"><summary>如果提前只能你擅长什么？，什么时候值得改选？</summary>'+mixPanel(f)+'</details>'+
      '<details><summary>成功率是怎么算的？</summary>'+
      '<p>抽签时有四档可能的纸况。外行只在前两档拓成，拓工、练过的阿棠或两人合按能过前三档。第一次四档等可能。两位熟手不叠加。问话、勾字、接纸都不抽签。</p><p>选「不抽签」时直接看见第三档。生手单独揭不出整张，接纸匠可以有意分开揭，再花一回合接好。表中 100% 表示能确保办成，0% 表示办不到。混合场次仍按假设的场次比例计算。</p>'+
      '<p>石面固定时，失败排除了本会拓成的那些档。比如外行失手，只剩第三、四档。请阿棠接手能应付其中一档，只有一半把握。换纸则重回四档等可能。浪有时会变时，各有一半机会沿用旧况或重新抽取，再以刚才是否失手更新估计。</p>'+
      '<p>每一列分别取达到该目标的最高机会。先选行动，再按成败走各自最好的后续。表中不同列可以出自不同的办法，不能把几列最好结果拼到同一次。终点在离岸收纸时，没承诺纸会寄到或女孩一定选它。需要抽签时按全部随机结果算，不用这一局未来的结果。</p>'+
      '</details><details><summary>查看本局随机序列，可能提前知道结果</summary><p id="sampleCode"></p></details>'+
      '<div class="bar"><button class="primary" id="adopt">按这套条件从石阶重演</button><button class="second" data-link="walk">回到原来那一步</button></div>'+
      hint('点「试玩」回到原来的进度。点「试走」会换开局。点「试这条路」或「按这套条件从石阶重演」保留开局，从石阶重新开始。都沿用本局随机序列。');
    update();
    refreshFocus();
  }
  function mixPanel(f) {
    if (!f.here) return '<p>你没有到场。要比较拓工和接纸匠，先换到一段由同伴接簿的开局。</p>';
    return '<p>假设制作组只做拓工或接纸匠。手艺提前定好，进场后才知道有一回合还是两回合。固定这里的人物和纸况规则，看选中的目标。这个问题单独比较一回合与两回合，不用上方的时长。</p>'+
      '<label class="ratio" for="ratio">假设每 100 场里，只有一回合的有 <output id="ratioLabel" for="ratio"></output> 场</label>'+
      '<input type="range" id="ratio" min="0" max="100" value="25" step="1">'+
      '<div id="mixTable"></div><p class="current" id="mixed" aria-live="polite"></p>'+
      '<p>场次比例是试算，没统计过玩家。真实开局里，绕路、听过往事、是否学过按纸可能一起变化。</p>'+
      '<section class="linked"><h3>只改昨晚做的事，今天该换技能吗？</h3>'+
      '<p>再看四种开局。昨晚你没赶回来换班，今早禾青值班。昨晚林岚如果锁了柜子，今天就有人回来排队领东西，挡住了路。绕路后只剩一个回合。没锁柜子就有两个回合。沿用上面的比例、目标和重试规则。</p>'+
      '<div id="linked"></div>'+
      '<p>临过字，阿棠能勾出字形。听完故事，你能教他边按纸边问名字。想看区别，选「原拓和姓名」「换一张纸」，把一回合调到 25 场。</p>'+
      '<div class="linkedStarts">'+T.pairs.map(pair=>'<div>'+['one','two'].map(k=>
        '<button class="second" data-scene="'+pair[k]+'">试走'+pair.name+' · '+(k==='one'?'一回合':'两回合')+'</button>').join('')+'</div>').join('')+'</div></section>';
  }
  function showMix(f) {
    if (!f.here) return;
    const q=Number($('ratio').value);
    const answer=T.mix(f,lab.mode,lab.goal,q/100);
    const title=T.goals[lab.goal][0];
    $('ratioLabel').textContent=String(q);
    $('mixTable').innerHTML='<table><caption>'+title+' · '+T.modes[lab.mode][0]+'</caption>'+
      '<thead><tr><th scope="col">手艺</th><th scope="col">一回合</th><th scope="col">两回合</th><th scope="col">混合后</th></tr></thead><tbody>'+
      ['steady','mend'].map(r=>'<tr><th scope="row">'+roleName(r)+'</th><td>'+percent(answer[r].one)+'</td><td>'+
        percent(answer[r].two)+'</td><td class="picked">'+percent(answer[r].average)+'</td></tr>').join('')+'</tbody></table>';
    let result=answer.winner==='tie'?'这时两门手艺保住「'+title+'」的机会一样。':'这时选'+roleName(answer.winner)+'，更容易保住「'+title+'」。';
    if (answer.point!==null && answer.point>=0 && answer.point<=1) {
      const point=answer.point;
      result+='只有一回合的场次占 '+percent(point)+' 时，两者打平。';
      if (point>0 && point<1) result+=answer.steady.one>answer.mend.one?'再多就选拓工，再少选接纸匠。':'再多就选接纸匠，再少选拓工。';
    } else if (answer.winner==='tie') result+='在这两类场次里都一样，换个目标再看。';
    else result+='不管两种情况各占多少，结果都一样。';
    $('mixed').textContent=result;
    $('linked').innerHTML='<table><caption>'+title+' · 每百场只有一回合的占 '+q+' 场</caption>'+
      '<thead><tr><th scope="col">北驿</th><th scope="col">拓工</th><th scope="col">接纸匠</th><th scope="col">选谁</th></tr></thead><tbody>'+
      T.pairs.map(pair=>{
        const r=T.linked(pair,lab.mode,lab.goal,q/100);
        return '<tr><th scope="row">'+pair.name+'</th><td>'+percent(r.steady.average)+'</td><td>'+percent(r.mend.average)+
          '</td><td class="picked">'+(r.winner==='tie'?'都行':roleName(r.winner))+'</td></tr>';
      }).join('')+'</tbody></table>';
  }
  function update() {
    lab={limit:Number($('beats').value),mode:$('regime').value,goal:$('goal').value};
    const f=T.facts(T.previous(cfg.code));
    const roles=f.here?Object.keys(T.roles):['none'];
    const cols=Object.keys(T.goals);
    const rows=roles.map(id=>{
      const start=T.initial(f,id,lab.mode,lab.limit);
      const data=Object.fromEntries(cols.map(name=>[name,T.plan(start,name)]));
      return {id,start,label:f.here?roleName(id):'阿棠',data};
    });
    const goal=lab.goal;
    const best=Math.max(...rows.map(r=>r.data[goal].best));
    const headers={paper:'带走<br class="tight">字样',whole:'整张<br class="tight">原拓',named:'字样<br class="tight">和姓名',evidence:'原拓<br class="tight">和姓名',both:'整张<br class="tight">和姓名'};
    const table='<table><caption>最高成功率 · 每列单独选最好的做法</caption><thead><tr><th scope="col">'+
      (f.here?'手艺':'在场')+'</th>'+cols.map(c=>'<th scope="col"'+(c===goal?' class="picked"':'')+'>'+headers[c]+'</th>').join('')+
      '</tr></thead><tbody>'+rows.map(r=>'<tr'+(r.data[goal].best===best && best>0?' class="best"':'')+'><th scope="row">'+
        r.label+'</th>'+cols.map(c=>'<td'+(c===goal?' class="picked"':'')+'>'+cell(r.data[c].best)+'</td>').join('')+'</tr>').join('')+
      '</tbody></table>'+hint('字样包括勾本。原拓包括接过的纸。整张专指没有接缝的原拓。姓名指亲口问到陶九。<span class="compact">表内最多保留一位小数，选中目标可看详细数值。</span>');
    const rank='<section id="ranking"><h3>'+T.goals[goal][0]+' · 怎么走</h3>'+
      '<p class="muted">'+(best===0?'这一局无论怎样安排都来不及。':'每人列一种走法，另列同样好的第一步。点「试这条路」选好手艺，再由你动手。')+'</p><ul>'+
      rows.map(r=>'<li><div class="rankline"><strong>'+r.label+'　'+percent(r.data[goal].best)+'</strong><button data-try="'+r.id+'" aria-label="试这条路，用'+r.label+'从石阶重演">试这条路</button></div>'+
        route(r.start,goal)+'</li>').join('')+'</ul></section>';
    $('studyInfo').textContent=T.modes[lab.mode][1]+(lab.mode==='known'?' 下方还列出最快要几回合。提早收手不能多拿一张纸。':'')+(f.here?'':' 你的手艺不能用在阿棠身上。')+
      (lab.limit!==f.limit?' 这里临时把'+num[f.limit]+'回合改成了'+num[lab.limit]+'回合。':'');
    $('results').innerHTML='<div>'+table+'</div>'+rank;
    showMix(f);
    $('sampleCode').textContent=lab.mode==='known'?'这一版不用随机序列。换回抽签的版本，沿用原来的随机结果。':'本局随机序列 '+cfg.seed+'。前三位是三次候选，后两位的 1 表示重新随机，0 表示沿用。按所选条件，若连拓下去，依次遇到第 '+T.marks(cfg.seed,lab.mode).slice(0,lab.limit).join('、')+' 档。只在实际拓印时取用。';
    $('notice').textContent='已比较'+T.goals[goal][0]+'，最高机会'+percent(best)+'。';
  }
  $('walk').onclick=()=>{ if (lab) { lab=null;render(); } };
  $('study').onclick=()=>{ if (!lab) comparison(); };
  $('undo').onclick=undo;
  $('repeat').onclick=()=>restart(false);
  $('shuffle').onclick=()=>restart(true);
  $('compare').onchange=e=>{if(e.target.tagName==='SELECT') update();};
  $('compare').oninput=e=>{if(e.target.id==='ratio') showMix(T.facts(T.previous(cfg.code)));};
  $('main').addEventListener('click',e=>{
    const button=e.target.closest('button');
    if (!button) return;
    const {act,role,old,link}=button.dataset;
    if (link) { $(link).click();return; }
    if (button.dataset.scene) {
      adopt(T.examples[Number(button.dataset.scene)].code,cfg.seed,lab.mode);
    } else if (button.id==='adopt'||button.dataset.try) {
      cfg={...cfg,mode:lab.mode,limit:lab.limit,role:button.dataset.try||null};
      lab=null;path=[];
    } else if (act) path.push(act);
    else if (role) cfg.role=role;
    else if (old) {
      oldSteps.push(cfg.code);
      cfg.code=T.priorStep(cfg.code,old);
      const s=T.previous(cfg.code);
      if (L.phase(s)==='end') cfg.limit=T.facts(s).limit;
    } else return;
    render();
  });
  $('pasts').innerHTML=T.examples.map((ex,i)=>card('data-past="'+i+'"',ex.title,ex.note)).join('')+
    card('data-past="before"','回到选谁值班之前','保留之前的选择，换一个人值班。');
  $('history').onclick=()=>{
    $('problem').textContent='';
    $('line').value='';
    $('carry').textContent='选开局或接上一段，沿用「'+T.modes[lab?.mode??cfg.mode][0]+'」和本局随机序列，时长随开局。接 CGT1 时恢复交接稿里的条件。';
    const s=T.previous(cfg.code);
    document.querySelector('[data-past="before"]').hidden=L.phase(s)!=='end';
    $('choose').showModal();
    $('choose').scrollTop=0;
  };
  $('cancel').onclick=()=>$('choose').close();
  $('pasts').onclick=e=>{
    const chosen=e.target.closest('[data-past]');
    if (!chosen) return;
    const index=chosen.dataset.past;
    if (index==='before') {
      const {story,ids}=L.restore(cfg.code);
      adopt(L.itinerary(story,ids.slice(0,-1)),cfg.seed,lab?.mode??cfg.mode);
    } else adopt(T.examples[Number(index)].code,cfg.seed,lab?.mode??cfg.mode);
    $('choose').close(); render();
  };
  $('import').onclick=()=>{
    try {
      const input=$('line').value.trim();
      if (!input || /[\r\n]/.test(input)) throw Error();
      begin(input);
    } catch {
      $('problem').textContent='没能复走，原局仍在。请只粘贴一整行，以 CGL1 或 CGT1 开头，动作顺序不能漏。';
      $('line').focus();
      return;
    }
    $('choose').close();
    render();
  };
  $('download').onclick=()=>{
    const blob=new Blob([T.manuscript(cfg,path)],{type:'text/markdown;charset=utf-8'});
    const a=document.createElement('a');
    a.href=URL.createObjectURL(blob);
    a.download='帮阿棠拓字-交接稿.md';
    a.click();
    setTimeout(()=>URL.revokeObjectURL(a.href),2000);
  };
  adopt(T.examples[0].code);
  render(false);
})(globalThis.Tide,globalThis.Lamp);
