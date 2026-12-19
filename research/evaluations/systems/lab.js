'use strict';
const $=s=>document.querySelector(s);
const {steps,legal,state,route,odds}=Testbed;
function page(grid){
 $('#walk').hidden=!grid; $('#press').hidden=grid;
 $('#grid').setAttribute('aria-pressed',grid);$('#stamp').setAttribute('aria-pressed',!grid);
}
$('#grid').onclick=()=>page(true);$('#stamp').onclick=()=>page(false);
let mode=2,path='',used=false;
function doStep(k){
 const {at}=state(path);
 if(!legal(at,k)||path.length>=limit())return;
 path+=k;draw();
}
function limit(){return mode===1?10:8}
function draw(){
 const {at,mask}=state(path),left=limit()-path.length,done=at===9||left===0;
 const undo=mode===2&&path.length>0&&!used&&!done;
 $('#budget').textContent='剩 '+left+' 步　　'+(mask&1?'✓ 蓝':'○ 蓝')+'　'+(mask&2?'✓ 橙':'○ 橙');
 $('#trace').textContent=path?'已走　'+path:'你在起点。粗边框里的格子现在能走。';
 $('#undo').disabled=!undo;$('#undo').textContent=mode!==2?'本版不能撤销':used?'撤销已用':'撤销一步';
 Array.from($('#modes').children).forEach((b,i)=>b.setAttribute('aria-pressed',i===mode));
 const area=$('#board');area.replaceChildren();
 for(let z=0;z<15;z++){
  const k=Object.keys(steps).find(key=>at+steps[key]===z&&legal(at,key));
  const b=document.createElement('button');b.disabled=!k||done;
  let color=z===1&&!(mask&1)?'blue':z===13&&!(mask&2)?'orange':'';
  b.textContent=z===at?'你':z===5?'起':z===9?'终':color==='blue'?'蓝':color?'橙':'';
  b.className=z===at?'here':z===7?'block':color;
  b.setAttribute('aria-label',(k?'向'+k+'，':'')+(b.textContent||(z===7?'黑格':'空格'))+'，第'+(1+Math.floor(z/5))+'行第'+(1+z%5)+'列');
  b.onclick=()=>doStep(k);area.append(b);
 }
 $('#out').textContent=at===9?(mask===3?'两色都拿到了，过关！':'已经到终点，少了颜色。本局结束，不能撤销。'):left===0?'步数用尽。试试早点转弯。':undo?'现在能撤销最后一步「'+path.at(-1)+'」，恢复到剩 '+(left+1)+' 步。':'先拿两色，再进终点。';
 const next=route(path,limit(),undo);
 $('#answer').textContent=!$('#hint').checked||done?'':next===null?'从这里已经来不及了。':'可以这样走　'+next.replace('撤','先撤销，再走 ');
}
Array.from($('#modes').children).forEach((b,i)=>b.onclick=()=>{mode=i;restart()});
function restart(text=''){path=text;used=false;draw()}
$('#load').onclick=()=>restart('右上右右右');$('#reset').onclick=()=>restart();
$('#undo').onclick=()=>{if($('#undo').disabled)return;used=true;path=path.slice(0,-1);draw()};
$('#hint').onchange=draw;
document.addEventListener('keydown',e=>{
 if($('#walk').hidden||e.altKey||e.ctrlKey||e.metaKey||e.repeat)return;
 const key={ArrowUp:'上',ArrowDown:'下',ArrowLeft:'左',ArrowRight:'右'}[e.key];
 if(key){e.preventDefault();doStep(key)}
});
const pct=x=>Number((x*100).toFixed(5))+'%';
const choose=pair=>Math.abs(pair[0]-pair[1])<1e-9?'两种一样':pair[0]>pair[1]?'绿章':'金章';
function calc(){
 const q=Number($('#slider').value)/100;$('#rate').textContent=pct(q);
 $('#rates').replaceChildren();
 const best=['甲','乙'].map((perk,i)=>{
  const a=odds(q,perk),value=Math.max(...a);
  const row=document.createElement('div');row.className='result';row.innerHTML='<b>'+perk+' · 先用'+choose(a)+'</b><b>'+pct(value)+'</b>';
  const bar=document.createElement('div');bar.className=i?'bar alt':'bar';
  const mark=document.createElement('i');mark.style.width=value*100+'%';bar.append(mark);$('#rates').append(row,bar);
  return value;
 });
 const diff=best[0]-best[1];
 $('#compare').textContent=Math.abs(diff)<1e-9?'两种加成过关率相同。':(diff>0?'甲':'乙')+'高出 '+Number((100*Math.abs(diff)).toFixed(5))+' 个百分点。';
 const describe=(a)=>'接着选'+choose(a)+'。下一次选绿的过关率是 '+pct(a[0])+'，选金是 '+pct(a[1])+'。';
 $('#green').textContent='假如第一下盖绿失败，还剩两次。'+describe(odds(q,'甲',2,2,true));
 $('#gold').textContent='假如第一下盖金失败，退回后还剩三次。'+describe(odds(q,'乙',3,2,false));
 $('#once').textContent='只想第一下就过？两种加成都能先选金，成功率都是 '+pct(q)+'。乙把失败的成本降了，没让第一下更容易成功。';
}
$('#slider').oninput=calc;
Array.from($('#presets').children).forEach(b=>b.onclick=()=>{$('#slider').value=parseInt(b.textContent,10);calc()});
page(true);draw();calc();
