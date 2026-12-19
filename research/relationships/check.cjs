// 只用 Node 标准库。从旧动作重推当事人的经历，与本次排演的每一步核对。
'use strict';
const assert = require('node:assert/strict');
const Camp = require('../../project/whistle/rules.js');
const Ferry = require('../../project/ferry/ledger.js');
const Lamp = require('../../project/return/story.js');

// 纸面音乐例。逐步消耗一次约定，同直接数出这是第几次真正的招手比较。
function music() {
  const calls = [0,0,0];
  let both = 0;
  for (const du of [false,true]) for (const li of [false,true]) {
    const actions = ['自己','留白','招手'];
    for (const one of actions) for (const two of actions) {
      const turns = [one,two];
      let owed = li;
      const played = [];
      for (let i=0; i<turns.length; i++) {
        const job = turns[i];
        let sound = job;
        if (job === '招手') {
          sound = owed ? '栗子' : du ? '杜姐' : '无人';
          owed = false;
        }
        const expected = job !== '招手' ? job :
          li && !turns.slice(0,i).includes('招手') ? '栗子' : du ? '杜姐' : '无人';
        assert.equal(sound,expected);
        played.push(sound);
      }
      calls[turns.filter(x=>x==='招手').length]++;
      if (played.includes('杜姐') && played.includes('栗子')) both++;
      assert.notDeepEqual(played,['杜姐','栗子']);
      const next = eveningEnd({du,owed});
      assert.equal(next,du?'杜姐':'无人');
    }
  }
  assert.deepEqual(calls,[16,16,4]);
  assert.equal(both,1);
  console.log('给我起个头 · 36 局，招手零、一、二次',calls,'同时接过',both);
}
function eveningEnd(state) {
  // 今晚的约自动过期，即使从未招手。
  const morning = {...state,owed:false};
  return morning.owed ? '栗子' : morning.du ? '杜姐' : '无人';
}

function* nights(s=Camp.start(),route=[]) {
  if (s.closed) yield route;
  else for (const id of Object.keys(Camp.actions)) {
    if (Camp.can(s,id)) yield* nights(Camp.step(s,id),[...route,id]);
  }
}

// 直接枚举三班行动，每个前缀用累计投入与到货核查，独立于渡口逐步扣料的实现。
function docks(hasSignal) {
  const jobs=['idle','train','box','roof'];
  const paths=[];
  for (const a of jobs) for (const b of jobs) for (const c of jobs) {
    const plan=[a,b,c], work=plan.filter(id=>id!=='idle');
    if (new Set(work).size!==work.length || c==='box') continue;
    if (work.length-Number(c!=='idle') > 1+Number(hasSignal)) continue;
    const left=2+2*Number(a==='train')-work.length;
    if (left<0) continue;
    for (const last of ['close',left>=2?'open':'sacrifice']) {
      paths.push({dock:[a,b,c,last],plaque:last!=='sacrifice'});
    }
  }
  return paths;
}

const counts={nights:0,prior:0,states:0,ends:0,afternoon:[0,0,0,0],morning:[0,0,0,0],
              kept:0,lateReturn:0,missed:0,protected:0,unseen:0};
