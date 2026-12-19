// 独立列出体力、个人受伤和师弟安全，再比较两种桥板下的首选。
const assert = require("node:assert/strict");
const {moves,resolveMove,bestMoves}=require("../../common/topics/agency/bridge.js");
const expected=[
  // 体力，板裂，已学卸力，首选，出招后的 [剩余体力、师弟安全、自己受伤]
  [2,false,false,["dodge"],[[2,true,true],[1,true,false]]],
  [2,true, false,["block"],[[2,true,true],[1,false,false]]],
  [2,false,true, ["dodge","turn"],[[2,true,true],[1,true,false],[2,true,false]]],
  [2,true, true, ["turn"],[[2,true,true],[1,false,false],[2,true,false]]],
  [3,false,false,["dodge"],[[3,true,true],[2,true,false]]],
  [3,true, false,["dodge"],[[3,true,true],[2,true,false]]],
  [3,false,true, ["dodge","turn"],[[3,true,true],[2,true,false],[3,true,false]]],
  [3,true, true, ["dodge","turn"],[[3,true,true],[2,true,false],[3,true,false]]]
];
assert.deepEqual(moves.map(m=>m.id),["block","dodge","turn"]);
let count=0;
for(const [energy,cracked,learned,best,results] of expected){
  assert.deepEqual(bestMoves(energy,cracked,learned),best);
  for(const [i,[left,safe,hurt]] of results.entries()){
    assert.deepEqual(resolveMove(moves[i].id,energy,cracked),{left,safe,hurt});
    count++;
  }
}
assert.equal(count,20);
// 一把面做一碗，按分钟依次使用同一口锅，未售出的面不计收益。
function recipes(minutes){
  const possible=[];
  for(let plain=0;plain<=3;plain++) for(let beef=0;plain+beef<=3;beef++){
    if(plain+2*beef<=minutes) possible.push([plain,beef,4*plain+7*beef]);
  }
  return possible.sort((a,b)=>b[2]-a[2]);
}
assert.deepEqual(recipes(3).slice(0,2),[[3,0,12],[1,1,11]]);
assert.deepEqual(recipes(4).slice(0,2),[[2,1,15],[0,2,14]]);
console.log("通过八个局面的 20 种出招结果与首选，核对三分钟和四分钟的面馆搭配。");
