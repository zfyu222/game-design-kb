const fs=require('node:fs'),assert=require('node:assert/strict');
const game=fs.readFileSync(__dirname+'/bag.html','utf8').split('<script>')[1].split('function draw()')[0];
const {first,moves}=Function(game+';return {first,moves}')();
let n=0;
function walk(x,depth=0){
 const choices=moves(x);
 assert(depth<14 && choices.length<=9);
 if(x.end){assert.equal(choices.length,0);n++;return}
 assert(choices.length);
 for(const {change} of choices){
  const y={...x,...change};
  if(y.checked) assert(y.story);
  if(y.privateCheck)assert(y.checked&&y.slip);
  if(y.match)assert(y.story&&y.slip);
  if(change.checked||change.privateCheck){
   for(const f of ['bar','match','wall','hair'])assert.equal(x[f],y[f]);
   assert(!y.end);
  }
  walk(y,depth+1);
 }
}
function run(...list){
 let x=first;
 for(const label of list){
  const a=moves(x).filter(c=>c.label.includes(label));assert.equal(a.length,1,label);x={...x,...a[0].change}
 }
 return x
}
walk(first);
assert(!moves(run('问燕青','翻面')).some(m=>m.label.includes('比一比')));
assert(run('问小满','问燕青','对账','桌子').end);
assert(run('问燕青','翻面','问小满','比一比','单独还').words.join('').includes('出了门'));
assert(run('整张','问小满','问燕青','翻面','比一比','单独还').words.join('').includes('仍守着门'));
assert(run('问小满','问燕青','翻面','比一比','对账','桌子').end);
console.log(n,'complete paths');
