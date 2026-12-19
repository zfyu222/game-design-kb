// 用每边 20 张等可能的路线签独立枚举，不用页面的期望值公式。
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const html = fs.readFileSync(path.join(__dirname,'../../common/topics/strategy/lab.html'),'utf8');
assert.doesNotMatch(html, /<script[^>]*\bsrc=/i);
const source = html.match(/<script id="rules">([\s\S]*?)<\/script>/)[1];
const {duel,mix,reveal} = vm.runInNewContext(source+'\n;({duel,mix,reveal})');
let count=0;
for(const [cargo,pStar,qStar,value] of [[8,40,80,3.2],[6,50,75,3]]){
  const score=[[2,cargo],[4,0]];
  const totals=[];
  for(let i=0;i<=20;i++){
    totals[i]=[];
    for(let j=0;j<=20;j++){
      let sum=0;
      const freq=[0,0,0,0];
      for(let a=0;a<20;a++) for(let b=0;b<20;b++){
        const r=Number(a>=i),c=Number(b>=j);
        sum+=score[r][c];
        freq[2*r+c]++;
      }
      const d=duel(cargo,i*5,j*5);
      assert.equal(d.avg,sum/400);
      assert.deepEqual([...d.cells],freq.map(n=>n/4));
      totals[i][j]=sum;
      count++;
    }
  }
  const stable=[];
  for(const [i,row] of totals.entries()) for(const [j,sum] of row.entries()){
    const col=totals.map(r=>r[j]);
    const d=duel(cargo,i*5,j*5);
    assert.deepEqual([d.main,d.side,d.blockMain,d.blockSide],[col[20],col[0],row[20],row[0]].map(n=>n/400));
    assert.equal(d.moves,col[20]===col[0]?'平':col[20]>col[0]?'大道':'小路');
    assert.equal(d.guards,row[20]===row[0]?'平':row[20]<row[0]?'大道':'小路');
    if(Math.min(...row)===sum && Math.max(...col)===sum)stable.push([i*5,j*5,sum/400]);
  }
  assert.deepEqual(stable,[[pStar,qStar,value]]);
  assert.deepEqual([...mix(cargo)],[pStar,qStar]);
  const a=reveal(cargo,'courier'),b=reveal(cargo,'guard');
  assert.deepEqual([...a.replies,a.best,a.score],[0,3,0,2]);
  assert.deepEqual([...b.replies,b.best,b.score],[2,1,2,4]);
}
assert.equal(duel(6,40,80).moves,'小路');
// 第 25 章非对称算例。计分差与胜负局数差分别核对。
const matrix=[[0,-1,2],[1,0,-1],[-1,1,0]];
let points=0,wins=0,losses=0;
for(const [i,a] of [3,5,4].entries())for(const [j,b] of [4,5,3].entries()){
  const score=matrix[i][j];
  points+=a*b*score;
  if(score>0)wins+=a*b;
  if(score<0)losses+=a*b;
}
assert.deepEqual([points,wins,losses],[12,49,46]);
console.log('通过 '+count+' 组概率、两种货量下的先后亮牌、均衡与原书计分复核。');
