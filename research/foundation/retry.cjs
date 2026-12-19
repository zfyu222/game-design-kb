// 按教学稿独立列出最早可行动的三种情况，以及四块令牌在两个目标下的结论。
const assert=require("node:assert/strict");
const {guard,testPass}=require("../../common/topics/loops/retry.js");
const cases=[
  [4,["early","early","block","block","late"]],
  [7,["busy","busy","busy","block","late"]],
  [8,["noTime","noTime","noTime","noTime","noTime"]]
];
const planned=[[5,6],[6,7],[7,8],[8,9],[9,10]];
for(const [ready,results] of cases) {
  for(const [i,result] of results.entries()){
    const press=i+4;
    const turn=guard(ready,press);
    assert.equal(turn.result,result,"ready="+ready+" press="+press);
    assert.deepEqual(turn.active,press<ready?[]:planned[i]);
    assert.equal(turn.active.includes(8),result==="block");
  }
}
// 换一拍落刀，按键不动。原来的成功也可能变成收手过早。
assert.equal(guard(4,6,9).result,"early");
assert.equal(guard(4,8,9).result,"block");
assert.equal(guard(8,8,9).result,"block");
const tokens=[
  // 白色、圆形、两种规矩都过、能区分两种规矩
  [false,false,false,false],
  [true, true, true, false],
  [false,true, false,true],
  [true, false,false,true]
];
for(const [white,round,cross,learn] of tokens){
  assert.equal(testPass(white,round,"cross"),cross);
  assert.equal(testPass(white,round,"learn"),learn);
}
console.log("已核对 15 种格挡、3 次变拍和 4 块令牌的 8 种目标组合。");