const observations=new Map();
let maxText=0, maxCode=0;
function sameView(key,value) {
  const serialized=JSON.stringify(value);
  if (observations.has(key)) assert.equal(observations.get(key),serialized,key);
  else observations.set(key,serialized);
}
function allowed(n,plaque,s) {
  // 用源动作判断，避免把牌子、私下拾取、听到其他人的谈话当成托付。
  const yes=!n.includes('vow') || n.includes('give');
  const north=!n.includes('hand') && !n.includes('flag');
  const initialHeld=n.includes('find') && !n.includes('give');
  const expected=[];
  if (!s.helper) {
    if (initialHeld && !s.returned) expected.push('returnWhistle');
    if (!s.permit) expected.push('permit');
    if (yes || s.permit) expected.push('lin');
    if (north) expected.push('he');
    expected.push('self','skip');
    const lin=Lamp.view(s,'lin'), he=Lamp.view(s,'he');
    assert.equal(lin.yes,yes || s.permit);
    assert.equal(he.yes,north);
    // 两人没见过拾哨。只改变背包而没有交付，台词和未做的动作也不变。
    const word=n.includes('vow')?'vow':n.includes('decline')?'decline':'none';
    sameView(['林',n.includes('lin'),word,n.includes('give'),s.returned,s.permit].join(),lin);
    sameView(['禾',north,n.includes('he'),s.permit].join(),he);
    if (!s.permit && !s.returned) {
      counts.afternoon[2*Number(yes)+Number(north)]++;
      if (initialHeld) counts.unseen++;
    }
    if (!yes && s.permit) counts.protected++;
    assert.equal(Lamp.report(s),null);
  } else if (!s.response) {
    expected.push('back','listen');
    if(plaque) expected.push('copy');
  } else {
    const helped=['lin','he'].includes(s.helper);
    const late=['listen','copy'].includes(s.response);
    const closed=late && s.helper==='lin' && s.permit;
    const nextLin=s.helper==='lin'?!late:yes;
    const nextHe=s.helper!=='he' || !late;
    const r=Lamp.report(s);
    assert.deepEqual(r,{
      together:helped,onTime:helped ? !late : null,locked:closed,waited:late && !closed,
      keepsake:s.helper==='skip'?'none':s.response==='copy'?'copy':'written',
      heard:s.response==='listen',firstLetter:north?'then':'now'
    });
    const lin=Lamp.tomorrow(s,'lin'), he=Lamp.tomorrow(s,'he');
    assert.equal(lin.yes,nextLin);
    assert.equal(he.yes,nextHe);
    // 次晨另一位没有听到经过。不能据同伴被拖班改变答复。
    sameView(['次林',s.helper==='lin'?(late?closed?'lock':'late':'back'):yes?'yes':s.returned?'returned':'no'].join(),lin);
    sameView(['次禾',s.helper==='he'?(late?'late':'back'):String(north)].join(),he);
    if (s.next) {
      counts.ends++;
      if(s.returned) counts.lateReturn++;
      if(late) counts.missed++;
    } else {
      counts.morning[2*Number(nextLin)+Number(nextHe)]++;
      if (nextLin) expected.push('againLin');
      if (nextHe) expected.push('againHe');
      expected.push('againSelf');
    }
  }
  return expected;
}
// 对两次答复各改错一个条件。沿原路逐步查，不允许错误规则额外产生的行动污染后续。
function mistakes(s) {
  const first=Lamp.phase(s)==='today' && s.returned && !Lamp.view(s,'lin').yes;
  const second=Lamp.phase(s)==='tomorrow' && s.response==='back' && !Lamp.tomorrow(s,'lin').yes;
  return Number(first) + 2*Number(second);
}
function probe({story,ids}) {
  let s=Lamp.start(story), flags=mistakes(s);
  for (const id of ids) {
    s=Lamp.step(s,id);
    flags|=mistakes(s);
  }
  return flags;
}
const detected=[0,0,0,0];
function traverse(n,plaque,s,trail,checked,flags=0) {
  counts.states++;
  flags|=mistakes(s);
  if (Lamp.phase(s)==='tomorrow') detected[flags]++;
  const expected=allowed(n,plaque,s);
  assert.deepEqual(Lamp.choices(s),expected);
  // 所有会进入交接短文的旧事，另在每段起点核对完整行动顺序。
  const key=[JSON.stringify(s.past.prior),plaque,trail.join('/')].join();
  if (!checked.has(key)) {
    checked.add(key);
    assert.deepEqual(Lamp.play(s.past,trail),s);
    const recap=Lamp.handoff(s).join('\n');
    assert(!/undefined|null|NaN/.test(recap));
    assert.equal(recap.includes('补交'),s.returned);
    assert.equal(recap.includes('次晨　'),Boolean(s.response));
    assert.equal(recap.includes('还没交簿'),Boolean(s.response && !s.next));
    assert.equal(recap.includes('在驿棚听见哨声'),n.includes('give') && !n.slice(0,n.indexOf('give')).some(id=>['north','flag','hand'].includes(id)));
    assert.equal(recap.includes('拾哨无人目击'),n.includes('find'));
    assert.equal(recap.includes('林岚　未交谈'),!n.includes('lin'));
    assert.equal(recap.includes('禾青　未交谈'),!n.includes('he'));
    assert.equal(recap.includes('写了半个棠'),!!s.helper && !s.response);
    assert.equal(recap.includes('伸手替她挡风'),s.response==='listen');
    assert.equal(recap.includes('背后也有这么多人等着'),['lin','he'].includes(s.helper) && s.response!=='listen');
    assert.equal(recap.includes('随即先走'),s.response==='back');
    assert.equal(recap.includes('次晨　阿棠想去渡工家问'),s.response==='skip');
    assert.equal(recap.includes('给他看新牌'),!!s.response && s.response!=='skip');
    assert.equal(recap.includes('之后的事未定'),!!s.next);
    assert.equal(recap.includes('脚夫回来排队'),!!s.next && s.helper==='lin' && s.permit && s.response!=='back');
    assert.equal(recap.includes('玩家和阿棠同去'),!!s.next && s.next!=='againSelf');
    assert.equal(recap.includes('玩家接簿，阿棠独去'),s.next==='againSelf');
    assert.equal(recap.includes('禾青没在柜前见证'),!!s.response && s.helper==='lin');
    assert.equal(recap.includes('林岚没在柜前见证'),!!s.response && s.helper==='he');
    const file=Lamp.manuscript(s.past,trail);
    const code=file.trim().split('\n').at(-1);
    assert.equal(code,Lamp.itinerary(s.past,trail));
    const restored=Lamp.restore(code);
    assert.deepEqual(restored.ids,trail);
    assert.deepEqual(Lamp.play(restored.story,restored.ids),s);
    assert.equal(Lamp.manuscript(restored.story,restored.ids),file);
    maxText=Math.max(maxText,recap.length);
    maxCode=Math.max(maxCode,code.length);
    const pair=Lamp.personal(s.past,trail);
    for (const x of pair.paths) {
      const test=Lamp.play(x.story,x.ids);
      assert.equal(test.returned,s.returned);
      assert(!test.next);
    }
  }
  for(const id of expected) {
    const next=Lamp.step(s,id);
    assert.equal(next.past,s.past);
    assert.equal(next.permit,s.permit || id==='permit');
    assert.equal(next.returned,s.returned || id==='returnWhistle');
    assert.equal(next.helper,['lin','he','skip','self'].includes(id)?id:s.helper);
    assert.equal(next.response,['back','listen','copy','skip','self'].includes(id)?id:s.response);
    assert.equal(next.next,id.startsWith('again')?id:null);
    traverse(n,plaque,next,[...trail,id],checked,flags);
  }
}
function branches() {
  const shifts=[docks(false),docks(true)];
  const distinct=new Set(),checked=new Set();
  const totals=[0,0];
  for (const night of nights()) {
    counts.nights++;
    const prev=Camp.replay(night).state;
    distinct.add(JSON.stringify(prev));
    const early=Number(night.some(id=>['give','flag','hand'].includes(id)));
    assert.equal(Ferry.supply(prev),early?0:2);
    totals[early]++;
    const actual=Ferry.all(Lamp.dockStart(prev));
    assert.deepEqual(actual.map(x=>x.route.join()).sort(),shifts[early].map(x=>x.dock.join()).sort());
    for (const {dock,plaque} of shifts[early]) {
      const s=Lamp.start({night,dock});
      assert.deepEqual(s.past.prior,prev);
      assert.equal(s.past.dayshift.plaque,plaque);
      const code=Lamp.itinerary(s.past,[]);
      const restored=Lamp.restore(code);
      assert.deepEqual(restored.story.night,night);
      assert.deepEqual(restored.story.dock,dock);
      assert.deepEqual(restored.ids,[]);
      counts.prior++;
      counts.kept+=Number(plaque);
      traverse(night,plaque,s,[],checked);
    }
  }
  assert.equal(counts.nights,896);
  assert.equal(distinct.size,75);
  assert.deepEqual(totals,[344,552]);
  assert.deepEqual(shifts.map(a=>a.length),[34,48]);
  assert.equal(counts.prior,38192);
  assert(counts.morning.every(x=>x>0) && counts.afternoon.every(x=>x>0));
  console.log('换岗顺序',counts.nights,'暮钟状态',distinct.size,'迟早到货分别',totals,'各接渡口',shifts.map(a=>a.length));
  console.log('复走',counts.prior,'份完整前情，保匾',counts.kept,'持哨未交',counts.unseen);
  console.log('无人、仅禾、仅林、两人　初问',counts.afternoon,'次晨（含换序）',counts.morning);
  console.log('新场景前缀含终局',counts.states,'终局',counts.ends,'其中玩家迟到',counts.missed,'补交过哨',counts.lateReturn);
  console.log('复核交接与个人对照的不同条件',checked.size,'逐人能区分的观察分组',observations.size);
  console.log('样本最长交接正文',maxText,'最长行程',maxCode);
  assert(maxCode<500);
  assert.equal(detected.reduce((a,b)=>a+b),counts.morning.reduce((a,b)=>a+b));
  assert(detected.every(x=>x>0));
  console.log('问到次晨的行动路径 · 均未揭出、仅补交、仅共享、两者都揭出',detected);
}
// 复走文档里真正能复制的几行，防止手工抄写改变人物经历。
function documents() {
  const fs=require('node:fs'), path=require('node:path');
  const routes=file=>{
    const text=fs.readFileSync(path.resolve(__dirname,file),'utf8');
    return text.match(/CGL1\|[A-Za-z,]+\|[A-Za-z,]+\|[A-Za-z,]*/g) || [];
  };
  const saved=routes('README.md');
  const seventh=Lamp.examples(6).paths.map(x=>Lamp.itinerary(x.story,x.ids));
  assert.deepEqual(saved.slice(0,2),seventh);
  assert.deepEqual(routes('../../project/return.md'),[seventh[1]]);
  const field=saved.slice(2).map(code=>{
    const {story,ids}=Lamp.restore(code);
    const s=Lamp.play(story,ids);
    assert.equal(Lamp.phase(s),'tomorrow');
    assert.deepEqual(Lamp.choices(s),['againHe','againSelf']);
    assert(s.returned && s.permit && Lamp.view(s,'he').yes && !s.past.dayshift.plaque);
    assert(!s.past.prior.he && s.past.prior.word==='vow');
    return s;
  });
  assert.deepEqual(field.map(s=>[s.helper,s.response]),[['he','back'],['lin','listen']]);
  assert.deepEqual(field[0].past,field[1].past);
  assert.deepEqual(field.map(s=>Lamp.report(s).locked),[false,true]);
  assert.deepEqual(field.map(s=>Lamp.handoff(s).join('').includes('伸手替她挡风')),[false,true]);
  assert(Lamp.handoff(field[0]).join('').includes('背后也有这么多人等着'));
  console.log('第七组、单局命令和两份交接试读行程均可复走。');
}
function samples() {
  for(const story of Lamp.stories) Lamp.play(story);
  const code=Lamp.itinerary(Lamp.stories[0],[]);
  for(const wrong of [null,10,[],{},'','CGL2'+code.slice(4),code+'<div>',code+'A'.repeat(501),
    code+'\nlin',code+'lin',code+'constructor',code+'permit,permit',code+'he',code+'permit,lin,copy',
    code+'permit,lin,listen,againLin',code+'|',code+'self,',code.replace('vow','constructor'),
    code.replace(',dusk',''),code.replace('box','train'),code.replace('roof','idle')]) {
    assert.throws(()=>Lamp.restore(wrong));
  }
  const run=i=>Lamp.examples(i).paths.map(x=>Lamp.play(x.story,x.ids));
  const [held,lost]=run(0);
  for (const who of ['lin','he']) assert.deepEqual(Lamp.view(held,who),Lamp.view(lost,who));
  assert(Lamp.choices(held).includes('returnWhistle'));
  assert.throws(()=>Lamp.step(lost,'returnWhistle'));
  const delivered=Lamp.step(held,'returnWhistle');
  assert(!Lamp.view(delivered,'lin').yes);
  assert.notDeepEqual(Lamp.view(delivered,'lin'),Lamp.view(held,'lin'));
  assert.throws(()=>Lamp.step(delivered,'returnWhistle'));
  assert.throws(()=>Lamp.step(held,'lin'));
  const help=(i,who)=>run(i).map(x=>Lamp.view(x,who).yes);
  assert.deepEqual(help(1,'lin'),[false,true]);
  assert.deepEqual(help(1,'he'),[false,false]);
  assert.deepEqual(help(2,'he'),[false,true]);
  assert.deepEqual(help(2,'lin'),[true,true]);
  assert.deepEqual(run(3).map(s=>Lamp.tomorrow(s,'lin').yes),[true,false]);
  assert.deepEqual(run(4).map(s=>Lamp.report(s).locked),[true,false]);
  assert.deepEqual(run(5).map(s=>Lamp.choices(s).includes('copy')),[true,false]);
  assert.throws(()=>Lamp.step(run(5)[1],'copy'));
  for(let i=0;i<6;i++) assert.deepEqual(Lamp.examples(i).paths.map(probe),[0,0]);
  assert.deepEqual(Lamp.examples(6).paths.map(probe),[2,3]);
  const [noGift,gift]=run(6);
  for(const s of [noGift,gift]) {
    assert(!Lamp.view(s,'lin').yes && !Lamp.tomorrow(s,'lin').yes);
    assert(Lamp.tomorrow(s,'he').yes);
  }
  assert.notEqual(Lamp.tomorrow(noGift,'lin').line,Lamp.tomorrow(gift,'lin').line);
  assert.equal(probe({story:Lamp.stories[0],ids:['returnWhistle']}),1);
  assert.throws(()=>Lamp.step(run(3)[1],'againLin'));
  assert.throws(()=>Lamp.start({night:['lin'],dock:[]}));
  assert.throws(()=>Lamp.start({night:['dusk'],dock:['box','train']}));
  assert.throws(()=>Lamp.start({night:['dusk'],dock:['idle']}));
  assert.throws(()=>Lamp.step(Lamp.step(held,'permit'),'permit'));
  assert.deepEqual(Lamp.play(Lamp.stories[0],['permit','returnWhistle']),
                   Lamp.play(Lamp.stories[0],['returnWhistle','permit']));
}
if (process.argv.length===4 && process.argv[2]==='--handoff') {
  try {
    const {story,ids}=Lamp.restore(process.argv[3]);
    console.log('再留一盏灯 · 单局交接 · 策划提案，未接入游戏');
    console.log(Lamp.handoff(Lamp.play(story,ids)).join('\n'));
  } catch (err) {
    console.error(err.message);
    process.exitCode=1;
  }
} else if (process.argv.length!==2) {
  console.error('无参数可复算全部路径，或用 --handoff "CGL1|…" 核对单局交接稿。');
  process.exitCode=1;
} else {
  music();
  samples();
  documents();
  branches();
}
