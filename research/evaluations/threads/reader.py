"""离线对读页。只嵌入正文，分组在点击揭晓后才显示。"""
import json
from pack import groups, draft, P
from desk import base

labels = ['不追加资料','查旧库','查新版']
rows = []
for i, title, tags, aliases in groups:
    model = 'Codex medium' if tags[0] in 'HBP' else 'DeepSeek Flash max'
    choices = []
    for t, alias in zip(tags, aliases):
        label = labels[('HBP' if t in 'HBP' else 'WND').index(t)]
        choices.append([alias,draft(t,title).split('\n',1)[1],model+' · '+label])
    rows.append(['第'+i+'组 · '+title,choices])

page = """<!doctype html><html lang="zh-Hans"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>江湖两件事 · 匿名选稿</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f3f0e6;color:#183633;font:16px/1.85 "Microsoft YaHei",sans-serif}main{max-width:1530px;margin:auto;padding:34px 4vw 80px}
h1,h2{font-family:STSong,SimSun,serif;margin:4px 0}h1{font-size:clamp(30px,4vw,48px)}h2{font-size:25px}small{color:#506965}summary,a{color:#21615a;cursor:pointer}
nav,footer,.choices{display:flex;flex-wrap:wrap;gap:10px;margin:18px 0}button{background:#fffdf8;padding:9px 15px;border:1px solid #819693;color:#183633;font:inherit;cursor:pointer;border-radius:5px}
button[aria-pressed=true]{background:#174b44;color:white}button:focus-visible,button:hover{outline:2px solid #b85332;outline-offset:2px}
section{display:grid;gap:18px;grid-template-columns:repeat(3,minmax(0,1fr))}article{background:#fffdf9;border-top:4px solid #2f6158;padding:20px 23px;box-shadow:0 4px 15px #2b331c09}article b{color:#a43b1a;font-size:14px}p{margin:8px 0 14px}aside{background:#e5e7da;padding:15px 20px;margin:12px 0}#brief{white-space:pre-line;max-width:840px}
.choices{margin:8px 0}.choices button{font-size:14px;padding:6px 12px}footer{align-items:center;justify-content:space-between}
@media(max-width:980px){section{grid-template-columns:1fr}main{max-width:700px}}@media(max-width:540px){nav{display:grid;grid-template-columns:1fr 1fr}article{padding:17px}}
</style><main>
<small>CGame　／　策划研究　·　武侠短篇</small><h1>江湖两件事</h1>
<p>每组三份原稿。先挑你最想玩的，再挑一份你觉得能照着做的。可以多选或跳过。</p>
<details><summary>查看原委托</summary><div id="brief"></div></details>
<nav aria-label="选稿组别"></nav><section></section>
<footer><button id="show">揭晓全部分组</button><small>选择只保留在本页，刷新即清空。</small></footer>
<div id="report" aria-live="polite"></div></main>
<script>
const rows=ROWS, brief=BRIEF, picks=rows.map(()=>[new Set(),new Set()]),names=['想玩','能照做'];
let index=0,show=false;
const $=s=>document.querySelector(s);
$('#brief').textContent=brief;
function el(parent,tag,text){let e=document.createElement(tag);e.textContent=text;parent.append(e);return e}
function btn(parent,text,on,act){let b=el(parent,'button',text);b.setAttribute('aria-pressed',on);b.onclick=()=>act(b)}
function report(){
 let r=$('#report');r.replaceChildren();
 if(!show)return;
 rows.forEach(([title,items],i)=>{
 let a=el(r,'aside',title);
 items.forEach(([alias,_,label])=>el(a,'div',alias+'　'+label+'　'+names.filter((n,j)=>picks[i][j].has(alias)).join('、')))
 });
 el(r,'a','看评审分歧和实际检索记录').href='README.md';
}
function render(){
 const nav=$('nav'),body=$('section');nav.replaceChildren();body.replaceChildren();
 rows.forEach(([title],i)=>btn(nav,title,index===i,()=>{index=i;render();nav.children[i].focus()}));
 rows[index][1].forEach(([alias,story,group])=>{
 const a=el(body,'article','');el(a,'h2',alias);if(show)el(a,'b',group);
 story.split(/\\n+/).forEach(p=>el(a,'p',p));
 const c=el(a,'div','');c.className='choices';
 names.forEach((n,j)=>{let s=picks[index][j];btn(c,n,s.has(alias),b=>{
 if(s.has(alias))s.delete(alias);else s.add(alias);
 b.setAttribute('aria-pressed',s.has(alias));report()
 })})
 }); report()
}
$('#show').onclick=()=>{show=!show;$('#show').textContent=show?'收起分组':'揭晓全部分组';render()};render()
</script></html>"""
def js(obj):
    return json.dumps(obj,ensure_ascii=False).replace('<',r'\u003c')
(P/'read.html').write_text(page.replace('ROWS',js(rows)).replace('BRIEF',js(base.read(P/'brief.md'))),encoding='utf8')
