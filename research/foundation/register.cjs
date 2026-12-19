// 在知识库设计目录运行 node research/foundation/register.cjs
const assert = require("node:assert/strict");
const fs = require("node:fs");
const root = __dirname + "/../../common/topics/revisit/";
const {groups, views} = require(root + "register.js");
const html = fs.readFileSync(root+"register.html","utf8");
const lesson = fs.readFileSync(root+"return_reasons.md","utf8");
const expected = {
  open:[[1,2,3,4,5,6],[1,2,3,4,5,6,7,8]],
  play:[[1,2,3,4,5],[1,2,3,4,5]],
  retry:[[1,2,3,4],[1,2,3]],
  both:[[1,2,3,4,7,8],[1,2,3]],
  each:[[1],[1,2,3]]
};
const keys = Object.keys(expected);
assert.deepEqual([...html.matchAll(/name="view" value="(\w+)"/g)].map(m=>m[1]),keys);
assert.deepEqual(Object.keys(views),keys);
assert.equal(groups.length,2);
for(const [g,{rows}] of groups.entries()){
  assert.equal(rows.length,10);
  for(const r of rows) assert.match(r,/^[0-3]{2}$/);
  const ids = fn=>rows.flatMap((r,i)=>fn(r)?[i+1]:[]);
  assert.deepEqual(ids(r=>r[1]==="3"),g===0?[1,7,8]:[1,2,3]);
  for(const k of keys) assert.deepEqual(ids(views[k].count),expected[k][g],k);
}
const printed = [...lesson.matchAll(/^\| [^|]+ \| (\d+) \| (\d+) \|$/gm)].map(m=>[+m[1],+m[2]]);
assert.deepEqual(printed,keys.map(k=>expected[k].map(a=>a.length)));
console.log("已核对两组 20 人、五种问法的入选名单、周三重复人数和正文数字。");
