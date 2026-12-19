// 核对页面给出的每一格，再按实际去向计数。只用 Node 标准库。
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const page = fs.readFileSync(path.join(__dirname,'../../common/topics/coop/lab.html'),'utf8');
const meet = vm.runInNewContext(page.match(/<script id="math">([\s\S]*?)<\/script>/)[1]+'\nmeet');
const choices = [0,1,2];
const plans = [];
for (const x of [1,2]) for (const y of [0,2]) for (const z of [0,1]) plans.push([x,y,z]);
const maxima = {solo:0,lead:0,talk:0};
let single = 0, double = 0;
for (const a of choices) for (const b of choices) {
  if (a===b) double++; else single++;
}
assert.deepEqual([single,double],[6,3]);
for (const shore of plans) for (const boat of plans) {
  for (const mode of Object.keys(maxima)) {
    for (const first of ['boat','shore']) for (const prefer of ['west','east']) {
      let hits=0;
      for (const a of choices) for (const b of choices) {
        const {land,ship,options,decider} = meet(mode,a,b,shore,boat,first,prefer);
        const order = prefer==='west' ? [0,1,2] : [2,1,0];
        const shared = order.find(d=>d!==a && d!==b);
        assert.deepEqual([...options],choices.filter(d=>d!==a && d!==b));
        assert.ok(choices.includes(land) && land!==a);
        assert.ok(choices.includes(ship) && ship!==b);
        if (mode==='talk') {
          assert.equal(land,shared);
          assert.equal(ship,shared);
          assert.equal(decider,a!==b?null:first==='shore'?'boat':'shore');
        } else {
          assert.equal(land,shore[a]);
          assert.equal(ship,mode==='solo'||shore[a]===b ? boat[b] : shore[a]);
          assert.equal(decider,null);
        }
        if (land===ship) hits++;
      }
      if (mode==='lead') assert.equal(hits,6);
      if (mode==='talk') assert.equal(hits,9);
      maxima[mode]=Math.max(maxima[mode],hits);
    }
  }
}
assert.deepEqual(maxima,{solo:5,lead:6,talk:9});
console.log('通过 64 对固定约定，逐格检查去向和回话权。三种规则最高覆盖 5、6、9 格。6 格唯一，3 格可选。');
