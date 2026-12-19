'use strict';
const Testbed=(()=>{
 const steps={右:1,上:-5,下:5,左:-1};
 const legal=(z,k)=>{
  const j=z+steps[k];
  return z!==9 && j>=0 && j<15 && j!==7 && (Math.abs(steps[k])===5 || Math.floor(z/5)===Math.floor(j/5));
 };
 function state(path){
  let at=5,mask=0;
  for(const k of path){
   if(!legal(at,k))throw Error(path);
   at+=steps[k];mask|=at===1?1:at===13?2:0;
  }
  return {at,mask};
 }
 function route(path,limit,canUndo){
  function find(prefix){
   const pending=[prefix], seen=new Set();
   for(let i=0;i<pending.length;i++){
    const p=pending[i],{at,mask}=state(p);
    if(at===9 && mask===3)return p.slice(prefix.length);
    if(p.length===limit || seen.has(at*4+mask))continue;
    seen.add(at*4+mask);
    for(const k in steps)if(legal(at,k))pending.push(p+k);
   }
   return null;
  }
  const forward=find(path);
  if(canUndo && path && path.length<limit && state(path).at!==9){
   const alt=find(path.slice(0,-1));
   if(alt!==null && (forward===null||alt.length+1<forward.length))return '撤'+alt;
  }
  return forward;
 }
 // 逆推每个剩余局面的两个动作，不提前假定开局用哪种颜色。
 function odds(q,perk,n=3,need=2,flag=perk==='乙'){
  function value(m,r,f=false){
   if(r<=0)return 1;
   if(!m)return 0;
   return Math.max(...odds(q,perk,m,r,f));
  }
  const p=perk==='甲' && flag ? 1 : .6;
  const other=perk==='乙'&&flag?n:n-1;
  return [p*value(n-1,need-1)+(1-p)*value(n-1,need,perk==='甲'),q+(1-q)*value(other,need)];
 }
 return {steps,legal,state,route,odds};
})();
if(typeof module!=='undefined')module.exports=Testbed;
