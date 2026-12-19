const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const read=file=>fs.readFileSync(path.join(__dirname,'../../common/topics/experience',file),'utf8');
const html=read('lab.html'),paper=read('case.md');
assert.doesNotMatch(html,/<script[^>]*\bsrc=/i);
const source=html.match(/<script id="rules">([\s\S]*?)<\/script>/)[1];
const {scenarios,choices,reply}=vm.runInNewContext(source+'\n;({scenarios,choices,reply})');
assert.deepEqual([...choices],['先不插话','留个求助入口','直接标出石阶','提醒时间代价']);
assert.equal(scenarios.length,3);
const cues=[['猜测','问师兄','确认了目的地','没有期限'],['问了具体入口','已经在求助','自己拆招','石阶的位置'],['两种结果','截止时间','比武才是正确选项','两边仍然都能走']];
const counter=['带我去','挡住','一直等他'];
let count=0;
for(let index=0;index<3;index++){
  const item=scenarios[index];
  assert.ok(paper.includes(item.title.split(' · ')[1]));
  assert.equal(item.effects.length,4);
  for(let first=0;first<5;first++)for(let action=0;action<4;action++){
    const [response,change]=reply(first,index,action);
    assert.ok(response.startsWith(first===4?'你补看':first===action?'你保留':'你换了'));
    assert.ok(response.includes(cues[index][action]));
    assert.ok(change.includes(counter[index]));
    count++;
  }
}
const deadline=2,climb=2,detour=1;
assert.ok(climb<=deadline&&climb+detour>deadline);
assert.match(scenarios[2].context,/还剩两刻，上山要两刻，再逛一圈又要一刻/);
assert.match(paper,/还剩两刻，上山正好两刻，再逛竹林一圈要一刻/);
console.log('通过 '+count+' 种反馈组合、三条改判条件及报名期限检查。');
