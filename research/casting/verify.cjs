// 沿实际按钮遍历，提议后收回可反复发生，相同状态只展开一次。
const assert=require('node:assert/strict');
const {first,view,choose}=require('../../project/last_ferry/story.js');
const rows=[];
for(const edition of 'ABC'){
  const seen=new Map(), todo=[first(edition)],final=new Set(),settled=new Set(),stages=new Set();
  const key=s=>JSON.stringify(s);
  while(todo.length){
    const s=todo.shift(),k=key(s);
    if(seen.has(k)) continue;
    const {actions,lines}=view(s), ids=actions.map(a=>a.id);
    assert.equal(new Set(ids).size,ids.length);
    assert.ok(ids.length<=4 && lines.every(Boolean));
    assert.equal(!actions.length,s.scene==='finish');
    assert.equal(ids.includes('offer'),s.scene==='arrival'&&edition==='C');
    if(s.scene==='offer')assert.deepEqual(choose(s,'return'),{...s,scene:'arrival'});
    if(s.scene==='board'){
      assert.deepEqual(ids,[...(s.departure==='wait'?[]:['help']),...(s.cart==='lend'?[]:['cart']),'copy','leave']);
      assert.equal(lines[1].includes('桥头'),s.cart==='lend');
      assert.equal(lines[2].includes('下游'),s.departure==='wait');
    }
    if(s.scene==='finish'){
      final.add([s.cart,s.departure,s.board].join('/'));
      assert.equal(lines[1].includes('开张。'),s.cart==='lend');
      assert.ok(!(s.departure==='wait'&&s.cart==='lend'&&['help','cart'].includes(s.board)));
    }
    stages.add(s.scene);
    const next=ids.map(a=>{
      const r=choose(s,a);
      if(s.departure)assert.equal(s.departure,r.departure);
      if(s.cart)assert.equal(s.cart,r.cart);
      if(a==='pass')assert.equal(edition,'C');
      if(a==='wait'||a==='cut')assert.equal(s.scene,edition==='A'?'arrival':'signal');
      todo.push(r);return key(r)
    });
    seen.set(k,next);
    if(!next.length)settled.add(k);
  }
  for(let i=0;i<seen.size;i++)for(const [k,edges] of seen)if(edges.some(x=>settled.has(x)))settled.add(k);
  assert.equal(settled.size,seen.size);
  assert.equal(final.size,edition==='C'?19:12);
  console.log(edition,'可达状态',seen.size,'场景段',stages.size,'车/离岸/门板组合',final.size);
  rows.push(final);
}
assert.deepEqual(rows[0],rows[1]);
assert.ok([...rows[1]].every(k=>rows[2].has(k)));
console.log('甲乙结果组合一致。丙新增的组合均来自交绳。')
