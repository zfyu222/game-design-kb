// 独立核对工作量、交接限制和交期下界。只用 Node 标准库。
const assert=require("node:assert/strict");
const fs=require("node:fs");
const path=require("node:path");
const vm=require("node:vm");
const html=fs.readFileSync(path.join(__dirname,"../../common/topics/production/lab.html"),"utf8");
const plan=vm.runInNewContext(html.match(/<script id="rules">([\s\S]*?)<\/script>/)[1]+"\nplan");
const bool=[false,true];
for(const goal of ["choose","change"]){
  let count=0,fastest=Infinity,onTime=0,feasible=0;
  for(const [road,p] of [["dry",1],["fixed",2],["change",4]])
  for(const [cue,a,title] of [["none",0,"无"],["late",1,"冲线提示"],["sign",1,"路牌"],["sky",3,"晴雨动画"]])
  for(const handoff of ["early","wait"])
  for(const replay of bool)for(const crowd of bool){
    const scenario={road,cue,replay,crowd,handoff,goal};
    const {rows,days,problems}=plan(scenario);
    const work=rows.slice(1,-1);
    const code=Array.from(work,row=>row[0]),art=Array.from(work,row=>row[1]);
    const jobs=(list,t)=>list.filter(job=>job===t).length;
    assert.equal(days,rows.length);
    assert.deepEqual(Array.from(rows[0]),["定规则",handoff==="early"?"定样例":"定画面"]);
    assert.deepEqual(Array.from(rows.at(-1)),["共同验收","共同验收"]);
    assert.deepEqual(code.filter(x=>x!=="空闲"),[...Array(p).fill("路况"),...Array(replay?2:0).fill("回放")]);
    assert.equal(art[0],"基础赛道");
    assert.equal(jobs(art,"基础赛道"),1);
    assert.equal(jobs(art,title),a);
    assert.equal(jobs(art,"看台"),crowd?2:0);
    assert.ok(art.every(x=>["基础赛道","等路况","空闲","看台",title].includes(x)));
    if(handoff==="wait" && a)assert.ok(art.indexOf(title)>code.lastIndexOf("路况"));
    // 三个必要下界分别由程序总量、美术总量、先做路况才能做提示产生。
    const bound=Math.max(p+2*Number(replay),1+a+2*Number(crowd),handoff==="wait"&&a?p+a:0);
    assert.equal(days,2+bound,JSON.stringify(scenario));
    const goalMet=(road==="change"||goal==="choose"&&road==="fixed")&&(cue==="sky"||cue==="sign");
    assert.equal(problems.length===0,goalMet);
    count++;
    if(days<=4)onTime++;
    if(goalMet){
      fastest=Math.min(fastest,days);
      if(days<=4)feasible++;
    }
  }
  assert.deepEqual([count,fastest,feasible],goal==="choose"?[96,4,1]:[96,6,0]);
  console.log(goal,{count,onTime,feasible,fastest});
}
