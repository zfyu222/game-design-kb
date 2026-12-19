const assert=require('node:assert/strict');
const {state,route,odds}=require('./engine.js');
const [grid,probability]=JSON.parse(require('fs').readFileSync(0,'utf8'));
for(const [path,cap,undo,cell,colors,expected] of grid){
 const p=state(path);
 assert.equal(p.at,cell);
 assert.equal(p.mask,Number(colors.includes("蓝"))+2*Number(colors.includes("橙")));
 const actual=route(path,cap,undo);
 assert.equal(actual===null,expected===null,path);
 if(actual===null)continue;
 const back=actual.startsWith("撤");
 if(back)assert(undo&&cell!==9&&path.length<cap&&path.length>0);
 const end=back?path.slice(0,-1)+actual.slice(1):path+actual;
 assert(end.length<=cap);
 assert.deepEqual(state(end),{at:9,mask:3});
 assert(actual.length<=expected.length);
}
for(const [rate,perk,n,need,flag,g,y] of probability){
 const x=odds(rate/100,perk,n,need,flag);
 assert(Math.abs(g-x[0])<1e-10 && Math.abs(y-x[1])<1e-10);
}
console.log('PASS',grid.length,'个棋盘处境与规则组合，',probability.length,'个概率处境');
