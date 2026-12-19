// 每个字符串是一名新人的周二、周三记录。按当天走到的最远一步记。
const groups = [
  {name:"断了照攒", prefix:"甲", rows:["33","30","32","31","20","10","03","03","02","00"]},
  {name:"断了清零", prefix:"乙", rows:["33","33","33","21","20","11","10","10","01","00"]}
];
const steps = ["没来","只盖章","对练","试招"];
const views = {
  open:  {count: r=>r[0]!=="0", tip:"清零这边多两人进门。他们进门后做了什么？"},
  play:  {count: r=>r[0]>="2", tip:"两边一样多人上台。上台的都是想再试昨天那招吗？"},
  retry: {count: r=>r[0]==="3", tip:"再等一天。周二忙的人周三有没有补上？"},
  both:  {count: r=>r.includes("3"), tip:"两天都练的人只算一次。若只数连续两天试招的人呢？"},
  each:  {count: r=>r==="33", tip:"这回清零组更多。武馆是要大家天天练，还是有空能回来练？"}
};
function render(view) {
  const {count,tip}=views[view];
  const totals=groups.map(g=>g.rows.filter(count).length);
  document.querySelector(".books").innerHTML=groups.map(({name,prefix,rows},i)=>
    `<article><h2>${name}<b>${totals[i]} / ${rows.length} 人</b></h2>
    <table aria-label="${name}"><thead><tr><th>学员</th><th>周二</th><th>周三</th></tr></thead>
    <tbody>${rows.map((r,n)=>`<tr class="${count(r)?"counted":""}"><th scope="row">${count(r)?"✓ ":""}${prefix}${n+1}</th><td>${steps[r[0]]}</td><td>${steps[r[1]]}</td></tr>`).join("")}</tbody></table></article>`
  ).join("");
  document.querySelector("output").innerHTML=`<strong>照攒 ${totals[0]} 人，清零 ${totals[1]} 人。</strong> ${tip}`;
}
if (typeof module!=="undefined") module.exports={groups,views};
if (typeof document!=="undefined") {
  document.querySelector("fieldset").addEventListener("change",e=>render(e.target.value));
  render(document.querySelector("input:checked").value);
}
