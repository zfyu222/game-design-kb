// 生成独立排演页，内嵌原版换岗、渡板和交簿规则。文件名含内容摘要。
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const {createHash} = require('node:crypto');
const assert = require('node:assert/strict');
const source = path.resolve(__dirname,'../../project/tide');
const out = path.resolve(__dirname,'../../../../exports');
const read = file => fs.readFileSync(path.join(source,file),'utf8').replaceAll('\r\n','\n');
const digest = (s,as='base64') => createHash('sha256').update(s).digest(as);
const css=[], js=[];
const html=read('index.html')
  .replace(/<link rel="stylesheet" href="([\w.-]+\.css)">/g,(_,f)=>{css.push(f);return '';})
  .replace(/<script src="((?:\.\.\/(?:whistle|ferry|return)\/)?[\w.-]+\.js)" defer><\/script>/g,(_,f)=>{js.push(f);return '';});
assert.deepEqual(css,['style.css']);
assert.deepEqual(js,['../whistle/rules.js','../ferry/ledger.js','../return/story.js','story.js','play.js']);
const styles=css.map(read).join('\n');
const scripts=js.map(read).join('\n');
assert(!/<\/style/i.test(styles) && !/<\/script/i.test(scripts));
const single=html
  .replace("style-src 'self'", "style-src 'sha256-"+digest(styles)+"'")
  .replace("script-src 'self'", "script-src 'sha256-"+digest(scripts)+"'")
  .replace('</head>',()=>'<style>'+styles+'</style>\n</head>')
  .replace('</body>',()=>'<script>'+scripts+'</script>\n</body>');
assert(single.includes("connect-src 'none'") && !/<(?:script|link)\b[^>]+(?:src|href)=/i.test(single));
fs.mkdirSync(out,{recursive:true});
const file=path.join(out,'帮阿棠拓字-'+digest(single,'hex').slice(0,8)+'.html');
if (fs.existsSync(file)) assert.equal(fs.readFileSync(file,'utf8'),single,'已有同名文件，未覆盖');
else fs.writeFileSync(file,single,{flag:'wx'});
console.log(file);
