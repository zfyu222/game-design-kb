// node knowledge_base/design/research/loops/check.cjs
const assert=require("node:assert/strict");
const fs=require("node:fs"), path=require("node:path"), vm=require("node:vm");
const html=fs.readFileSync(path.join(__dirname,"../../common/topics/loops/lab.html"),"utf8");
const src=html.split('<script id="math">')[1].split("</script>")[0];
const lab=vm.runInNewContext(src+"\n({advance,best,history,choices,joined,profit})");

// 独立列举两种客流下的完整备货安排，再剔除使用了当时没有的消息的安排。
function plans(days){
  return Array.from({length:2**(days-1)},(_,mask)=>
    [6,...Array.from({length:days-1},(_,i)=>(mask>>i)&1?9:6)]);
}
function legal(a,b,mode){
  for(let i=1;i<a.length;i++){
    if(mode==="early"||mode==="late"&&i>=2||a[i-1]===9)return true;
    if(a[i]!==b[i])return false;
  }
  return true;
}
const key=(a,b)=>a.join("")+"/"+b.join("");
const count9=p=>p.filter(x=>x===9).length;
let pairs=0,valid=0;
for(const [days,mode,target] of [[3,"sales",36],[3,"late",39],[3,"early",42],
                                 [4,"sales",51],[4,"late",54],[4,"early",57]]){
  const expected=new Map(),seen=new Map();
  for(const a of plans(days))for(const b of plans(days)){
    pairs++;
    if(!legal(a,b,mode))continue;
    expected.set(key(a,b),days*12-6*count9(a)+3*count9(b));
  }
  function walk(books){
    const n=books[0].length;
    for(const [i,d] of [[0,6],[1,9]]){
      const rows=lab.history(books[i],d,mode);
      assert.equal(rows.length,n);
      rows.forEach((r,t)=>{
        assert.equal(r.made,books[i][t]);
        assert.equal(r.sold,i===0?6:r.made);
        assert.equal(r.profit,r.made===6?6:i===0?0:9);
        const wait={sales:Infinity,early:0,late:1}[mode];
        assert.equal(r.missed,t+wait<n?d-r.sold:null);
      });
    }
    if(n===days){
      const k=key(...books);
      assert(!seen.has(k));
      seen.set(k,lab.profit(books[0],6)+lab.profit(books[1],9));
      return;
    }
    for(const pair of lab.choices(books,mode))walk(lab.advance(books,pair));
  }
  walk([[6],[6]]);
  assert.deepEqual(seen,expected);
  assert.equal(Math.max(...expected.values()),target);
  assert.equal(lab.best([[6],[6]],mode,days),target);
  console.log(days,mode,"可执行安排",seen.size,"最高总分",target);
  valid+=seen.size;
}
console.log("候选",pairs,"可行",valid,"排除",pairs-valid);
