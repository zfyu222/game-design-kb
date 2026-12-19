// 在本地复算纸面题、逐行判定和丢失时间的两端。
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const assert = require('node:assert/strict');
const read = file => fs.readFileSync(path.join(__dirname, '../../common/topics/playtest', file), 'utf8');
const html = read('lab.html');
assert.doesNotMatch(html, /<script[^>]*\bsrc=/i);
const code = html.match(/<script id="rules">([\s\S]*?)<\/script>/)[1];
const {groups,metric} = vm.runInNewContext(code + '\n;({groups,metric})');
const paper = read('case.md').split(/\r?\n/).filter(l=>/^\| \d+ \|/.test(l))
  .map(l=>l.split('|').slice(1,-1).map(x=>x.trim()==='无'?null:Number(x)));
assert.equal(paper.length,8);
assert.equal(groups.length,2);
for(const [i,row] of paper.entries()){
  assert.deepEqual(row,[i+1,...groups[0].rows[i],...groups[1].rows[i]]);
  for(const g of groups){
    const [t,end]=g.rows[i];
    assert.ok(t===null || (Number.isInteger(t)&&t>=0&&t<=45));
    assert.ok(end===null || (t!==null&&t<=end&&end<=45));
  }
}
const expected={
  pass:['12357','1234567'], before:['123456','123'], same:['12','123'], alone:['12','2']
};
assert.equal(groups[0].light,20);
assert.equal(groups[1].light,8);
for(const [id,ids] of Object.entries(expected)){
  for(const [j,g] of groups.entries()){
    for(const lost of [false,true]){
      const {rows,low,high}=metric(g,id,lost);
      const uncertain=lost&&j===1&&['same','before'].includes(id);
      assert.equal(rows.length,8);
      for(const [i,r] of rows.entries()){
        assert.equal(r.kind,uncertain&&i===2?'unknown':ids[j].includes(String(i+1))?'yes':'no');
      }
      assert.equal(high,ids[j].length);
      assert.equal(low,high-Number(uncertain));
      if(lost&&j===1){
        // 已知第 18 秒过关。逐个补回可能的整秒，核对上下限。
        const counts=[];
        for(let t=0;t<=18;t++){
          const copy=JSON.parse(JSON.stringify(g));
          copy.rows[2][0]=t;
          counts.push(metric(copy,id,false).low);
        }
        assert.equal(low,Math.min(...counts));
        assert.equal(high,Math.max(...counts));
      }
    }
  }
}
const edge={light:8,rows:[[0,8],[8,45],[null,null]]};
assert.equal(metric(edge,'alone',false).low,0);
assert.equal(metric(edge,'before',false).low,1);
assert.equal(metric(edge,'pass',false).low,2);
console.log('通过 16 份记录、4 种计数、时间缺失的 19 种补法，以及同秒和截止时刻检查。');
