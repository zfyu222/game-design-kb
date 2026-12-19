// 两种提案使用同一毫秒时钟。编号始终跟随颜色，位置可以交换。
class Braid {
  constructor(){
    this.order=[0,1,2];this.side=1;this.rows=[];this.queue=[];this.start=null;
  }
  press(id,now){
    this.update(now);
    this.queue.push(id);
    if(this.start===null)this.begin(now);
  }
  begin(now){
    const id=this.queue.shift(),i=this.order.indexOf(id),j=i===1?1+this.side:1;
    const other=this.order[j],top=this.rows[0];
    this.start=now;this.move={id,other,i,j};
    this.move.undo=!!top&&top.id===id&&top.other===other;
  }
  update(now){
    while(this.start!==null && now-this.start>=500){
      const {id,other,i,j,undo}=this.move;
      if(undo)this.rows.shift();
      else {this.rows.unshift({id,other});this.rows.length=Math.min(this.rows.length,12)}
      this.order[i]=other;this.order[j]=id;
      this.side=i===1?j-1:i-1;
      const next=this.start+500;this.start=null;
      if(this.queue.length)this.begin(next);
    }
  }
}
class Beat {
  constructor(){
    this.bits=[0,0,0];this.start=null;this.tick=-1;this.anim=[null,null,null];
  }
  height(id,now){
    const a=this.anim[id];if(!a)return 0;
    const t=Math.min(1,Math.max(0,(now-a.time)/500));
    return a.from*(1-t)+a.jump*Math.sin(t*Math.PI);
  }
  fire(id,now,jump){this.anim[id]={time:now,from:this.height(id,now),jump}}
  update(now){
    if(this.start===null)return;
    const n=Math.floor((now-this.start)/500);
    this.tick=Math.max(n-2,this.tick);
    while(this.tick<n){
      this.tick++;
      this.bits.forEach((mask,i)=>{if(mask&(1<<(this.tick%4)))this.fire(i,this.start+500*this.tick,1)});
    }
  }
  press(id,now){
    this.update(now);
    if(this.start===null){this.start=now;this.tick=0}
    const bit=1<<(this.tick%4);
    this.bits[id]^=bit;
    this.fire(id,now,this.bits[id]&bit?1:-.35);
    if(!this.bits.some(Boolean)){this.start=null;this.tick=-1}
  }
}
if(typeof module!=='undefined')module.exports={Braid,Beat};
