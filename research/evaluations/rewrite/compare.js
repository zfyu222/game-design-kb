'use strict';
const $=s=>document.querySelector(s);
const t=[1,0,2], s=[0,1,2,0];
let scene='table';
function option(label,values,state,k){
 const group=document.createElement('div');group.className='row';group.setAttribute('role','group');group.setAttribute('aria-label',label);
 const b=document.createElement('b');b.textContent=label;group.append(b);
 values.forEach((v,i)=>{
  const btn=document.createElement('button');btn.textContent=v;btn.setAttribute('aria-pressed',String(state[k]===i));
  btn.onclick=()=>{state[k]=i;draw();$('#opts').children[k].querySelectorAll('button')[i].focus({preventScroll:true})};
  group.append(btn);
 });$('#opts').append(group);
}
function card([tag,title,rule],body,result,ok){
 const block=document.createElement('article');
 block.innerHTML='<small>'+tag+'</small><h3>'+title+'</h3><p>'+rule+'</p><p class="out">'+body+'</p><p class="'+(ok?'yes':'no')+'">'+result+'</p>';
 $('#results').append(block);
}
function dinner(){
 const {meals,goals,travel,versions}=Rewrite;
 $('#title').textContent='分了饺子，还能把铺盖带走吗？';
 $('#intro').textContent='雨下了三天，没柴了。老杜肯让你烧他的擀面板，条件是那一小锅饺子都给他。要是答应以后又分给大家，明早过沟他就不借盆了。';
 option('昨晚',meals,t,0);option('我想',goals,t,1);
 option('另一种改法',['搭桥要留桌','桥头缺块板','搭上一床被子'],t,2);
 const [m,g,k]=t;
 $('#explain').textContent=['老杜把盆递给你。桌子还在，擀面板烧了。','老杜抱紧了盆。桌子还在，擀面板烧了。','大家最后蹲着吃完了。没有桌子，老杜愿意借盆。','饭桌、擀面板和面盆都能用。'][m];
 for (const v of ['O','A',['B','E','F'][k]]){
  const r=travel(v,m), ok=r.goals[g];
  const reason=ok===null?'未交代能否带桌':ok?'做得到':'这次办不到';
  card(versions[v],r.routes.join('。')+'。',reason,ok===true);
 }
 $('#note').innerHTML='<strong>换一步看结果　</strong>'+[
 '只换守约和分食。原稿里，只要还留着桌子，老杜拒借也不影响带走全部铺盖。空车版里，没有盆就得在自己的被子和老杜那床旧被子之间选。','想保车又保全部铺盖，试试吃饼和分食。若搭桥无论如何都得赔一床被子，守约也保不住两个目标。','把另一种改法切到「搭桥要留桌」。想让大家明天还有桌子围着吃，借到盆才有机会。其他版本没说能否另外运桌，不能靠猜补上。'][g];
 $('#limits').textContent='每栏列的是可选办法。肩扛一人一卷，仍要丢下一部分。空车版允许先过车再运铺盖。B、D 搬桌方法不同，只比较最终带走什么。「做得到」表示至少有一种走法能达成所选目标。';
}
function stage(){
 const {back,scripts,pay}=Rewrite;
 $('#title').textContent='小满不想上台，还能拿到署名吗？';
 $('#intro').textContent='你替小满唱了她写的歌，节目单只有你的名字。小满想留一张写着她名字的存根。管账的林岚只看得到台上，听不见后台。过了今晚，钱就领不成了。';
 option('后台',back,s,0);option('台上',['只鞠躬','说是小满写的'],s,1);
 option('散场',['不等发钱就走','只领自己的钱','尽量替她办妥'],s,2);
 option('另一种改法',['单独开署名存根','签字担保','必须公开报名字'],s,3);
 const [a,b,c,k]=s;
 $('#explain').textContent=(b?'台下知道作者是小满。':'台下没听见作者的名字。')+(c?'你先拿到演唱费。':'你提前离开，两份钱都没拿。');
 for(const v of ['O','A',['C','B','E'][k]]){
  const r=pay(v,a,!!b,c);
  let info=!r.fee?'没去领钱。':r.slip?'私下把条子交给林岚。':r.sign?'在节目单背面签字。':r.paid?'林岚直接递来小满的信封。':'创作费留在钱箱里。';
  if(r.unexplained) info+=b?'她没听过代领的约定。':'她连作者的名字都没听见。';
  if(r.refused) info+='没在台上报名字，她把条子退回来。';
  if(r.invented) info+='你声称受托，其实并没说定。';
  card(scripts[v],info,r.paid?'拿到创作费和署名存根':r.proof?'拿到署名存根，注明未领款':'没拿到小满的存根',r.proof);
 }
 $('#note').innerHTML='<strong>换一步看结果　</strong>'+[
 '不去后台，台上报出小满的名字，散场尽量替她办妥。此时这三栏里只有单独开存根的版本能带回署名证明。','试试没去后台就签字。这版允许你撒谎。小满没托你，林岚相信的是你当面说的话。','试试答应后只鞠躬，散场交条。强制报名字的版本让林岚有了拒绝的理由，小满却再也不能私下拿到署名证明了。'][k];
 $('#limits').textContent='「尽量替她办妥」表示有条就递，有未领款存根就取，允许签字就签。原稿只要去领演唱费就会自动结算。每次只演示一次散场，重选会重走这一局。';
}
function draw(){
 $('#opts').replaceChildren();$('#results').replaceChildren();
 for(const name of ['table','stage']) $('#'+name).setAttribute('aria-pressed',String(name===scene));
 if(scene==='table')dinner();else stage();
}
for(const name of ['table','stage'])$('#'+name).onclick=()=>{scene=name;draw()};
draw();
