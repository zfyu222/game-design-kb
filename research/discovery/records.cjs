// 本地汇总自愿交来的初见记录。只读指定文件，绝不输出选填文字。
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const {isDeepStrictEqual} = require('node:util');
const m = require('../../project/whistle/trial-model.js');

function inventory() {
  return {
    runs:0, finish:0, stop:0, ended:0, clause:0, linFirst:0,
    heBefore:0, bothBefore:0, sentLater:0, withText:0,
    first:{find:0, north:0, hand:0, flag:0, dusk:0, none:0}
  };
}
function count(rows, codes) {
  const starts = codes===undefined ? null : new Set();
  if(starts) {
    for(const code of codes) {
      m.groupFor(code);
      if(starts.has(code.toLowerCase())) throw new Error('开始表内局号重复，先核对抄写、重开或碰号');
      starts.add(code.toLowerCase());
    }
  }
  const groups = {A:inventory(),B:inventory()};
  const seen = new Map(), tickets = new Set();
  if(starts){
    for(const g of Object.values(groups)) g.starts=0;
    for(const code of starts) groups[m.groupFor(code)].starts++;
  }
  let repeats = 0;
  for (const row of rows) {
    const x = m.check(row);
    const prior = seen.get(row.run);
    if (prior) {
      if (!isDeepStrictEqual(prior,row)) throw new Error('同一编号有不同文件。请先核对获准保留的那一份');
      repeats++;
      continue;
    }
    const code=row.run.slice(0,8);
    if (tickets.has(code)) throw new Error('不同记录撞局号，不能合并');
    if (starts && !starts.has(code)) throw new Error('有记录不在开始表内，请核对是否来自同一轮');
    tickets.add(code);
    seen.set(row.run,row);
    const g=groups[row.group];
    g.runs++;
    g[row.status]++;
    g.ended += Number(x.state.closed);
    g.first[x.first||'none']++;
    g.linFirst += Number(x.moves[0]==='lin');
    g.clause += Number(x.cue!==null);
    g.heBefore += Number(x.before.includes('he'));
    g.bothBefore += Number(x.before.includes('he') && x.before.includes('lin'));
    g.sentLater += Number(x.first==='find' && x.moves.some(k=>k==='flag'||k==='hand'));
    g.withText += Number(Boolean(row.answers?.intent?.trim()));
  }
  return {groups,repeats};
}
function describe({groups,repeats}) {
  const tracked=groups.A.starts!==undefined;
  const lines=[tracked?'按给定开始表核对局数。重复游玩、撤回或漏抄请人工核实。':'只数收到的不同记录。同一人可有多局，未交文件的人数未知。','同编号且内容相同的额外文件　'+repeats];
  for(const [key,g] of Object.entries(groups)) {
    const f=g.first;
    lines.push(
      '组 '+key+(tracked?'　开始表 '+g.starts+' 局，未收记录 '+(g.starts-g.runs)+' 局。':'')+'　收到 '+g.runs+' 局，完成回顾 '+g.finish+'，中途停止 '+g.stop+'，合计已选暮钟 '+g.ended,
      '　第一步找林岚 '+g.linFirst+'，页面给过本组措辞 '+g.clause+'，首次关键行动前（或停止时）问过禾青 '+g.heBefore+'，问过两人 '+g.bothBefore,
      '　首次关键行动／找哨 '+f.find+'，北行 '+f.north+'，递单 '+f.hand+'，举旗 '+f.flag+'，暮钟 '+f.dusk+'，尚无 '+f.none,
      '　先找哨又派人 '+g.sentLater+'，附有第一问文字 '+g.withText);
  }
  lines.push('给过一句话不证明读懂。第一次追问后的行动另作解释，不能据此估计发现率或意愿。');
  return lines.join('\n');
}
function collect(names,allowEmpty=false) {
  const paths=[];
  for(const name of names) {
    if(fs.statSync(name).isDirectory()){
      const entries=fs.readdirSync(name,{withFileTypes:true})
        .filter(f=>f.isFile() && f.name.toLowerCase().endsWith('.json'));
      if(!allowEmpty && !entries.length) throw new Error('给定目录没有 JSON 记录');
      for(const item of entries) paths.push(path.join(name,item.name));
    } else paths.push(name);
  }
  if(!paths.length && !allowEmpty) throw new Error('用法　node records.cjs [--starts 开始表.txt] <记录目录或 JSON 文件>');
  return paths.map((file,i)=>{
    let row;
    try {row=JSON.parse(fs.readFileSync(file,'utf8').replace(/^\uFEFF/,''));}
    catch {throw new Error('第 '+(i+1)+' 份文件无法作为 JSON 读取');}
    try {m.check(row);}
    catch (e) {throw new Error('第 '+(i+1)+' 份记录有误。'+e.message);}
    return row;
  });
}
if (require.main===module) {
  try {
    const args=process.argv.slice(2);
    let starts;
    if(args[0]==='--starts') {
      if(!args[1]) throw new Error('请指定开始表文件');
      starts=fs.readFileSync(args[1],'utf8').trim().split(/\s+/).filter(Boolean);
      if(!starts.length) throw new Error('开始表为空');
      args.splice(0,2);
    }
    console.log(describe(count(collect(args,!!starts),starts)));
  }
  catch(e){console.error('未汇总。'+e.message);process.exitCode=1;}
}
module.exports={count,describe,collect};
