// 只读复算。先合并完全相同的旧营地状态，再按这次真正读取的事实分组。
// 对各组枚举等可能潮签。每次决策先选做法，再分能看到的成败，逐组计数。
'use strict';
const assert = require('node:assert/strict');
const T=require('../../project/tide/story.js');
const L=require('../../project/return/story.js');
const camp=require('../../project/whistle/rules.js');
const ferry=require('../../project/ferry/ledger.js');

const profiles=new Map();
const totals={nights:0,pairs:0,morning:0,ends:0,atDesk:0,short:0,queued:0,config:0,known:0,
              decisions:0,actions:0,leaves:0,finals:0,checks:0,live:0};
const same=(x,y)=>assert.deepEqual([...x].sort(),[...y].sort());
const close=(x,y)=>assert(Math.abs(x-y)<1e-11,x+' 与 '+y+' 不同');
function origins() {
  const nights=new Map();
  function night(s,path) {
    if (!s.closed) {
      for (const id of Object.keys(camp.actions)) if (camp.can(s,id)) night(camp.step(s,id),path.concat(id));
      return;
    }
    const key=JSON.stringify(s);
    if (!nights.has(key)) nights.set(key,{n:s,path,count:0});
    nights.get(key).count++;
    totals.nights++;
  }
  night(camp.start(),[]);
  assert.equal(nights.size,75);
  function booth(s,ids,count) {
    if (L.phase(s)==='tomorrow') totals.morning+=count;
    if (L.phase(s)!=='end') {
      for (const id of L.choices(s)) booth(L.step(s,id),ids.concat(id),count);
      return;
    }
    const last=ids.at(-1);
    const here=last!=='againSelf';
    const plaque=!s.past.dock.includes('sacrifice');
    const queued=ids.includes('permit') && ids.includes('lin') && (ids.includes('copy') || ids.includes('listen'));
    const expected={here,plaque,keepsake:ids.includes('skip')?'none':ids.includes('copy')?'copy':'written',
      short:here && ids.includes('listen'),queued,limit:queued?1:2,
      desk:last==='againLin'?'林岚':last==='againHe'?'禾青':'你'};
    assert.deepEqual(T.facts(s),expected);
    totals.ends+=count;
    if (!here) totals.atDesk+=count;
    if (expected.short) totals.short+=count;
    if (queued) totals.queued+=count;
    const key=JSON.stringify(expected);
    if (!profiles.has(key)) {
      const code=L.itinerary(s.past,ids);
      assert.deepEqual(T.facts(T.previous(code)),expected);
      profiles.set(key,{f:expected,code,count:0});
    }
    profiles.get(key).count+=count;
  }
  for (const {n,path:night,count} of nights.values()) {
    function day(s,path) {
      if (s.result) {
        totals.pairs+=count;
        const story={night,dock:path};
        booth(L.start(story),[],count);
      } else for (const id of ferry.list(s)) day(ferry.step(s,id),path.concat(id));
    }
    day(L.dockStart(n),[]);
  }
  assert.deepEqual([totals.nights,totals.pairs,totals.morning,totals.ends],[896,38192,690730,1681494]);
  assert.equal([...profiles.values()].reduce((n,p)=>n+p.count,0),totals.ends);
  console.log('旧营地',nights.size,'种状态，接入',totals.ends,'条交簿行程，合并成',profiles.size,'组。');
}
const trials=[];
for (const a of [1,2,3,4]) for (const b of [1,2,3,4]) for (const c of [1,2,3,4]) {
  for (const x of [0,1]) for (const y of [0,1]) {
    const seed=''+a+b+c+x+y;
    const row={seed,known:[3,3,3],fixed:[a,a,a],fresh:[a,b,c],half:[a,x?b:a,y?c:x?b:a]};
    for (const mode of Object.keys(T.modes)) assert.deepEqual(T.marks(seed,mode),row[mode]);
    trials.push(row);
  }
}
assert.equal(trials.length,256);
const goals=['paper','whole','named','evidence','both'];
same(Object.keys(T.goals),goals);
function finalActions(s,cfg,path) {
  // 晚上女孩能抄什么，直接从支出、问名和交件的操作史倒推。
  const ink=path.includes('draw') || path.includes('delegate');
  const joined=path.includes('patch');
  const made=ink || joined || s.item==='whole';
  const routes=made?['shelf','north']:['home'];
  assert.equal(s.phase,'paper');
  same(T.options(s),routes);
  const sample=cfg.seed;
  for (const destination of routes) {
    const mid=T.step(s,destination,sample);
    assert.equal(mid.phase,'evening');
    assert.equal(mid.sent,destination);
    const choices=['wait'];
    if (s.named) choices.push('name');
    if (destination==='shelf') choices.push('show');
    if (s.f.keepsake!=='none') choices.push('tag');
    same(T.options(mid),choices);
    for (const final of choices) {
      const end=T.step(mid,final,sample);
      assert.equal(end.phase,'end');
      assert.equal(end.final,final);
      const ending=T.ending(end);
      assert.equal(ending.mark,{show:'渡',tag:'棠',name:'陶九',wait:''}[final]);
      assert(!/undefined|null/.test(ending.line));
      assert.deepEqual(T.options(end),[]);
      totals.finals++;
    }
  }
  // 每条不同的临场选择和成败经过选一份潮签复演。没有将 256 份签误算作 256 个分支。
  const full=path.concat(routes[0],'wait');
  const line=T.encode(cfg,full);
  const back=T.restore(line);
  assert.deepEqual(back,{cfg,path:full});
  const replay=T.run(back.cfg,path);
  assert.deepEqual(replay.s,s);
  const note=T.manuscript(cfg,full);
  assert(note.endsWith(line+'\n') && !/undefined|null|\[object Object\]/.test(note));
  const at=note.indexOf('人名　');
  if (!s.named) assert(!note.slice(0,at).includes('陶九'));
  totals.leaves++;
}
function decision(cfg,state,possible,path,named,attempts,item='empty') {
  const f=state.f, limit=cfg.limit;
  assert.equal(state.named,named);
  assert.equal(state.item,item);
  assert.equal(state.attempt,attempts);
  assert.equal(state.divided,path.includes('split'));
  assert.equal(state.left,limit-path.filter(x=>x!=='stop').length);
  assert(possible.length);
  if (item!=='empty' || path.at(-1)==='stop' || path.length===limit) {
    finalActions(state,{...cfg,seed:possible[0].seed},path);
    const whole=item==='whole', made=item!=='empty';
    return [made,whole,named&&made,named&&(whole||item==='seam'),named&&whole].map(v=>v?possible.length:0);
  }
  assert.equal(state.phase,'water');
  totals.decisions++;
  const available=['stop'];
  if (!path.length) available.push('ask');
  if (cfg.role==='trace') available.push('draw');
  if (f.keepsake==='copy') available.push('delegate');
  if (cfg.role==='mend') {
    if (attempts || path.includes('split')) available.push('patch');
    else if (cfg.mode==='known' && limit-path.length>=2) available.push('split');
  }
  // 依原始签序列而非程序的概率权重分组。每一组在当前输入以前都无法分辨。
  function win(row,id) {
    const trained=id==='pair'||(f.here?cfg.role==='steady':f.plaque);
    const value=row[cfg.mode][attempts];
    return value===1 || value===2 || (value===3 && trained);
  }
  for (const id of ['press','pair']) {
    if (id==='pair' && (!f.here || !f.plaque)) continue;
    const good=possible.filter(x=>win(x,id)).length;
    close(T.odds(state,id),good/possible.length);
    if (good) available.push(id);
  }
  same(T.options(state),available);
  const values={};
  for (const id of available) {
    totals.actions++;
    const test=['press','pair'].includes(id);
    const asked=!path.length && id!=='stop' &&
      (id==='ask' || (f.here && (f.short || !['pair','delegate'].includes(id))));
    assert.equal(T.willAsk(state,id),asked);
    assert(T.caption(state,id).length && T.cost(state,id).length);
    const certain={draw:'outline',delegate:'outline',patch:'seam'}[id] || 'empty';
    const sums=goals.map(()=>0);
    for (const good of test?[true,false]:[null]) {
      const subset=test?possible.filter(x=>win(x,id)===good):possible;
      if (!subset.length) continue;
      const step=T.step(state,id,subset[0].seed);
      const after=decision(cfg,step,subset,path.concat(id),named||asked,
        attempts+Number(test),test && good?'whole':certain);
      after.forEach((n,i)=>sums[i]+=n);
    }
    values[id]=sums;
  }
  return goals.map((goal,i)=>{
    const max=Math.max(...available.map(id=>values[id][i]));
    const got=T.plan(state,goal);
    close(got.best,max/possible.length);
    same(got.ways,available.filter(id=>max && values[id][i]===max));
    for (const v of got.rows) close(v.chance,values[v.id][i]/possible.length);
    totals.checks++;
    return max;
  });
}
function compareAll() {
  for (const {f,code} of profiles.values()) {
    for (const role of f.here?Object.keys(T.roles):['none']) {
      for (const mode of Object.keys(T.modes)) for (const limit of [1,2,3]) {
        totals.config++;
        if (mode==='fresh' && limit===f.limit) totals.live++;
        const cfg={code,role,mode,limit};
        if (mode==='known') totals.known++;
        decision(cfg,T.initial(f,role,mode,limit),mode==='known'?trials.slice(0,1):trials,[],false,0);
      }
    }
  }
  console.log('随机版每个开局 256 份等可能潮签，逐步分组后再比较最佳做法。不抽签版只有一种纸况。');
  console.log(totals);
}
function thresholds() {
  const f=T.facts(T.previous(T.examples[0].code));
  for (const mode of ['fresh','half','fixed']) {
    const point={fresh:1/5,half:5/13,fixed:1/2}[mode];
    // 对照表之外再算，拓工仅在第四档失手，接纸匠第二声能保原拓。
    const one=trials.filter(t=>t[mode][0]!==4).length;
    const two=trials.filter(t=>t[mode][0]!==4 || t[mode][1]!==4).length;
    const stitch=trials.filter(t=>t[mode][0]<=2).length;
    assert.deepEqual([one,two,stitch],[192,{fresh:240,half:216,fixed:192}[mode],128]);
    for (const q of [0,point-.01,point,point+.01,.25,1]) {
      const compare=T.mix(f,mode,'evidence',q);
      close(compare.point,point);
      close(compare.steady.average,(q*one+(1-q)*two)/256);
      close(compare.mend.average,q*stitch/256+1-q);
      assert.equal(compare.winner,q===point?'tie':q<point?'mend':'steady');
    }
    const heard=T.facts(T.previous(T.examples[2].code));
    const pair=T.mix(heard,mode,'evidence',1);
    assert.equal(pair.winner,'tie');
    assert.equal(pair.steady.average,.75);
    const alt=T.mix(f,mode,'both',.25);
    assert.equal(alt.winner,'steady');
    console.log('两人都在，没听完，'+mode+'，临界',point,'，一声占1/4时选',T.mix(f,mode,'evidence',.25).winner);
  }
  assert.throws(()=>T.mix(f,'fresh','whole',1.1));
  assert.throws(()=>T.mix(T.facts(T.previous(T.examples[4].code)),'fresh','whole',0));
}

