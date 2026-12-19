/* 再留一盏灯 · 只读取两份旧排演的规则。所有时间、人物约定均属提案。 */
(function (root, camp, ferry) {
  'use strict';
  const names = {lin:'林岚', he:'禾青'};
  const burnt = ['lin','vow','stamp','he','hand','find','dusk'];
  const kept = ['lin','vow','stamp','he','hand','find','give','dusk'];
  const both = ['lin','vow','stamp','he','find','give','dusk'];
  const open = ['train','box','idle','open'];
  const saw = ['train','box','roof','sacrifice'];
  const late = ['box','idle','roof','sacrifice'];
  const stories = [
    {title:'失约那晚，家书也晚了', night:burnt, dock:saw},
    {title:'没有应下，照样传讯', night:['lin','decline',...burnt.slice(2)], dock:saw},
    {title:'守了约，人已经走了', night:kept, dock:open},
    {title:'送回铜哨，家书也到车上', night:both, dock:open},
    {title:'只拿到了哨', night:['lin','vow','find','dusk'], dock:late},
    {title:'没去过林缘', night:['lin','vow','dusk'], dock:late},
    {title:'先上山，又交了哨', night:kept, dock:saw},
    {title:'只听了请求', night:['lin','dusk'], dock:['idle','idle','idle','close']}
  ];
  const pairs = [
    ['那晚到底去过林缘吗',4,[],5,[], '林岚没看见你拾哨。她能说哪一句话？'],
    ['回绝和失信是一回事吗',0,[],1,[], '哨没还，口信到了。只改你在营火前的答复。'],
    ['当晚交了哨，还能追回谁',2,[],3,[], '两次都守约。先把跑单交出去的那条路，禾青还要赶哪一班车？'],
    ['借到牌就算和好了吗',0,['permit','lin','back'],0,['permit','lin','listen'], '这次代守都有牌。只换你回来接班的时刻，再听次日的答复。'],
    ['都准许落锁，谁真的会锁',3,['permit','lin','listen'],3,['permit','he','listen'], '两个人都肯来，都拿着牌。只换一个当班的人。'],
    ['那一笔还能照着写吗',2,['lin'],6,['lin'], '都按时开渡。晚班再花一板补棚，交料就得拆匾。看北驿多了哪种写法。'],
    ['禾青等到你，林岚会改口吗',4,['he','back'],4,['returnWhistle','he','back'], '都是禾青等到了你。只在乙路补交铜哨。林岚认下哪件事？她肯不肯再等？']
  ];
  // 渡口旧规则只按送板时间算料。借同一时刻的起点算账，绝不从其样例推断人物经历。
  function dockStart(night) {
    const delivery = ferry.supply(night);
    const state = ferry.start(delivery === 0 ? 'sound' : 'missed', 'settle');
    if (state.delivery !== delivery) throw Error('旧排演的到货时间已改变');
    return {...state, source:'custom'};
  }
  function history(night, dock) {
    const prior = camp.replay(night).state;
    let dayshift = dockStart(prior);
    for (const id of dock) dayshift = ferry.step(dayshift, id);
    if (!dayshift.result) throw Error('还没有决定是否开渡');
    return {night:night.slice(), dock:dock.slice(), prior, dayshift};
  }
  function start(story) {
    const {night,dock} = story;
    return {past:history(night,dock), permit:false, returned:false, helper:null, response:null, next:null};
  }
  function phase(s) {
    if (s.next) return 'end';
    if (s.response) return 'tomorrow';
    return s.helper ? 'visit' : 'today';
  }
  // 当天的请求对两人都说过。旧事分别从本人经历取，绝不把全局历史交给另一个角色讲。
  function view(s, who) {
    const n = s.past.prior;
    if (who === 'lin') {
      const received = camp.sounded(n);
      const breach = n.word === 'vow' && !received;
      const reason = breach ? (s.permit ? 'protected' : 'waiting')
        : n.word === 'vow' ? 'honored' : n.word === 'decline' ? 'declined' : 'free';
      const line = {
        waiting:'「你上回说暮钟前送还铜哨。我把灯油添了两遍，没等到。再叫我守到你回来，我不敢应。」',
        protected:'「有这块牌，我点灯就能收柜。今天行。只管今天。」',
        honored:'「上回你说暮钟前，铜哨就真在暮钟前到了。今天我也等你。」',
        declined:received ? '「你那天说不能应我，后来还是送来了铜哨。今儿换我帮你。」'
          : '「那晚你说不能应我。我记得。说不行，胜过叫人空等。今儿我替你守。」',
        free:received ? '「那晚你没许诺，也把哨送回来了。今天我等你。」' :
          n.lin ? '「那晚你听了我的难处，没许过我什么。今儿说好了，我就等到点灯。」'
            : '「趁天还早，带他去吧。点灯前来换我就行。」'
      }[reason];
      const reply = s.returned && !s.permit && breach
        ? '「哨我收了。可等到那晚灯油烧干，也没等到你。今天我得有个准时走的法子。」'
        : line;
      return {reason, yes:!breach || s.permit, line:reply, fallback:breach && !s.permit
        ? '她指了指渡工腰间的小木牌。「那是封柜牌。借来，我就能到点落锁。」'
        : reason==='protected' ? '她指指门口那副扁担。「晚来的几个，就只好明早再跑一趟了。」'
        : s.permit ? '她朝柜门的锁抬了抬下巴。「灯一亮你还没回来，我就落锁。」'
          : '「没有封柜牌，你不回来，我可走不了。」'};
    }
    if (who !== 'he') throw Error('不是这两位同伴');
    const pending = camp.sent(n);
    return pending
      ? {reason:'letter',yes:false,line:'「上回我往山里跑，给爹的信在怀里睡了七天。今天我要亲手交给车把式。」',
         fallback:'禾青拿出一截细绳，给阿棠的工牌打了个结。「我领你认车。柜上我不留。」'}
      : {reason:'mailed',yes:true,line:n.he ? '「上回那封信搭上了车。今天我不赶路，你们去吧。」'
           : '「上一趟车刚把给爹的信捎走。今天我不用赶车，柜子我守。」',
         fallback:s.permit ? '「有牌我也不落锁。晚来的脚夫，总得拿到铺盖。」'
           : '「柜子交给我。晚来的脚夫，总得拿到铺盖。」'};
  }
  function report(s) {
    if (!s.response) return null;
    const together = Object.hasOwn(names, s.helper);
    const onTime = s.response === 'back';
    const locked = !onTime && s.helper === 'lin' && s.permit;
    return {
      together, onTime:together ? onTime : null, locked,
      waited:together && !onTime && !locked,
      keepsake: s.response === 'skip' ? 'none' : s.response === 'copy' ? 'copy' : 'written',
      heard:s.response === 'listen',
      firstLetter:camp.sent(s.past.prior) ? 'now' : 'then'
    };
  }
  function tomorrow(s, who) {
    const r = report(s);
    if (!r) throw Error('今夜还没过完');
    const mine = s.helper === who;
    if (who === 'lin') {
      const yes = mine ? r.onTime : s.past.prior.word !== 'vow' || camp.sounded(s.past.prior);
      const line = mine
        ? yes ? '「昨天灯还没点，你就回来了。今儿没牌也行。」'
          : r.locked ? '「昨儿我能走，是因为有牌。灯亮前你没来。今天我不应。」'
            : '「昨天灯都点了，还是我一个人守。今天不等了。」'
        : yes ? '「今天我能来。说好几时，就几时。」' :
          s.returned ? '「哨我昨天收了。可我那晚等过一回，没牌我还是不敢应。」'
            : '「那晚的铜哨我没等来。今天没牌，我不守。」';
      return {yes,line};
    }
    if (who !== 'he') throw Error('不是这两位同伴');
    const yes = !mine || r.onTime;
    const line = mine
      ? yes ? '「你比灯还早一步。今儿柜上我来。」' : '「昨天我肯等，是怕他们拿不到铺盖。今天别再把我算进去了。」'
      : r.firstLetter === 'now' ? '「昨儿我看着车把式把信放进袋子里了。今儿让我来。」'
        : '「我今天有空。把领牌簿给我吧。」';
    return {yes,line};
  }
  const options = {
    returnWhistle:['现在交还铜哨','哨还在你身上。现在交，已经迟了七天。'],
    permit:['先向渡工借封柜牌','今夜点灯时可以落锁。借牌还没托人。'],
    lin:['请林岚代守','「点灯前我回来换你。」和阿棠一起去。'],
    he:['请禾青代守','「点灯前我回来换你。」和阿棠一起去。'],
    self:['我提前接班','让阿棠独自去。你留在柜前。'],
    skip:['照原班守柜','阿棠留到点灯。你按时接班。'],
    back:['趁天亮赶回去','现在能准时接班。阿棠留下等字。'],
    listen:['留下听她讲开渡那天','她会写完这个「棠」。你将错过换班。'],
    copy:['替阿棠压住旧拓样','让他照她当年的笔迹学写。你将错过换班。'],
    againLin:['请林岚接过簿子','你和阿棠一起去见渡工。'],
    againHe:['请禾青接过簿子','你和阿棠一起去见渡工。'],
    againSelf:['我守，让阿棠去','今天也可以不托付给谁。']
  };
  function choices(s) {
    const p = phase(s), ids = [];
    if (p === 'today') {
      if (!s.returned && s.past.prior.whistle==='held') ids.push('returnWhistle');
      if (!s.permit) ids.push('permit');
      for (const who of ['lin','he']) if (view(s,who).yes) ids.push(who);
      ids.push('self','skip');
    }
    if (p === 'visit') {
      ids.push('back','listen');
      if (s.past.dayshift.plaque) ids.push('copy');
    }
    if (p === 'tomorrow') {
      if (tomorrow(s,'lin').yes) ids.push('againLin');
      if (tomorrow(s,'he').yes) ids.push('againHe');
      ids.push('againSelf');
    }
    return ids;
  }
  function step(s,id) {
    if (!choices(s).includes(id)) throw Error('这条路上此刻不能执行 '+id);
    if (id === 'returnWhistle') return {...s,returned:true};
    if (id === 'permit') return {...s,permit:true};
    if (id === 'lin' || id === 'he') return {...s,helper:id};
    if (id === 'self' || id === 'skip') return {...s,helper:id,response:id};
    if (phase(s) === 'visit') return {...s,response:id};
    return {...s,next:id};
  }
  const play = (story,ids=[]) => ids.reduce(step,start(story));
  const examples = i => {
    const [title,a,x,b,y,note] = pairs[i];
    return {title,note,paths:[{story:stories[a],ids:x},{story:stories[b],ids:y}]};
  };
  function personal(story, ids) {
    const s = play(story,ids);
    const base = ids.filter(x=>['returnWhistle','permit'].includes(x));
    if (s.helper === 'lin' || s.helper === 'he') {
      const chosen = s.response || 'back';
      const alternate = chosen === 'back' ? 'listen' : 'back';
      const paths = [chosen,alternate].map(id => ({story, ids:[...base,s.helper,id]}));
      return {title:'只改这一局的返程',note:'同一人当班。两路都停在次晨问完，还没有把新班次交给任何人。',paths};
    }
    const other = s.permit ? base.filter(x=>x!=='permit') : [...base,'permit'];
    return {title:'只改这一局借没借牌',note:'回到托付前，保留你对铜哨的处置。谁答应了，又有谁仍然不肯？',
            paths:[{story,ids:base},{story,ids:other}]};
  }
  // 交接稿只给执笔者。分开写能复述的消息、当前愿意承担的事、已经兑现的事。
  function handoff(s) {
    const n=s.past.prior, f=s.past.dayshift, r=report(s);
    const lines=[
      '换岗夜 · 林岚　'+(n.lin?'':'未交谈。')+camp.linView(n)+'。',
      '换岗夜 · 禾青　'+(n.he?'':'未交谈。')+camp.heView(n)+'。'+(camp.sent(n)?'家书因此迟七天。':'当晚寄出家书。')
    ];
    const hidden = n.whistle==='lost'?'没拾到哨。':
      '拾哨无人目击。'+(n.whistle==='held'?(s.returned?'七天后才当面补交给林岚。':'哨仍在玩家身上。'):'');
    lines.push('编剧知情　'+hidden+(f.plaque?'旧匾保住，阿棠有原字拓样。':'旧匾已拆，无法临原字。'));
    const grant = s.permit?'借的封柜牌只管当晚。':'未借封柜牌。';
    const lin = view(s,'lin');
    const readiness = (lin.yes ? lin.reason==='protected'?'林岚凭牌才肯守。':'林岚肯守。':'林岚曾空等，无牌不守。')+
      (camp.sent(n)?'禾青要亲自寄信，不守。':'禾青肯守。');
    lines.push('七日后　阿棠想去北驿请渡工的母亲题工牌。'+grant+readiness);
    const assigned = !s.helper ? '只问了意向，尚未托人。' : s.helper==='self'?'玩家提前接班，阿棠独去。':
      s.helper==='skip'?'照原班，阿棠没去。':names[s.helper]+'代守，玩家答应点灯前回来换她。玩家陪阿棠去北驿。';
    lines.push('柜前　'+assigned);
    const opening='玩家只听老人说「我那年啊，背后也有这么多人等着。」';
    if (phase(s)==='visit') lines.push('北驿　老人写了半个棠。'+opening+'再留就要迟到。');
    if (r) {
      const timing = !r.together ? '没有向同伴许诺。' : r.onTime?names[s.helper]+'见玩家按时接班。':
        r.locked?'灯亮时玩家未到，林岚按牌落锁，脚夫白跑。':'玩家迟到，'+names[s.helper]+'多等到铺盖取走。';
      const mark = {none:'牌上没字。',written:'老人写了棠字。',copy:'玩家帮压拓样，工牌两面分别有新字和临摹的旧笔。'}[r.keepsake];
      const storyHeard = r.heard ? '玩家听老人说当年有人伸手替她挡风。' :
        r.together ? opening+(s.response==='back'?'随即先走。':'') : '';
      lines.push('掌灯　'+timing+mark+storyHeard+
        (r.firstLetter==='now'?'禾青已亲手寄信。':''));
      if (r.together) lines.push('见证　'+(s.helper==='lin'?'禾青':'林岚')+'没在柜前见证换班。代守的人也不知北驿的经过。');
      const agreed = ['lin','he'].filter(k=>tomorrow(s,k).yes).map(k=>names[k]);
      const purpose = s.response==='skip' ? '问下次北车的日子' : '给他看新牌';
      lines.push('次晨　阿棠想去渡工家'+purpose+'。今天没有封柜牌。'+(agreed.length?agreed.join('、')+'肯守。':'两人都不肯替班。')+
        (s.next?'':'还没交簿。'));
      if (s.next) {
        const journey = s.next==='againSelf' ? '玩家接簿，阿棠独去。' :
          (s.next==='againLin'?'林岚':'禾青')+'接簿，玩家和阿棠同去。';
        lines.push('停在这里　'+journey+(r.locked?'脚夫回来排队。':'脚夫已带走铺盖。')+'之后的事未定。');
      }
    }
    if (!s.next) lines.push('仍可选　'+choices(s).map(x=>options[x][0]).join('、')+'。');
    return lines;
  }
  // 仅传递动作，不反序列化角色状态。三段都在各自的原规则里从头跑一次。
  function itinerary(story, ids) {
    return ['CGL1',story.night.join(','),story.dock.join(','),ids.join(',')].join('|');
  }
  function restore(code) {
    if (typeof code!=='string' || code.length>500 ||
        !/^CGL1\|[a-zA-Z,]+\|[a-zA-Z,]+\|[a-zA-Z,]*$/.test(code)) {
      throw Error('请只粘贴交接稿里以 CGL1 开头的完整一行。');
    }
    const [,night,dock,path]=code.split('|');
    const story=stories.find(x=>x.night.join(',')===night && x.dock.join(',')===dock)
      || {title:'交接稿里的经历',night:night.split(','),dock:dock.split(',')};
    const ids=path ? path.split(',') : [];
    try { play(story,ids); }
    catch { throw Error('这条行程走不通。请检查有没有漏掉、改动或调换动作。'); }
    return {story,ids};
  }
  function manuscript(story, ids) {
    return ['# 再留一盏灯 · 单局交接','CGame 策划提案，未接入游戏。以下是编剧记录。写对白时只用各人能知道的事。',
      ...handoff(play(story,ids)),'## 复走行程','在同版排演页的「换前情」中展开「从交接稿接着走」，只粘贴下面一行。',
      itinerary(story,ids),''].join('\n\n');
  }
  const api = {names,stories,pairs,examples,personal,handoff,itinerary,restore,manuscript,
               dockStart,history,start,phase,view,report,tomorrow,options,choices,step,play};
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.Lamp = api;
})(globalThis, typeof module !== 'undefined' && module.exports ? require('../whistle/rules.js') : globalThis.CampStudy,
   typeof module !== 'undefined' && module.exports ? require('../ferry/ledger.js') : globalThis.Ferry);
