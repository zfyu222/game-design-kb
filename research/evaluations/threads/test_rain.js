// 在本目录运行 node test_rain.js。检查所有可达操作及少数指定后果。
const fs = require('node:fs');
const assert = require('node:assert/strict');
const body = fs.readFileSync(__dirname+'/rain.html','utf8').split('<script>')[1].split('function draw()')[0];
const {first,moves} = Function(body+'; return {first,moves}')();
const seen = new Set();
let count=0, ends=0;
function walk(x,depth){
  assert(depth<=10);
  seen.add(JSON.stringify(x));
  const a=moves(x);
  if(x.end){ends++; assert(!a.length);return;}
  assert(a.length && a.length<=9);
  for(const {change} of a){
    count++;
    const y={...x,...change};
    if (y.match) assert(y.story && y.slip);
    if (!x.bar && y.bar) assert(y.wall==='贴好了' && (y.hair==='没剪'|| y.hair==='交给了小满'));
    if (x.bar) assert.equal(y.hair,x.hair);
    if (x.hair!=='没剪') assert.notEqual(y.hair,'没剪');
    if (x.wall.startsWith('贴')) assert.equal(x.wall,y.wall);
    walk(y,depth+1);
  }
}
function play(...parts){
  let x=first;
  for (const p of parts){
    const a=moves(x).filter(b=>b.label.includes(p));
    assert.equal(a.length,1,p);
    x={...x,...a[0].change};
  }
  return x;
}
walk(first,0);
assert(play('整张').bar);
assert(!play('剪掉','整张').bar);
assert(play('剪掉','整张','递给小满').bar);
assert(!play('掀开','折到背面').bar);
assert(play('整张','拉开门闩').end);
assert(play('问燕青','问小满','对账','桌子').end);
assert(play('整张','问小满','问燕青','对账','桌子').words.join('').includes('拔开门闩'));
assert(!moves(play('问燕青')).some(m=>m.label.includes('对账')));
console.log({states:seen.size,steps:count,completePaths:ends});
