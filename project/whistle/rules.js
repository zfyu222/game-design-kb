/* 换岗之前 · 仅供纸面推演。正文与规则都以此文件为准。 */
(function (root) {
  'use strict';
  const start = () => ({
    lin: false, he: false, word: 'none', whistle: 'lost',
    first: 'none', runner: 'here', heard: false, closed: false
  });
  const sent = s => ['hand', 'flag'].includes(s.runner);
  const sounded = s => s.whistle === 'back';
  const available = s => !sounded(s) && s.runner === 'here';
  const canAnswer = s => s.lin && s.word === 'none' && s.whistle === 'lost' && !sent(s);
  const fire = '营火', shed = '驿棚', forest = '林缘';
  const actions = {
    lin: {
      at: fire, title: '听听林岚的请求', hint: '只问情况，不会自动许诺。',
      allow: s => !s.lin,
      scene: s => '林岚攥着一截断绳。「铜哨落在西北林缘了。我得看着火。'
        + (s.runner === 'north' ? '北行牌已翻，禾青走了。' : '要是找不着，还能请禾青跑一趟。')
        + '暮钟前，能把哨送回来吗？」'
    },
    he: {
      at: shed, title: '问禾青要往哪儿去', hint: '她在等最后一趟北车。',
      allow: s => !s.he,
      scene: s => sounded(s)
        ? '禾青把家书装进油纸封。「刚听见回哨了。我可以安心去赶北车啦。」'
        : '禾青把家书在膝头抹平。「我爹一直问我在这里好不好。要是山里等急了，我也能替你们去。可我这一走，信就得再等七天。」'
    },
    vow: {
      at: fire, title: '「暮钟前，我亲手把哨交给你。」', hint: '许下承诺。她会记住这句话。',
      allow: canAnswer,
      scene: () => '「好，那我给你留盏灯。」林岚往灯盏里添了点油。'
    },
    decline: {
      at: fire, title: '「这件事我不能应你。」', hint: '明确回绝，仍可以自愿帮忙。',
      allow: canAnswer,
      scene: () => '「我明白。天黑以前，路也不好走了。」她把灯芯拨低了一点。'
    },
    stamp: {
      at: fire, title: '请林岚先在跑单上盖印', hint: '只取印。要出发，还得把单交给禾青。',
      allow: s => s.lin && available(s) && s.first === 'none',
      scene: () => '林岚在空白跑单上盖了印。「拿去给禾青看。她若肯走，就带着这张单上山。」'
    },
    sign: {
      at: shed, title: '请禾青先在跑单上画押', hint: '她先留下等旗。你可以把单带去营火。',
      allow: s => s.he && available(s) && s.first === 'none',
      scene: () => '「这半边我签了。对岸一起黄旗，我就上山。没见旗我可得走北边。」禾青又看了一眼信封。'
    },
    hand: {
      at: shed, title: '出示林岚的印，请禾青带单上山', hint: '立即出发。她的家书要迟七天。',
      allow: s => s.he && available(s) && s.first === 'lin',
      scene: () => '禾青接过盖印的跑单，补上自己的名字。「那就让爹再惦记我七天吧。」她把信收进怀里，翻出「上山」牌，向谷里跑去。'
    },
    flag: {
      at: fire, title: '出示禾青的画押，请林岚升旗', hint: '禾青见旗即走。她的家书要迟七天。',
      allow: s => s.lin && available(s) && s.first === 'he',
      scene: () => '林岚看过画押，补印存单，在火旁升起黄旗。对岸翻出「上山」牌。禾青连信也没来得及往包里放。'
    },
    north: {
      at: shed, title: '「先去寄信吧，别让你爹等了。」', hint: '让她立即去北车。不能再请她代跑。',
      allow: s => s.he && s.runner === 'here',
      scene: () => '禾青把「北行」牌翻向营火。「我写我在这里交到了朋友。没骗他。」她护着信一路跑远。'
    },
    find: {
      at: forest, title: '去西北林缘找回铜哨', hint: '走这趟会错过南渡。拿到还得亲手交回。',
      allow: s => s.lin && s.whistle === 'lost',
      scene: () => '松针下，哨口还沾着露水。你回到营地时，南渡的船灯已经漂过了河湾。没人看见你拾哨。'
    },
    give: {
      at: fire, title: '把铜哨交到林岚手里', hint: '她立即吹哨。已经出发的人追不回来。',
      allow: s => s.lin && s.whistle === 'held',
      scene: s => (s.word === 'vow' ? '「你说到做到了。」' : s.word === 'decline'
        ? '「你没应我，还是给我送回来了。」' : '「就是它！」')
        + '林岚吹响铜哨。山谷那头回了两声。' + (sent(s) ? '她朝山道望了望。「禾青已经走远了。」' : '')
    },
    dusk: {
      at: '暮钟', title: '让暮钟响起', hint: '按现在的安排收场。禾青若还在等，就去赶北车。',
      allow: () => true,
      scene: s => (s.runner === 'here' ? '禾青翻出「北行」牌，赶上了北车。' : '')
        + (sounded(s) ? '谷里回过哨。巡夜人卸下行囊，轮到他们歇着了。'
        : sent(s) ? '禾青把换岗口信带到了。没有哨声，山谷里的灯也交了班。'
        : '哨声和口信都没到。山谷里添了一捆柴，巡夜人要多守到天亮。')
    }
  };
  const can = (s, id) => !s.closed && Object.hasOwn(actions, id) && actions[id].allow(s);
  function step(s, id) {
    if (!can(s, id)) return s;
    const next = {...s};
    switch (id) {
      case 'lin': case 'he': next[id] = true; break;
      case 'vow': case 'decline': next.word = id; break;
      case 'stamp': next.first = 'lin'; break;
      case 'sign': next.first = 'he'; break;
      case 'hand': case 'flag': case 'north': next.runner = id; break;
      case 'find': next.whistle = 'held'; break;
      case 'give':
        next.whistle = 'back';
        next.heard = s.runner === 'here';
        break;
      case 'dusk':
        next.closed = true;
        if (s.runner === 'here') next.runner = 'north';
        break;
    }
    return next;
  }
  function replay(ids) {
    let state = start();
    const events = [];
    for (const id of ids) {
      if (!can(state, id)) throw Error('这里不能执行 ' + id);
      const a = actions[id];
      events.push({id, at: a.at, title: a.title, scene: a.scene(state)});
      state = step(state, id);
    }
    return {state, events};
  }
  // 这里刻意只给角色自己能获得的事实，玩家持哨、另一人的私下签字都不自动传播。
  function linView(s) {
    const learned = [];
    if (s.lin) learned.push({none: '你听了请求，没表态', vow: '你答应按时亲手交还', decline: '你当面回绝了'}[s.word]);
    if (s.first === 'lin') learned.push('她曾在空跑单上盖印');
    if (s.runner === 'flag') learned.push('你带来禾青的画押，她盖印升旗');
    if (sent(s)) learned.push('看见「上山」牌');
    if (s.runner === 'north') learned.push('看见「北行」牌');
    if (sounded(s)) learned.push('你交了哨，她听见山谷回应');
    else if (s.closed) learned.push('到钟响也没收到铜哨');
    return learned.join('。') || '她在等铜哨。你还没和她说过话。';
  }
  function heView(s) {
    const learned = [];
    if (s.he) learned.push('你们当面谈过');
    if (s.first === 'he') learned.push('她已在跑单上画押');
    if (s.runner === 'hand') learned.push('你拿来有印的单，她签字上山');
    if (s.runner === 'flag') learned.push('看见林岚的黄旗，依约上山');
    if (s.heard) learned.push('在驿棚听见哨声，没看见谁交的');
    if (s.runner === 'north') learned.push(s.heard ? '随后动身去赶北车' : '她已动身去赶北车');
    return learned.join('。') || '她想赶北车。你还没和她说过话。';
  }
  function reply(s) {
    if (!s.lin) return '你和林岚没说过话。';
    if (sounded(s)) return {vow:'「你守了约。」',decline:'「你没答应，却把哨送回来了。」',none:'「多亏你把哨送回来。」'}[s.word];
    if (s.word === 'vow') return s.closed ? '「你说过暮钟前送回来。我到现在还没收到。」' : '「我记得你的话。灯还亮着。」';
    if (s.word === 'decline') return '「你说了不能应我。我记得。」';
    return '「我只是问过你。你没应过我。」';
  }
  // 只重问，不推进时间或自动递交。林岚凭当面答复、去向牌和她亲手收下的哨作答。
  function askAgain(s, who) {
    if (s.closed) return '';
    if (who === '林岚' && s.lin) {
      if (sounded(s)) return reply(s);
      const patrol = sent(s) ? '「上山牌翻了。禾青已经去传话了。」'
        : s.runner === 'north' ? '「对岸挂了北行牌，靠不上驿脚了。」'
        : s.first === 'lin' ? '「印我盖好了。还得看禾青的意思。」' : '';
      return patrol + reply(s);
    }
    if (who === '禾青' && s.he && s.runner === 'here') {
      if (s.heard) return '「刚才那两声我听得真切。谁把哨找回来的？」';
      if (s.first === 'he') return '「我那一笔早写好了。旗呢？我得看见黄旗才动身。」';
      return '「我在等北车。你要找我捎口信，暮钟前都来得及。」';
    }
    return '';
  }
  function ledger(s) {
    return [
      ['换岗', sounded(s) ? (sent(s) ? '哨声已到，另有人传话' : '铜哨换岗') : sent(s)
        ? (s.closed ? '口信换岗' : '口信在路上') : (s.closed ? '巡夜人多守一夜' : '还没人传讯')],
      ['家书', sent(s) ? '迟七天' : s.runner === 'north' ? '赶上北车' : '还可赶北车'],
      ['南渡', s.whistle === 'lost' ? (s.closed ? '保住了搭船机会' : '还来得及') : '今夜错过渡船'],
      ['铜哨', ({lost:s.lin ? '还在林缘' : '下落待问', held:'你收在身上', back:'林岚已收回'})[s.whistle]],
      ['答复', ({vow:'答应亲手交还',decline:'当面回绝',none:s.lin ? '听过，未表态' : '未交谈'})[s.word]],
      ['跑单', s.runner === 'hand' ? '先盖印，禾青接单上山' : s.runner === 'flag' ? '先画押，见旗上山'
        : (s.first === 'lin' ? '只有林岚的印' : s.first === 'he' ? '只有禾青的画押' : '尚未签')
          + (!available(s) || s.closed ? '，已停用' : '')]
    ];
  }
  const examples = [
    {title:'她知道你去过吗', notes:'两次都许了诺。第二次去过林缘，却没有交哨。林岚的话该变吗？', paths:[['lin','vow','dusk'],['lin','vow','find','dusk']]},
    {title:'谁先签这张单',notes:'同一人去传话。她第一回接过跑单，第二回凭什么离开驿棚？',paths:[['lin','he','stamp','hand','dusk'],['lin','he','sign','flag','dusk']]},
    {title:'人出发了还能追回吗', notes:'两次都把哨交回。让禾青先跑的那一次，家书还能赶上北车吗？',paths:[['lin','stamp','he','hand','find','give','dusk'],['lin','stamp','he','find','give','dusk']]},
    {title:'答应过和送到了',notes:'都带回了哨。守约和回绝后改变心意，林岚怎么说？',paths:[['lin','vow','find','give','dusk'],['lin','decline','find','give','dusk']]},
    {title:'过期的画押',notes:'都是禾青先画押。她若已经去赶北车，能否再凭画押叫她上山？',paths:[['he','sign','north','lin','dusk'],['he','sign','lin','flag','dusk']]},
    {title:'她走时听见哨声了吗',notes:'只交换交哨和劝她北行的次序。六项记录都一样，两次禾青都能说自己听过哨声吗？',paths:[['lin','he','find','give','north','dusk'],['lin','he','find','north','give','dusk']]}
  ];
  const api = {start, actions, can, step, replay, linView, heView, reply, askAgain, ledger, examples, sent, sounded};
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.CampStudy = api;
})(globalThis);
