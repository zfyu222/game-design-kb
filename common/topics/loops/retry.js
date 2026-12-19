// 拍号从 1 起，输入的同拍只起手。收招期间不保存指令。
function guard(ready,press,hit=8){
  const accepted=press>=ready;
  const active=accepted?[press+1,press+2]:[];
  const result=hit<ready+1?"noTime":!accepted?"busy":active.includes(hit)?"block":hit>press+2?"early":"late";
  return {active,result};
}
// 两种假设始终固定。第一次黑方没有排除任何一个。
function testPass(white,round,goal){
  return goal==="cross"?white&&round:white!==round;
}
if(typeof module!=="undefined") module.exports={guard,testPass};
if(typeof document!=="undefined"){
  const el=id=>document.getElementById(id);
  const checked=name=>document.querySelector('input[name="'+name+'"]:checked').value;
  const notes={
    noTime:"最早第八拍才能动手，已经晚了。试试把上一拳收早些。",
    busy:"游戏收到了按键，但这一拳还没收回来。等站稳再挡。",
    block:"挡住了。看看把按键挪一拍，结果会不会变。",
    early:"手放下了，刀才到。下一次晚点按。",
    late:"刀到时手还没架好。下一次早点按。"
  };
  function update(){
    const ready=Number(checked("ready"));
    const press=Number(el("press").value);
    const {active,result}=guard(ready,press);
    el("pressLabel").textContent="第 "+press+" 拍按下";
    el("press").setAttribute("aria-valuetext",el("pressLabel").textContent);
    el("verdict").textContent=result==="block"?"挡住了":"没挡住";
    // 展示没有被打断时的动作安排，第八拍之后的格子只是假设。
    const ticks=Array.from({length:10},(_,i)=>i+1);
    const row=(name,fn)=>"<tr><th scope='row'>"+name+"</th>"+ticks.map(t=>
      '<td class="'+(t===8?"hit ":t>8?"later ":"")+(active.includes(t)&&name==="动作"?"active":"")+'">'+fn(t)+'</td>').join("")+"</tr>";
    el("strip").innerHTML=row("拍子",t=>t)+row("按键",t=>t===press?"按":"")+
      row("动作",t=>t<ready?"拳":active.includes(t)?"挡":t===press?"抬":"·")+
      row("竹刀",t=>t===8?"落":"");
    el("reason").textContent=notes[result];
  }
  function clearTrial(){
    el("report").textContent="黑方牌验过了，门没开。你还可以试一次。";
    el("worlds").hidden=true;
    document.querySelectorAll("#tokens button").forEach(b=>b.setAttribute("aria-pressed","false"));
  }
  function choose(btn){
    const cross=checked("goal")==="cross";
    const white=btn.dataset.color==="white", round=btn.dataset.shape==="round";
    const good=testPass(white,round,checked("goal"));
    document.querySelectorAll("#tokens button").forEach(b=>b.setAttribute("aria-pressed",String(b===btn)));
    el("report").textContent=btn.textContent+"。"+(cross?
      good?"两种规矩都能过。你能说出门认什么吗？":
      white||round?"能不能过取决于门认什么。你需要保证送到。":"两种规矩都过不去。":
      good?"能查清。就算门没开，也能知道它认什么。":
      "两种规矩的结果一样，没法分清。");
    el("ifWhite").textContent=white?"开门":"不开";
    el("ifRound").textContent=round?"开门":"不开";
    el("worlds").hidden=false;
  }
  el("practice").addEventListener("input",update);
  el("goals").addEventListener("change",clearTrial);
  el("tokens").addEventListener("click",event=>{
    const b=event.target.closest("button");
    if(b)choose(b);
  });
  el("clear").addEventListener("click",clearTrial);
  update();clearTrial();
}
