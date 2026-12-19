const assert=require("node:assert/strict");
const {Braid,Beat}=require('./kites.js');
function run(ids){
 const a=new Braid();
 ids.forEach((id,i)=>a.press(id,10*i));
 a.update(ids.length*500);return a;
}
assert.deepEqual(run([0]).order,[1,0,2]);
assert.deepEqual(run([0,0]).rows,[]);
assert.deepEqual(run([1,1]).order,[0,1,2]);
assert.deepEqual(run([0,1]).order,[0,1,2]);
assert.equal(run([0,1]).rows.length,2);
assert.deepEqual(run([0,0,2]).order,[0,2,1]);
assert.deepEqual(run([0,0,1]).order,[1,0,2]);
assert.equal(run(Array.from({length:40},(_,i)=>i%2)).rows.length,12);
const a=new Beat();
a.press(0,0);a.press(1,500);a.press(2,1000);
assert.deepEqual(a.bits,[1,2,4]);
a.update(2250);assert.equal(a.height(0,2250),1);
a.press(1,2260);a.press(2,2280);a.press(1,2505);a.press(2,3005);
assert.deepEqual(a.bits,[1,1,1]);
a.update(4250);assert.ok(a.bits.every((_,i)=>a.height(i,4250)===1));
a.press(0,4250);a.press(1,4260);a.press(2,4270);
assert.equal(a.start,null);assert.deepEqual(a.bits,[0,0,0]);
a.press(1,9050);assert.equal(a.tick,0);
console.log("编线排队、上下交叉、撤回、十二格上限、分拍、合拍、清空与重启通过。");
