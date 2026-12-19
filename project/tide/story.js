/* 帮阿棠拓字 · 只接受可在旧规则中重走的前情。这里所有资格与时间均为策划提案。 */
(function (root, lamp) {
  'use strict';
  const roles = {
    none: ['没学过这一行', '自己拓字有 50% 的把握。找阿棠帮忙能提高到 75%。', '徒'],
    trace: ['摹字匠', '花一个回合描下字形，一定成功。纸上没有石纹，不能算原拓。', '摹'],
    steady: ['拓工', '自己拓字的成功率是 75%。阿棠帮忙也不会更高。', '拓'],
    mend: ['接纸匠', '纸破了可以再花一个回合接好。石纹还在，但会留一道接缝。', '接']
  };
  const modes = {
    fresh: ['换一张纸', '再拓一次，换一张纸。上一张裂了，不影响下一张。', 2],
    half: ['浪有时会变', '再拓时，有 50% 的概率难度不变，有 50% 的概率重新随机。新签也可能和旧签相同。', 1],
    fixed: ['同一块湿石', '这阵子石面的干湿程度不变。照旧再拓没有用，看看谁能搭手。', 0],
    known: ['不抽签', '石上有道看得清的裂纹。拓工或练过按纸的阿棠能揭出整张。接纸匠还可先分开揭，再用一回合接起来。', 0]
  };
  const items = {whole:'整张原拓', seam:'接缝原拓', outline:'勾本', empty:'没留下字'};
  const actions = {
    press:'独自拓字', pair:'请阿棠合按', draw:'沿石纹勾字', delegate:'让阿棠勾字',
    split:'分两片揭纸', patch:'接起这张纸', ask:'先开口问人', stop:'收手离开',
    north:'托人捎往北驿', shelf:'留在渡口柜前', home:'回到渡口',
    show:'让她对着纸临字', name:'说出挡风人的名字', tag:'给她看工牌上的「棠」', wait:'约她下次来看'
  };
  const goals = {
    paper: ['带走字样', x=>x.item!=='empty'],
    whole: ['整张原拓', x=>x.item==='whole'],
    named: ['字样和姓名', x=>x.named && x.item!=='empty'],
    evidence: ['原拓和姓名', x=>x.named && ['whole','seam'].includes(x.item)],
    both: ['整张和姓名', x=>x.named && x.item==='whole']
  };
  const examples = [
    ['赶回来换了班', 2, 'lin,back,againLin', '旧匾还在。林岚守柜，阿棠会按纸。'],
    ['修棚时拆了旧匾', 6, 'lin,back,againLin', '同样按时回来。阿棠没练过拓匾。'],
    ['听完那一夜', 2, 'lin,listen,againHe', '林岚多等了。禾青接班，你知道该提醒阿棠问哪一句。'],
    ['脚夫白跑一趟', 2, 'permit,lin,listen,againHe', '昨晚有封柜牌，脚夫今早重来。只剩一个回合。'],
    ['我自己值班', 2, 'lin,copy,againSelf', '你在柜上。阿棠会勾字，一人去见渡工。'],
    ['错过了北车', 0, 'skip,againSelf', '昨夜没有题字。今晨阿棠独去问下一趟车。'],
    ['临过旧字的搭档', 2, 'lin,copy,againHe', '禾青守柜。阿棠能代你勾字，也能替你按纸。'],
    ['为临旧字误了换班', 2, 'permit,lin,copy,againHe', '林岚凭牌落了锁，脚夫今早重来。阿棠学过勾字，只剩一个回合。']
  ].map(([title,index,path,note])=>({
    title,note,code:lamp.itinerary(lamp.stories[index],path.split(','))
  }));
  const pairs=[
    {name:'临旧字',one:7,two:6},
    {name:'听故事',one:3,two:2}
  ];
  function previous(code) {
    const {story,ids}=lamp.restore(code);
    return lamp.play(story,ids);
  }
  function priorStep(code, id) {
    const {story,ids}=lamp.restore(code);
    lamp.step(lamp.play(story,ids),id);
    return lamp.itinerary(story,ids.concat(id));
  }
  function facts(s) {
    if (lamp.phase(s)!=='end') throw Error('请先演到次晨交簿。');
    const r=lamp.report(s);
    const here=s.next!=='againSelf';
    return {
      here, plaque:s.past.dayshift.plaque, keepsake:r.keepsake,
      short:here && r.heard, queued:r.locked, limit:r.locked?1:2,
      desk:here?(s.next==='againLin'?'林岚':'禾青'):'你'
    };
  }
  const sum = xs=>xs.reduce((a,b)=>a+b,0);
  const goodSeed=seed=>typeof seed==='string' && /^[1-4]{3}[01]{2}$/.test(seed);
  // 先装入三次候选纸况和两次是否改换的标记。按实际尝试次数消耗，查看或问话不耗签。
  function marks(seed, mode) {
    if (!goodSeed(seed) || !Object.hasOwn(modes, mode)) throw Error('随机序列格式不对。');
    if (mode==='known') return [3,3,3]; // 只作规则对照，第三档直接公开，不消耗随机序列。
    const values=[Number(seed[0])];
    for (let i=1;i<3;i++) {
      const change=mode==='fresh' || (mode==='half' && seed[2+i]==='1');
      values.push(change ? Number(seed[i]) : values.at(-1));
    }
    return values;
  }
  function initial(f, role, mode='fresh', limit=f.limit) {
    if (!Object.hasOwn(roles,role) || (!f.here && role!=='none')) throw Error('这位手艺人没有到场。');
    if (!Object.hasOwn(modes,mode) || ![1,2,3].includes(limit)) throw Error('请选有效的潮次和纸况。');
    return {f,role,mode,limit,left:limit, phase:'water',attempt:0,
            weights:mode==='known'?[0,0,1,0]:[1,1,1,1], divided:false, named:false,item:'empty',sent:null,final:null};
  }
  // 权重只取决于已看到的失手，界面和比较函数都不读随机结果。
  function strength(s, id) {
    if (!['press','pair'].includes(id)) return null;
    return (s.f.here ? (id==='pair' || s.role==='steady') : s.f.plaque) ? 3 : 2;
  }
  function odds(s,id) {
    const cut=strength(s,id);
    if (!cut) return null;
    return sum(s.weights.slice(0,cut))/sum(s.weights);
  }
  function nextWeights(s,cut) {
    const kept=s.weights.map((value,i)=>i<cut?0:value);
    const change=modes[s.mode][2], rest=sum(kept);
    if (!rest) throw Error('这里不可能失手。');
    return kept.map(value=>(2-change)*4*value+change*rest);
  }
  function willAsk(s,id) {
    if (s.phase!=='water' || s.left!==s.limit || id==='stop') return false;
    return id==='ask' || (s.f.here && (s.f.short || id==='press' || id==='split' || id==='draw'));
  }
  function options(s) {
    if (s.phase==='end') return [];
    if (s.phase==='paper') return s.item==='empty'?['home']:['shelf','north'];
    if (s.phase==='evening') {
      const result=[];
      if (s.sent==='shelf') result.push('show');
      if (s.named) result.push('name');
      if (s.f.keepsake!=='none') result.push('tag');
      return [...result,'wait'];
    }
    const ids=[], at=s.f;
    if (s.role==='mend') {
      if (s.divided || s.attempt) ids.push('patch');
      else if (s.mode==='known' && s.left>=2) ids.push('split');
    }
    if (odds(s,'press')>0) ids.push('press');
    if (at.here && at.plaque && odds(s,'pair')>0) ids.push('pair');
    if (s.role==='trace') ids.push('draw');
    if (at.keepsake==='copy') ids.push('delegate');
    if (s.left===s.limit) ids.push('ask');
    ids.push('stop');
    return ids;
  }
  function transition(s,id,success) {
    if (!options(s).includes(id)) throw Error('这里不能做「'+(actions[id]||'这一步')+'」。');
    if (s.phase==='paper') return {...s,sent:id,phase:'evening'};
    if (s.phase==='evening') return {...s,final:id,phase:'end'};
    const next={...s,named:s.named || willAsk(s,id)};
    if (id!=='stop') next.left--;
    if (id==='press' || id==='pair') {
      const p=odds(s,id);
      if (typeof success!=='boolean' || (p===1 && !success)) throw Error('拓印结果不可能。');
      next.attempt++;
      if (success) next.item='whole';
      else next.weights=nextWeights(s,strength(s,id));
    }
    if (id==='split') next.divided=true;
    if (id==='patch') next.item='seam';
    if (id==='draw' || id==='delegate') next.item='outline';
    if (next.item!=='empty' || !next.left || id==='stop') next.phase='paper';
    return next;
  }
  function step(s,id,seed) {
    const cut=strength(s,id);
    if (!cut) return transition(s,id);
    if (s.mode==='known') return transition(s,id,cut>=3);
    const value=marks(seed,s.mode)[s.attempt];
    if (value===undefined || !s.weights[value-1]) throw Error('随机序列与先前经过不符。');
    return transition(s,id,value<=cut);
  }
  // 在下次结果已知之后才分别选后续。当前动作必须先选，不能按随机结果挑做法。
  function plan(s, goal) {
    if (!Object.hasOwn(goals,goal)) throw Error('缺少比较目标。');
    const test=goals[goal][1];
    if (s.phase!=='water') return {best:Number(test(s)),ways:[],rows:[]};
    const rows=options(s).map(id=>{
      const p=odds(s,id);
      if (p===null) return {id,chance:plan(transition(s,id),goal).best};
      const win=plan(transition(s,id,true),goal).best;
      const lose=p<1 ? plan(transition(s,id,false),goal).best : 0;
      return {id,chance:p*win+(1-p)*lose};
    });
    const best=Math.max(...rows.map(x=>x.chance));
    return {best,ways:best===0?[]:rows.filter(x=>Math.abs(best-x.chance)<1e-10).map(x=>x.id),rows};
  }
  // 只在明示纸况且保证成功的情况下报告最短用时，不能把有机会当成一定能办到。
  function earliest(s,goal) {
    if (s.mode!=='known' || s.phase!=='water' || s.left!==s.limit) return null;
    for (let n=1;n<=s.limit;n++) {
      if (plan(initial(s.f,s.role,'known',n),goal).best===1) return n;
    }
    return null;
  }
  // 假设事先选定手艺。默认仅改变期限，也能分别传入两段真实可走的前情。
  // q 是假设的只有一回合的场次比例。每场开演后才按实际剩余时间选行动。
  function mix(f,mode,goal,q,long=f) {
    if (!f.here || !long.here || !Number.isFinite(q) || q<0 || q>1) throw Error('混合场次需要两位到场，且比例有效。');
    const result={};
    for (const role of ['steady','mend']) {
      const one=plan(initial(f,role,mode,1),goal).best;
      const two=plan(initial(long,role,mode,2),goal).best;
      result[role]={one,two,average:q*one+(1-q)*two};
    }
    const d1=result.steady.one-result.mend.one, d2=result.steady.two-result.mend.two;
    result.point=d1===d2?null:-d2/(d1-d2);
    const d=result.steady.average-result.mend.average;
    result.winner=Math.abs(d)<1e-10?'tie':d>0?'steady':'mend';
    return result;
  }
  function linked(pair,mode,goal,q) {
    const one=facts(previous(examples[pair.one].code));
    const two=facts(previous(examples[pair.two].code));
    if (one.limit!==1 || two.limit!==2) throw Error('前情里的时长有变。');
    return mix(one,mode,goal,q,two);
  }
  function caption(s,id) {
    const first=s.limit===s.left, here=s.f.here;
    const press=here ? '你' : '阿棠';
    switch (id) {
      case 'press': return (first && here) ? '让阿棠去问，我来拓' :
        press+(s.attempt?'再拓一张':'独自拓字');
      case 'pair': return '请阿棠一起按纸';
      case 'draw': return '自己勾下字样';
      case 'delegate': return here?'把炭条交给阿棠':'让阿棠描字';
      case 'split': return first?'让阿棠去问，我分两片揭纸':'顺着裂纹分两片揭纸';
      case 'patch': return s.divided?'把两片接在一起':'把上一张残纸接起来';
      case 'ask': return here?'先问名字，这回合不拓字':'阿棠先去问渡工';
      case 'stop': return s.divided?'不接了，只带名字回去':first?'什么都不做，直接走':s.attempt?'不再试了':'就带这句话回去';
      case 'show': return s.item==='outline'?'借勾本给她临一遍':s.item==='seam'?'把接缝抚平给她看':'展开整张原拓';
      default: return actions[id];
    }
  }
  function cost(s,id) {
    const at=s.f, first=s.limit===s.left;
    if (s.phase==='water') {
      if (id==='stop' && s.divided) return '放下这两片没接好的纸，带上陶九的名字。';
      if (id==='stop') return first?'不拓字，也不追问。当下就离开。':(s.named?'不动余下的纸。只把陶九的名字带回去。':'不再动余下的纸。今天也没问到名字。');
      const what={
        press: s.mode==='known'?'按住裂口，能完整揭下一张原拓。':at.here?'用自己的本事试一张。':at.plaque?'他在旧匾上练过，懂得怎样按纸。':'他没练过，先自己试一张。',
        pair: s.divided?'搁下这两片，另取新纸。阿棠能按住裂口，揭下整张。':s.role==='steady'?'你已经会按纸。这次多一双手，也不能更稳了。':'阿棠拓过旧匾，能帮你把翘边按住。',
        draw: '勾本留下字形，不能留住石纹。做完就收笔。',
        delegate: '他练过临字。能留字形，不能当原拓。',
        split: '顺着裂纹把纸分开揭下。还得再用一回合接成原拓。',
        patch: '两片合起来，石纹还在。纸上留一道接缝。',
        ask: '他追到船边，听老渡工把话讲完。'+(s.left>1?'问完还有时间回到石阶。':'潮水会盖过那个字。')
      }[id];
      if (!first || id==='ask') return what;
      const asker=willAsk(s,id) ?
        (['pair','delegate'].includes(id)?'有你的提醒，他不停手也能问到。':'阿棠来得及问到人名。') :
        '渡工开船前来不及问名。';
      return what+asker;
    }
    return {
      north:'托北驿下趟车捎给老人。柜上不留这张纸。',
      shelf:'压在柜台玻璃底下，让人看得到。北驿这回收不到字。',
      home:s.named?'阿棠想把听来的话说给你们听。':'阿棠回到柜前，手里没有纸。',
      show:'她会在册子里临一个「渡」，这一行不写人名。',
      name:'阿棠亲耳听见了答复。有纸没纸，都能替她念一遍。',
      tag:'这是另一笔字，仅供她临一个「棠」。',
      wait:'不忙着替她填上这一行。等下一回水落，让她亲眼看看。'
    }[id];
  }
  function moment(before,id,s) {
    if (before.phase==='paper') {
      if (id==='north') return '卷好的纸已经托出。北驿还没有回音。';
      if (id==='shelf') return '阿棠把纸铺平，用一块干净的玻璃压好。';
      return s.named?'阿棠进门就说出了那个名字。':'他把空纸筒靠在柜角。';
    }
    if (before.phase==='evening') return ending(s).line;
    let text='';
    if (before.limit===before.left) {
      if (s.named) {
        if (before.f.short && ['pair','delegate'].includes(id)) text='你提醒了一句，阿棠抬头就问：「当时帮忙挡风的人叫什么？」';
        text+='老渡工喊道「叫陶九！当时风太大，他帮我妈挡着风，她才刻完这个字。」';
      } else text='船开走了，没来得及问。';
    }
    if (id==='ask') return text;
    if (id==='split') return text+'你顺着裂纹慢慢揭开。现在左右手各捧着半个字。';
    if (id==='stop') return text+'阿棠把袖口放了下来。';
    if (id==='pair') text+='阿棠俯身，把掌根压在纸角上。';
    if (id==='delegate') text+='阿棠把工牌上的「棠」拿出来看了一眼，捏起炭条。';
    return text+{
      whole:'纸一揭，石头的细纹也跟着上来了。一个完整的「渡」。',
      seam:'你从纸边找出能合上的两道纹。接缝穿过三点水，字还是完整的。',
      outline:'炭条勾出最后一捺。远看像极了，近看少了石头的纹路。',
      empty:'刚揭了一角，纸就从三点水那里裂开了。'
    }[s.item];
  }
  function ending(s) {
    if (s.phase!=='end') throw Error('还没翻开最后那页。');
    return {
      show:{title:'她照着写了个「渡」',mark:'渡',line:({
        whole:'她数着纸上细细的石纹。「我还以为，这些小路也是字的一部分。」',
        seam:'她指着接缝问「这儿差点撕坏了吧？」说完，她连这条缝也画进了本子。',
        outline:'「我知道，这是照着画的。」她在一旁小小地写了个「摹」。'
      })[s.item]},
      name:{title:'第一页有了人名',mark:'陶九',line:'「九，是第九个的九吗？」阿棠点头。她把这两个字挤在一起，空出大半行，画了一阵风。'},
      tag:{title:'她记住了阿棠的名字',mark:'棠',line:s.f.keepsake==='copy'?
        '她把工牌翻来翻去。「两面都是你。那我学你写的这一面。」':'她挨着工牌一横一竖地写。写到木字底，阿棠才跟着笑了。'},
      wait:{title:'这一行先空着',mark:'',line:'她把空白的一页折了个角。「下次水落，我自己带纸来。」'}
    }[s.final];
  }
  function situation(f) {
    return [
      f.here?f.desk+'接了簿子，你陪阿棠去见老渡工。':'你留在柜前。接下来跟着阿棠，由你替他作决定。',
      f.queued?'昨夜柜子落了锁，脚夫今早回来领铺盖，堵住石阶。'+(f.here?'你们':'阿棠')+'绕了路。':'今早石阶畅通。',
      f.plaque?'旧匾还在，阿棠拓过上面的字，懂得按住纸边。':'修渡口时拆了旧匾，阿棠没练过怎么按住纸边。',
      f.keepsake==='copy'?'昨夜他照着拓样临过字，今天能留一份勾本。' :
        f.keepsake==='written'?'他带着老人题的「棠」，今天来给渡工看。':'他昨晚没赶上北车，今早来问下趟车的日子。',
      f.short?'你昨晚听完了故事，知道有人替她挡风。提醒一句，阿棠就能边做事边问名字。':
        (f.here?'':'你不在石阶，没法临场提点。')+'要问出名字，阿棠得在第一回合里放下手头的事，听渡工从头说。'
    ];
  }
  // 单局只传先前行程、排演条件和输入，不从外部直接装载结果或人物记忆。
  function run(cfg,path=[]) {
    if (!goodSeed(cfg.seed)) throw Error('随机序列应是三枚 1 至 4 和两枚 0 或 1。');
    const first=initial(facts(previous(cfg.code)),cfg.role,cfg.mode,cfg.limit);
    const states=[first], log=[];
    for (const id of path) {
      const prev=states.at(-1);
      const s=step(prev,id,cfg.seed);
      log.push({id,label:caption(prev,id),chance:prev.mode==='known'?null:odds(prev,id),text:moment(prev,id,s)});
      states.push(s);
    }
    return {states,log,s:states.at(-1)};
  }
  function encode(cfg,path) {
    run(cfg,path);
    return ['CGT1',cfg.code,cfg.role,cfg.mode,cfg.limit,cfg.seed,path.join(',')].join('/');
  }
  function restore(line) {
    if (typeof line!=='string' || line.length>720) throw Error('请用完整行程。');
    const fields=line.trim().split('/');
    if (fields.length!==7 || fields[0]!=='CGT1' || !/^[123]$/.test(fields[4])) throw Error('请粘贴 CGT1/ 开头的一行。');
    const [,code,role,mode,limit,seed,raw]=fields;
    const cfg={code,role,mode,limit:Number(limit),seed};
    const path=raw?raw.split(','):[];
    if (path.length>5 || !path.every(id=>Object.hasOwn(actions,id))) throw Error('有无法辨认的步骤。');
    run(cfg,path);
    return {cfg,path};
  }
  function manuscript(cfg,path) {
    const {s,log}=run(cfg,path);
    const info=situation(s.f);
    const lastNight=lamp.handoff(previous(cfg.code)).find(x=>x.startsWith('掌灯　'));
    const lines=['# 帮阿棠拓字 · 一局交接','暮松渡纸面提案。以下是这局的编剧记录，人物只知道自己听见和见过的事。',lastNight,...info,
      (s.limit!==s.f.limit?'开局原有'+s.f.limit+'回合。':'')+'本局按'+s.limit+'回合、'+modes[s.mode][0]+'演。'+(s.f.here?'玩家是'+(s.role==='none'?'外行。':roles[s.role][0]+'。'):'玩家没有到石阶。')+'浪声里只有阿棠能喊到船上。渡工第一回合结束就离开。'];
    log.forEach((r,i)=>lines.push((i+1)+' · '+r.label+'　'+r.text));
    const at=s.f.here?'你和阿棠都在石阶。':'玩家在柜上，石阶上发生什么，要等阿棠回来转述。';
    const told=s.f.here?'你和阿棠听过答复。':s.sent?'阿棠回柜后告诉了你。':'阿棠亲耳听见，你尚不知情。';
    lines.push('行程已到　'+({water:at+'还剩'+s.left+'回合。',paper:'已收手，还没回柜。',
      evening:'阿棠已经回到柜前，女孩等着写一行。',end:'女孩的册子里，'+(endingOrBlank(s))})[s.phase]);
    lines.push('人名　'+(s.named?told:s.phase==='water' && !path.length?'还没问。':'没问到。')+
      '　纸面　'+(s.phase==='water'?'尚无成品':items[s.item])+'。'+
      (s.sent==='north'?'已托出，不能认定老人已经收到。':s.sent==='shelf'?'还在柜上。':''));
    if (s.phase!=='end') {
      lines.push('接下来可选　'+options(s).map(id=>caption(s,id)).join('、')+'。');
      if (s.phase==='water') {
        const rules=options(s).map(id=>{
          const p=odds(s,id);
          const chance=p===null || s.mode==='known'?'':'（整张原拓 '+Number((p*100).toFixed(4))+'%）';
          return '- '+caption(s,id)+chance+'　'+cost(s,id);
        });
        const note=s.mode==='known'?modes.known[1]:'本步条件按已经见过的结果算，百分比最多保留四位小数。';
        lines.push(note+'\n\n'+rules.join('\n'));
      }
    }
    lines.push('## 复走','只把下一行粘到《帮阿棠拓字》的「换开局」里。行程包括前情、排演条件、随机序列和动作。可复演，不能证明有人试玩。',encode(cfg,path));
    return lines.join('\n\n')+'\n';
  }
  function endingOrBlank(s) {
    return s.phase==='end' ? (ending(s).mark?'留下「'+ending(s).mark+'」。':'这一行空着。') : '';
  }
  const api={roles,modes,items,actions,goals,examples,pairs,linked,previous,priorStep,facts,marks,initial,odds,options,
    willAsk,strength,transition,step,plan,earliest,mix,caption,cost,moment,ending,situation,run,encode,restore,manuscript};
  if (typeof module!=='undefined' && module.exports) module.exports=api;
  else root.Tide=api;
})(globalThis,typeof module!=='undefined' && module.exports?require('../return/story.js'):globalThis.Lamp);
