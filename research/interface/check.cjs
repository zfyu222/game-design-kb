// 枚举可以到达的状态，独立核对状态中保留的对象和每一步的效果。
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const html=fs.readFileSync(path.join(__dirname,"../../common/topics/interface/lab.html"),"utf8");
const {start,step,order,stock,cats}=vm.runInNewContext(html.match(/<script id="rules">([\s\S]*?)<\/script>/)[1]+"\n({start,step,order,stock,cats})");
const names=ids=>Array.from(ids,i=>cats[i].name);
const actions=[["pick",0],["pick",1],["pick",2],["sort"],["send"],["clear"],["undo"],["end"]];
for(const v of ["a","b"]){
  const todo=[start(v)],seen=new Set();
  let checks=0,changed=0;
  while(todo.length){
    const s=Object.freeze(todo.pop()),key=JSON.stringify(s);
    if(seen.has(key))continue;
    seen.add(key);
    const before=order(s);
    assert.deepEqual(names(before),s.age?["芝麻","小白","豆包"]:["小白","豆包","芝麻"]);
    const arrived=s.delivered!==null;
    assert.equal(stock(s),arrived?0:1);
    assert.ok(!arrived||s.chosen===null);
    assert.ok(!s.closed||arrived);
    for(const [e,i] of actions){
      const t=step(s,e,i);
      const expected={...s};
      if(!s.closed){
        if(arrived){
          if(e==="end")expected.closed=true;
          if(e==="undo")expected.delivered=null;
        }else{
          if(e==="pick")expected.chosen=i;
          if(e==="clear")expected.chosen=null;
          if(e==="send"){
            expected.delivered=s.chosen;
            expected.chosen=null;
          }
          if(e==="sort"){
            expected.age=!s.age;
            if(v==="a"&&s.chosen!==null)expected.chosen=(s.chosen+(s.age?1:2))%3;
            if(s.chosen!==t.chosen)changed++;
          }
        }
      }
      assert.deepEqual({...t},expected,key+" "+e);
      todo.push(t);checks++;
    }
  }
  assert.equal(seen.size,20);
  assert.equal(changed,v==="a"?6:0);
  console.log(v,seen.size,"个状态，",checks,"次转移。已选后重排换对象",changed,"/ 6");
}