function stories() {
  const f=i=>T.facts(T.previous(T.examples[i].code));
  const config=(i,role='none',mode='fresh',seed='34110')=>({code:T.examples[i].code,role,mode,limit:f(i).limit,seed});
  const script=(i,ids,role,mode,seed)=>T.run(config(i,role,mode,seed),ids).s;
  for (const [i,e] of T.examples.entries()) {
    const {story,ids}=L.restore(e.code);
    const first=L.itinerary(story,[]);
    assert.throws(()=>T.facts(T.previous(first)));
    assert.equal(ids.reduce(T.priorStep,first),e.code);
    assert(T.previous(e.code).next);
    if (!f(i).here) assert.throws(()=>T.initial(f(i),'mend'));
    for (const mode of Object.keys(T.modes)) {
      const cfg=config(i,'none',mode);
      const initial=T.restore(T.encode(cfg,[]));
      assert.deepEqual(initial,{cfg,path:[]});
    }
  }
  // 改一件前情，观察人手、失手后的机会和对晚间署名的影响。
  assert.deepEqual({...f(0),plaque:false},f(1));
  assert.deepEqual({...f(2),queued:true,limit:1},f(3));
  assert.equal(script(0,['pair']).named,false);
  assert.equal(script(2,['pair']).named,true);
  assert.equal(script(2,['pair']).item,'whole');
  assert.throws(()=>script(1,['pair']));
  assert.throws(()=>script(3,['press','patch'],'mend','fresh','41100'));
  assert.equal(script(2,['press','patch'],'mend','fresh','41100').item,'seam');
  assert.throws(()=>script(4,['draw'],'trace'));
  assert.equal(script(4,['ask','delegate']).named,true);
  assert.equal(script(4,['delegate']).named,false);
  assert.equal(script(6,['delegate']).named,false);
  assert.throws(()=>script(5,['stop','home','tag']));
  assert.throws(()=>script(0,['press','patch','north','show'],'mend'));
  assert.throws(()=>script(0,['pair','shelf','name']));
  assert.equal(script(0,['press','patch','north','name'],'mend').final,'name');
  assert.equal(script(0,['press','patch','shelf','show'],'mend').final,'show');
  assert.equal(script(0,['press','pair']).item,'empty');
  assert.equal(script(0,['press','pair'],'none','fixed').item,'whole');
  assert.throws(()=>script(0,['press','press'],'none','fixed'));
  for (const mode of ['fresh','half','fixed']) {
    const s=script(0,['press'],'none',mode);
    close(T.odds(s,'pair'),{fresh:.75,half:.625,fixed:.5}[mode]);
    const alone=script(1,['press'],'none',mode);
    close(T.odds(alone,'press'),{fresh:.5,half:.25,fixed:0}[mode]);
  }
  // 让时长来自上一折的四段合法经历，场次比例相同，临字和听故事会选出不同的人。
  const [copy,listen]=T.pairs;
  for (const pair of T.pairs) {
    const single=L.restore(T.examples[pair.one].code), double=L.restore(T.examples[pair.two].code);
    assert.deepEqual(single.story,double.story);
    assert.deepEqual(single.ids,['permit',...double.ids]);
    assert.deepEqual(double.ids,['lin',pair===copy?'copy':'listen','againHe']);
    assert.deepEqual({...f(pair.one),queued:false,limit:2},f(pair.two));
  }
  for (const [pair,stitch,winner] of [[copy,224,'steady'],[listen,240,'mend']]) {
    const r=T.linked(pair,'fresh','evidence',.25);
    close(r.steady.average,228/256);
    close(r.mend.average,stitch/256);
    assert.equal(r.winner,winner);
    assert.equal(T.linked(pair,'fresh','both',.25).winner,pair===listen?'tie':'steady');
    // 只有一次时，勾一份字样的能力不能同时保住原拓和姓名。
    const solo=script(pair.one,['press'],'mend');
    const joint=script(pair.one,['pair'],'mend');
    assert.equal(solo.named,true);
    assert.equal(solo.item,'empty');
    assert.equal(joint.named,pair===listen);
    assert.equal(joint.item,'whole');
    assert.equal(script(pair.two,['press','patch'],'mend').item,'seam');
  }
  assert.throws(()=>T.linked({one:2,two:3},'fresh','paper',.25));
  // 重新抽也可能抽回原来的值，两条暗签只有“是否换”不同。
  assert.deepEqual(T.marks('33100','half'),T.marks('33110','half'));
  // 去掉运气，两声时外行可以先问再合按，旧匾一拆便失去这种替代。
  const clear=(i,role)=>T.plan(T.initial(f(i),role,'known'),'evidence').best;
  assert.equal(T.earliest(T.initial(f(0),'none','fresh'),'evidence'),null);
  assert.equal(T.earliest(T.initial(f(0),'none','known'),'evidence'),2);
  assert.equal(T.earliest(T.initial(f(0),'steady','known'),'evidence'),1);
  assert.equal(T.earliest(T.initial(f(1),'mend','known'),'evidence'),2);
  assert.equal(T.earliest(T.initial(f(1),'none','known'),'evidence'),null);
  assert.equal(T.earliest(T.initial(f(3),'none','known'),'evidence'),1);
  assert.equal(clear(0,'none'),1);
  assert.equal(clear(1,'none'),0);
  assert.equal(clear(1,'mend'),1);
  assert.equal(clear(7,'mend'),0);
  assert.equal(clear(3,'mend'),1);
  assert.equal(script(0,['ask','pair'],'none','known').item,'whole');
  assert.throws(()=>script(1,['ask','pair'],'none','known'));
  assert.throws(()=>script(1,['split'],'none','known'));
  assert.throws(()=>script(1,['split'],'mend','fixed'));
  assert.throws(()=>script(7,['split'],'mend','known'));
  assert.throws(()=>script(0,['split','split'],'mend','known'));
  const a=script(1,['split','patch'],'mend','known','11100');
  assert.deepEqual(a,script(1,['split','patch'],'mend','known','44411'));
  assert.equal(a.named,true);
  assert.equal(a.item,'seam');
  assert.equal(script(0,['split','pair'],'mend','known','44411').item,'whole');
  assert.equal(script(0,['pair'],'none','known','11100').named,false);
  assert.equal(script(0,['pair'],'none','known','44411').named,false);
  const supplied=T.encode(config(0,'mend'),['press','patch','shelf','show']);
  for (const bad of [null,'',' __proto__ ','CGL1/xx',supplied+'<',supplied+'/more',
    supplied.replace('/2/','/0/'),supplied.replace('34110','55550'),supplied.replace('press,',''),
    supplied.replace('shelf','north'),supplied.replace('/fresh/','/constructor/'),supplied.replace('againLin','againFake'),
    supplied.replace('mend','__proto__'),supplied.replace('mend','steady'),supplied.replace('show','toString')]) {
    assert.throws(()=>T.restore(bad));
  }
  console.log('八段前情、交接、专长与不合法行程通过。同样一声占四分之一，临过字选拓工，听故事选接纸匠。');
}

if (process.argv[2]==='--handoff' && process.argv[3]) {
  const {cfg,path}=T.restore(process.argv[3]);
  process.stdout.write(T.manuscript(cfg,path));
} else {
  origins();
  stories();
  thresholds();
  compareAll();
}
