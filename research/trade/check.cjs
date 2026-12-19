// 在仓库根目录执行 node knowledge_base/design/research/trade/check.cjs
const fs=require("node:fs"), path=require("node:path"), vm=require("node:vm");
const assert=require("node:assert/strict");
const html=fs.readFileSync(path.join(__dirname,"../../common/topics/trade/lab.html"),"utf8");
const solve=vm.runInNewContext(html.split('<script id="math">')[1].split('</script>')[0]+"\nsolve");

// 独立正向推算。相同交货量、时间下，余额高的可以做余额低的全部动作。
function verify(s,mode){
  const {cash,hours,cap,price,fee,quota}=s;
  const rows=Array.from({length:hours+1},()=>new Map());
  rows[0].set(0,cash);
  let max=cash;
  function put(t,n,v){
    if(t<=hours&&v>(rows[t].get(n)??-1)) rows[t].set(n,v);
  }
  for(let t=0;t<=hours;t++)for(const [n,m] of rows[t]){
    max=Math.max(max,m);
    if(mode!=="tea") put(t+2,n,m+11);
    const qmax=Math.min(Math.floor((m-fee)/10),cap,quota-n);
    if(mode!=="mail")for(let q=1;q<=qmax;q++)put(t+3,n+q,m+q*(price-10)-fee);
  }
  const plan=solve(s,mode);
  assert.equal(plan.end,max,JSON.stringify({s,mode,plan}));
  let m=cash,t=0,n=0;
  for(const a of plan.steps){
    assert(Number.isInteger(a.q)&&a.q>=0&&a.q<=cap);
    assert.equal(a.dt,a.q?3:2);
    assert.equal(a.paid,a.q?fee+10*a.q:0);
    assert.equal(a.income,a.q?price*a.q:11);
    assert(mode==="all"||mode===(a.q?"tea":"mail"));
    assert(m>=a.paid);
    m+=a.income-a.paid;t+=a.dt;n+=a.q;
    assert.equal(m,a.after);
    assert(n<=quota&&t<=hours);
  }
  assert.equal(m,max);
}

const base={cash:46,hours:6,cap:4,fee:6,price:16,quota:99};
const end=(cash,hours,cap=4,quota=99)=>solve({...base,cash,hours,cap,quota}).end;
for(const [h,expected] of [[4,68],[5,75],[6,82]])assert.equal(end(46,h),expected);
for(const [m,h,keep,buy] of [[46,6,79,78],[47,6,80,82],[46,5,69,74]]){
  assert.equal(end(m,h,3),keep);assert.equal(end(m-1,h),buy);
}
assert.equal(end(51,6,3),end(48,6));
assert(end(51,6,3)>end(47,6));
assert.equal(end(46,6,4,4),79);
assert.equal(end(46,6,4,7),79);
assert.equal(solve({...base,cash:45,hours:5}).steps[0].q,0);
let count=0;
for(let hours=2;hours<=9;hours++)for(let cap=1;cap<=5;cap++)
for(const cash of [0,12,15,16,35,36,45,46,47,51,65])
for(const fee of [0,6,12])for(const price of [9,10,13,16,21])
for(const quota of [0,4,7,99])for(const mode of ["all","tea","mail"]){
  verify({cash,hours,cap,fee,price,quota},mode);count++;
}
console.log("通过交互算例与练习，复核 "+count+" 组条件及模式下的最高余额和逐笔交易。");
