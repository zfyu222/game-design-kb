// 在原始输入固定时核对四种组合。风力表和命中集合独立写出，不从页面导出。
const assert = require("node:assert/strict");
const shot = require("../../common/topics/expertise/range.js");
const conditions = [[false,false],[false,true],[true,false],[true,true]];
const goodBow = [-1,0,0,0,1];
const tally = new Map();
let states = 0;

function outcomes(wind, aim) {
  return conditions.map(([bow, assist]) => {
    const drift = bow ? goodBow[wind+2] : wind;
    const offset = aim + drift;
    const hit = (assist ? [-1,0,1] : [0]).includes(offset);
    assert.deepEqual(shot(wind,aim,bow,assist),{drift,offset,hit});
    assert.equal(shot(-wind,-aim,bow,assist).hit,hit);
    states++;
    return Number(hit);
  }).join("");
}

for (let w=-2; w<=2; w++) for (let a=-2; a<=2; a++) {
  const key=outcomes(w,a);
  tally.set(key,(tally.get(key)||0)+1);
  if (w===2 && a===-1) assert.equal(key,"0111");
  if (w===2 && a===0) assert.equal(key,"0001");
  if (w===2 && a===-2) assert.equal(key,"1101");
}
assert.equal(states,100);
assert.deepEqual(Object.fromEntries(tally),
  {"0000":8,"0001":4,"0100":2,"0101":2,"0111":4,"1101":4,"1111":1});
console.log("已核对 25 种风力与瞄点、100 种结算、左右对称和 7 类结果。");
