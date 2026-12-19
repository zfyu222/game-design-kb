"use strict";
(() => {
  const {courses, pages} = window.STUDY;
  const $ = id => document.getElementById(id);
  const root = new URL("common/", location.href).href;
  const esc = s => s.replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;").replaceAll('"',"&quot;");
  const local = "cgame.study.saved.v1";
  let saved = new Set(), only = false, current, ref;
  const temporary = () => $("storage").textContent = " 浏览器未开放本地储存，收藏只在本次打开有效。";
  try { saved = new Set(JSON.parse(localStorage.getItem(local) || "[]")); }
  catch { temporary(); }

  function link(url, title, cls="") {
    let target;
    try { target = new URL(url, location.href); } catch { return esc(title); }
    if (!["file:", "https:", "http:"].includes(target.protocol)) return esc(title);
    const file = target.href.split("#")[0];
    if (file.startsWith(root) && Object.hasOwn(pages,file.slice(root.length)))
      return '<a href="#'+esc(file.slice(root.length)+target.hash)+'">'+esc(title)+'</a>';
    return '<a class="'+cls+'" href="'+esc(target.href)+'" target="_blank" rel="noopener">'+esc(title)+'</a>';
  }
  function inline(s) {
    const tags = /\[([^\]]+)\]\(([^)]+)\)|\*\*(.+?)\*\*|\x60([^\x60]+)\x60/g;
    let out="", pos=0;
    for (const m of s.matchAll(tags)) {
      out += esc(s.slice(pos,m.index));
      if (m[1]) out += link(new URL(m[2],root+ref).href,m[1]);
      else out += m[3] ? "<strong>"+inline(m[3])+"</strong>" : "<code>"+esc(m[4])+"</code>";
      pos=m.index+m[0].length;
    }
    return out+esc(s.slice(pos));
  }
  const slug = s => s.toLowerCase().replace(/\s+/g,"-").replace(/[^\p{L}\p{N}_-]/gu,"");
  function render(md) {
    const lines = md.split("\n");
    let out="", list="", fence=false;
    for (let i=0;i<lines.length;i++) {
      const line=lines[i].trim();
      if (/^\x60{3}/.test(line)) { out+=fence?"</pre>":"<pre>"; fence=!fence; continue; }
      if (fence) { out+=esc(lines[i])+"\n"; continue; }
      const kind = /^[-*] /.test(line)?"ul":/^\d+\. /.test(line)?"ol":"";
      if (list!==kind) {
        if (list) out+="</"+list+">";
        if (kind) out+="<"+kind+">";
        list=kind;
      }
      if (!line) continue;
      const heading=line.match(/^(#{1,6}) (.*)/);
      if (heading) {
        const tag="h"+heading[1].length;
        out+="<"+tag+' id="s-'+slug(heading[2])+'">'+inline(heading[2])+"</"+tag+">";
      } else if (kind) out+="<li>"+inline(line.replace(/^(\d+\.|[-*]) /,""))+"</li>";
      else if (line.startsWith("|") && /^\|\s*:?-+/.test(lines[i+1]||"")) {
        const row=(s,tag)=>"<tr>"+s.trim().replace(/^\||\|$/g,"").split("|").map(cell=>"<"+tag+">"+inline(cell.trim())+"</"+tag+">").join("")+"</tr>";
        out+='<div class="scroll"><table><thead>'+row(line,"th")+"</thead><tbody>";
        i++;
        while ((lines[i+1]||"").startsWith("|")) out+=row(lines[++i],"td");
        out+="</tbody></table></div>";
      } else if (line.startsWith(">")) out+="<blockquote>"+inline(line.slice(1))+"</blockquote>";
      else if (line==="---") out+="<hr>";
      else out+="<p>"+inline(line)+"</p>";
    }
    return out+(list?"</"+list+">":"");
  }

  const index=courses.map(c=>({c, title:(c.title+" "+c.hint).toLowerCase(),
    body:c.pages.map(p=>pages[p]).join("\n").toLowerCase()}));
  function catalog() {
    const q=$("search").value.trim().toLowerCase(), section=+$("section").value;
    const parts=q.split(/\s+/);
    const found=index.filter(({c,title,body})=>
      (!only || saved.has(c.n)) && (!section || section===(c.n<20?1:c.n<40?2:c.n<50?3:4)) &&
      (/^\d+$/.test(q) ? +q===+c.n : parts.every(s=>title.includes(s)||body.includes(s))));
    if (q) found.sort((a,b)=>Number(b.title.includes(q))-Number(a.title.includes(q)));
    $("count").textContent=found.length+" / "+courses.length;
    $("catalog").innerHTML=found.map(({c})=>'<a href="#'+c.ref+'"'+(c===current?' aria-current="page"':'')+'><small>'+c.n+'</small><span>'+esc(c.title)+(saved.has(c.n)?" ★":"")+"</span></a>").join("") || "<p>没有符合条件的课程。试试更短的词，或取消筛选。</p>";
    $("only").setAttribute("aria-pressed",String(only));
    $("save").hidden=!current;
    const marked=current && saved.has(current.n);
    $("save").textContent=marked?"已收藏 · 取消":"收藏本课";
    $("save").setAttribute("aria-pressed",String(!!marked));
  }
  function display() {
    const [page,anchor]=location.hash.slice(1).split("#");
    ref=Object.hasOwn(pages,page)?page:"learn.md";
    current=courses.find(c=>c.pages.includes(ref));
    $("article").innerHTML=render(pages[ref]);
    const heading=$("article").querySelector("h1")?.textContent||ref;
    document.title=heading+" · 策划阅览室";
    $("where").textContent=current?"第 "+current.n+" 课 · "+current.title:"公共知识 · "+heading;
    let refs='<a href="common/'+esc(ref)+'" target="_blank" rel="noopener">原文</a>';
    if (current) {
      refs+=current.sources.map(([url,title])=>link(url,/依据|原文|来源/.test(title)?title:"依据 · "+title)).join("");
      refs+=current.labs.map(([url,title])=>link(url,title,"lab")).join("");
    }
    $("refs").innerHTML=refs;
    const i=courses.indexOf(current);
    const step=(c,caption)=>c?link(root+c.ref,caption+" "+c.n+" "+c.title):"";
    $("step").innerHTML=step(courses[i-1],"← 上一课")+step(courses[i+1],current?"下一课 →":"从这里开始 →");
    catalog();
    const selected=$("catalog").querySelector("[aria-current]");
    if(selected) $("catalog").scrollTop+=selected.getBoundingClientRect().top-$("catalog").getBoundingClientRect().top-32;
    let id="";
    try { id=slug(decodeURIComponent(anchor||"")); } catch {}
    if(id && $("s-"+id)) $("s-"+id).scrollIntoView();
    else if (page && matchMedia("(max-width:830px)").matches) document.querySelector(".paper").scrollIntoView();
    else scrollTo(0,0);
  }
  $("search").oninput=catalog;
  $("section").onchange=catalog;
  $("only").onclick=()=>{only=!only; catalog();};
  $("save").onclick=()=>{
    if (!current) return;
    if (saved.has(current.n)) saved.delete(current.n); else saved.add(current.n);
    try { localStorage.setItem(local,JSON.stringify([...saved])); } catch { temporary(); }
    catalog();
  };
  addEventListener("hashchange",display);
  display();
})();
