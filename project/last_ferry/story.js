'use strict';
// 每个选择只改变本次经历。页面和自动排演使用同一组动作。
function first(edition='B'){
  return {edition,scene:'tea',cart:null,departure:null,board:null,ticket:false,asked:false}
}
function view(s){
  const loan=s.cart==='lend', aboard=s.departure==='wait', hand=s.departure==='pass';
  const page=(chapter,speaker,lines,actions)=>({chapter,speaker,lines,actions});
  const act=(id,text,scene,extra={})=>({id,text,changes:{scene,...extra}});
  const question=act('ask','问阿芦，真不等你爹？','answer',{asked:true});
  const ticket=act('ticket','接过他的船票看看','stub',{ticket:true});
  const away=act('cut','松开缆绳','sail',{departure:'cut'});
  const wait=act('wait','握住绳，等他上船','sail',{departure:'wait'});
  const keep=act('help','和陶伯一人抬一头','finish',{board:'help'});
  const wheel=act('cart','把门板放上平板车','finish',{board:'cart'});
  const copy=act('copy','拿纸和炭，拓下刻痕','finish',{board:'copy'});
  const leave=act('leave','把门板留给拆亭的人','finish',{board:'leave'});
  switch(s.scene){
    case 'tea':return page('傍晚 · 候船亭','茶摊婶子',[
      '明早新桥通车，渡船今晚跑完最后一趟就调去下游。婶子把茶碗摞进了筐，炉子还蹲在地上。',
      '“平板车能借我一晚吗？赶在拆亭前把炉子推走，今夜桥头就有热茶。”',
      '你也想留车。门板上刻着镇上几代孩子的身高。发船后就拆亭，整块运走得有车，或者再找一个人。纸和炭倒是现成的。'
    ],[act('lend','借她运炉子','call',{cart:'lend'}),act('save','留下车，等会儿搬门板','call',{cart:'save'})]);
    case 'call':return page('日落 · 缆桩边','船长阿芦',[
      '林岚找回了铜哨。山谷那头会回两声，头一声收票，第二声离岸。阿芦第一次当船长，你答应替她准点松缆。',
      '“白天试船，我喊开船，大伙儿全看我爹。他点了个头，船才动。今晚第二声就松，谁来也一样。”',
      '她把缆绳递给你，又冲伙计喊了一嗓子。“靠窗那个位子给我爹留着！”'
    ],[act('listen','接住绳，听第一声','arrival')]);
    case 'arrival':{
      const options=s.edition==='A'?
        [act('cut','“我答应阿芦准点走。”','sail',{departure:'cut'}),act('wait','“我给你留着船。”','sail',{departure:'wait'})]:
        [...(!s.ticket?[ticket]:[]),...(!s.asked?[question]:[]),...(s.edition==='C'?[act('offer','问陶伯愿不愿替你松缆','offer')]:[]),act('next','看着跳板，等第二声','signal')];
      return page('第一声 · 收票','老船长陶伯',[
        '陶伯跑丢了一只鞋。他没回头捡，扶着你脚边的缆桩，把船票举到你眼前。',
        '“我在船头站了三十年，还没坐过我闺女开的船。最后一张票。能等我上去吗？”',
        '他还得上几级台阶才能踏上跳板，准点走就赶不上了。伙计们都要随船走，岸上能帮你抬门板的只剩他。'
      ],options)
    }
    case 'stub':return page('第一声 · 收票','一张全票',[
      '票根背面有行小字，墨都蹭花了。“靠窗，别坐船头。”',
      '陶伯笑了。“她写的。我说我认得座儿，她说我每回上船都站错地方。”'
    ],[act('return','把船票还给他','arrival')]);
    case 'answer':return page('第一声 · 收票','船长阿芦',[
      '“我想得很。还把窗子擦了两遍。”',
      '她低头看你手里的绳。“可我喊开船，就得算数啊。”'
    ],[act('return','回到缆桩旁','arrival')]);
    case 'offer':return page('第一声 · 缆桩边','老船长陶伯',[
      '“我伸手就够得着绳。可要我来松，第二声我准撒手，自己就坐不成了。”',
      '伙计又开始望着他的手。递出去，就由陶伯做主。'
    ],[act('pass','把绳头递给陶伯','sail',{departure:'pass'}),act('return','我自己来','arrival')]);
    case 'signal':return page('第二声 · 离岸','船长阿芦',[
      '哨声穿过河面。陶伯还差两步才到跳板。伙计们把竹篙抵在岸边。',
      '“松！”',
      '缆绳绷紧了。现在松手，陶伯就留在岸上。等他上船，阿芦这声号令就得落空。'
    ],[away,wait]);
    case 'sail':{
      const lines=aboard?[
        '你一直攥着绳，直到陶伯坐进窗边。伙计习惯地回头看他。',
        '陶伯把帽子往脸上一扣。阿芦又喊了一声“松”。这回谁也看不见他点头。你松了手。',
        '船开了。靠窗那顶帽子下，伸出一只手，悄悄擦着雾蒙蒙的玻璃。'
      ]:hand?[
        '第二声响，阿芦喊“松”。陶伯摊开了手。伙计们看着那只手，一齐撑了篙。',
        '他和你并排站着。“你听，嗓门是不是比我大？”'
      ]:[
        '阿芦一喊，你手里的绳就滑进水里。伙计们直接撑了篙。这回没人回头找陶伯。',
        '陶伯在你身边站定。船已经离岸两丈远了，他才轻轻点了一下头。'
      ];
      if(s.edition==='A') lines.unshift('第二声响了。你照着刚才给的准话办。');
      return page('离岸 · 最后一班','旧渡口',lines,[act('turn','转身去拆亭','board')])
    }
    case 'board':return page('入夜 · 候船亭','门板背面',[
      '最高那道刻痕旁写着“小芦，十七岁”。底下挤着一行更小的字，“爹，这回我没踮脚。”',
      loan?'平板车已经去了桥头。':'平板车还在你手边。',
      aboard?'陶伯随船去了下游。一个人抬不动门板。':'陶伯把船票夹进衣袋，卷起了袖子。“你抬轻的那头。”'
    ],[...(!aboard?[keep]:[]),...(!loan?[wheel]:[]),copy,leave]);
    case 'finish':return page('夜深 · 新桥头','晚风里的旧渡口',[
      ({help:'陶伯一路倒着走，舍不得把刻痕翻到底下。路上他给你认出了十来个小名。',
        cart:'两只车轮一高一低，门板颠到桥头。你把它靠在新桥的第一根柱子边。',
        copy:'纸揭下来，歪歪扭扭的字都在。你把它卷进怀里。拆下的木板随工料运走了。',
        leave:'你没动那扇门。拆亭的木匠卸下门轴，把它和别的木板一起装了车。'})[s.board],
      loan?'桥头新茶摊已经开张。婶子给赶夜路的人挨个续水。':'桥头没有热茶。婶子说明早雇车来搬，今晚就不开张了。',
      aboard?'石阶下还躺着一只鞋。鞋尖朝着下游。':hand?'陶伯的船票完完整整。他把松过缆的那只手给你看，掌心还压着绳印。':'陶伯总算想起了丢在石阶上的那只鞋。'
    ],[]);
    default:throw Error('未知场景')
  }
}
function choose(s,id){
  const a=view(s).actions.find(x=>x.id===id);
  if(!a) throw Error('当前没有这个动作 '+id);
  return {...s,...a.changes}
}
if(typeof module!=='undefined')module.exports={first,view,choose};
