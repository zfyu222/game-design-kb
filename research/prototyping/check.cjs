const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const page = fs.readFileSync(path.join(__dirname, '../../common/topics/prototyping/lab.html'), 'utf8');
const api = {};
vm.runInNewContext(page.split('<script id="rules">')[1].split('</script>')[0], api);
const {damage, result, restore, answer} = api;
const losses = [false, true].map(r => [damage(r,0), damage(r,1)]);
assert.deepEqual(losses, [[3,1],[1,3]]);
for (const i of [0,1]) assert.equal((losses[0][i]+losses[1][i])/2, 2);
for (const limit of [600,1000]) {
  for (const [time, label] of [[-1,'抢先了'],[0,'挡住了'],[limit-.01,'挡住了'],
      [limit,'晚了一步'],[2999,'晚了一步'],[3000,'没有按下']]) {
    assert.equal(result(time,limit), label);
  }
}
assert.equal(restore(false,false),restore(true,false));
assert.notEqual(restore(false,true),restore(true,true));
for (const used of [true,false]) {
  assert.equal(answer(used,false),'unknown');
  assert.equal(answer(used,true),used?'no':'yes');
  assert.ok(restore(used,true).includes(used?'用完':'1 次'));
}
console.log('通过两种箭序、两种固定打法、12 个计时点及四种恢复画面。');
