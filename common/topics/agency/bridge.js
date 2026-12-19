// 援手总在体力够时执行。比较时先保住师弟，再比较是否受伤。
const moves = [
  {id:"block", name:"硬挡", cost:0, hurt:true},
  {id:"dodge", name:"闪开", cost:1, hurt:false},
  {id:"turn", name:"卸力", cost:0, hurt:false}
];
function resolveMove(id, energy, cracked) {
  const move = moves.find(m=>m.id===id);
  const left = energy - move.cost;
  const safe = !cracked || left>=2;
  return {left,safe,hurt:move.hurt};
}
function bestMoves(energy, cracked, learned) {
  const outcomes = moves.slice(0, learned?3:2).map(({id})=>{
    const {safe,hurt} = resolveMove(id,energy,cracked);
    return {id,score:Number(safe)*2+Number(!hurt)};
  });
  const best = Math.max(...outcomes.map(o=>o.score));
  return outcomes.filter(o=>o.score===best).map(o=>o.id);
}
if(typeof module!=="undefined") module.exports={moves,resolveMove,bestMoves};
if(typeof document!=="undefined"){
  const get = id=>document.getElementById(id);
  const settings = get("settings");
  const choices = get("choices");
  function read(){
    return {energy:Number(settings.elements.energy.value),
      cracked:settings.elements.bridge.value==="crack", learned:get("learn").checked};
  }
  function reset(){
    const {energy,cracked,learned} = read();
    get("slat").classList.toggle("crack",cracked);
    get("condition").textContent=cracked?"木板会断":"木板完好";
    get("stamina").textContent="体力 "+energy+" 格";
    get("turn").hidden=!learned;
    get("log").textContent="先选一招，再看改变桥板后还要不要换招。";
    get("comparison").hidden=true;
    choices.querySelectorAll("button").forEach(b=>b.setAttribute("aria-pressed","false"));
  }
  function play(id){
    const {energy,cracked,learned} = read();
    const {left,safe,hurt}=resolveMove(id,energy,cracked);
    const action=moves.find(m=>m.id===id);
    const end = !cracked?"木板稳稳当当，师弟自己走过了桥。":
      safe?"木板断了，你花两格体力拉住了师弟。":"木板断了，拉人还差一格。师弟落水了。";
    choices.querySelectorAll("button").forEach(b=>b.setAttribute("aria-pressed",String(b.id===id)));
    get("log").textContent="你选了"+action.name+"。"+(hurt?"肩膀挨了一下":"你没受伤")+"，过完这一招还剩 "+left+" 格体力。"+end;
    const intact=bestMoves(energy,false,learned);
    const broken=bestMoves(energy,true,learned);
    const names=ids=>moves.filter(m=>ids.includes(m.id)).map(m=>m.name).join("、");
    const common=intact.filter(x=>broken.includes(x));
    get("intact").textContent=names(intact);
    get("broken").textContent=names(broken);
    get("diagnosis").textContent=common.length
      ? (common.length===2?"只用闪开或只用卸力都行。":"一直用"+names(common)+"就能应付两种桥板。")+(energy===2?"有了卸力，断桥上也能救人又不受伤。":"就算不会卸力，闪开以后也还有两格体力拉人。")
      : "想把两种情况都处理好，就得先看木板。试试只勾选「学会卸力」，再出招。";
    get("comparison").hidden=false;
  }
  settings.addEventListener("change",reset);
  choices.addEventListener("click",e=>{
    const button=e.target.closest("button");
    if(button && !button.hidden) play(button.id);
  });
  get("restart").addEventListener("click",()=>{settings.reset();reset()});
  reset();
}
