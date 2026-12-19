"""用临时副本检查四卷切换、键鼠、回退、重访、结局和窄屏。"""
from pathlib import Path
from tempfile import TemporaryDirectory
from shutil import which
import subprocess
import sys
chrome=next((str(path) for path in (
    which('chromium'),which('google-chrome'),which('chrome'),
    r'C:\Program Files\Google\Chrome\Application\chrome.exe',
    r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
) if path and Path(path).is_file()),None)
if not chrome:
    sys.exit('找不到 Chrome 或 Edge')
test="""<script>
const check=b=>{if(!b)throw Error("failed")};
const key=k=>document.dispatchEvent(new KeyboardEvent('keydown',{key:k}));
const names=Object.keys(books);
check(names.length===4);
for (const name of names){
 select.value=name;select.onchange();
 check(current().steps.length===0);
 $('#sleep').click();check(current().morning&&$('#dialog').textContent);
 $('#undo').click();check(!current().morning);
 pins.A.click();key('Escape');check(!current().person);
 for(const id of Object.keys(cast)){
  pins[id].click();check(current().person===id);
  if (!available(books[name],current().steps).some(x=>x[0]===id)) continue;
  const count=current().steps.length;
  if(id==='A')key('1');else $('#choices button').click();
  check(current().steps.length===count+1);
  const result=$('#dialog').textContent;
  pins[id].click();check($('#dialog').textContent===result);
  check(!$('#choices em'));
  check(document.body.scrollWidth<=innerWidth);
 }
 $('#debug').open=true;check($('#links strong'));
 $('#sleep').click();check(current().morning&&pins.A.disabled);
 $('#undo').click();check(!current().morning);
}
for (const name of names){
 select.value=name;select.onchange();check(current().steps.length>0);
 const before=current().steps.length;$('#undo').click();
 check(current().steps.length===before-1);
 $('#reset').click();check(current().steps.length===0);
}
function path(name,steps) {
 select.value=name;select.onchange();$('#reset').click();
 for(const k of steps.split(' ')){
  pins[k[0]].click();
  const button=[...document.querySelectorAll('#choices button')].find(b=>b.lastChild.textContent===books[name].options[k][1]);
  check(button);button.click();
 }
 $('#sleep').click();return $('#dialog').textContent
}
check(path('松','C2 D3 E2 B4').includes('冷汤'));
check(path('松','C2 D3 E2 F4').includes('讨醒木'));
check(path('竹','F2 E4 A3 B4').includes('香烟'));
$('#trail').value='松 C2 D3 E2';$('#go').click();check(current().steps.length===3);
$('#trail').value='松 C2 D3 E2 B4 F4';$('#go').click();check(current().steps.length===3&&$('#notice').textContent);
document.title='OK'+innerWidth;
</script>"""
retry="""<script>
const check=b=>{if(!b)throw Error('failed')};
function change(name){select.value=name;select.onchange()}
function act(id){
 const msg=books[select.value].options[id][1];
 const b=[...document.querySelectorAll('#choices button')].find(b=>b.lastChild.textContent===msg);
 check(b);b.click()
}
check(!$('#choices em')&&$('#state').textContent==='已办 2 / 6');
change('兰改');check($('#state').textContent==='已办 1 / 6');
act('B4');pins.E.click();check(!$('#choices').textContent.includes('油纸信'));
$('#sleep').click();check($('#dialog').textContent.includes('取回父亲的旧剑'));
$('#undo').click();$('#undo').click();pins.E.click();act('E3');
pins.B.click();check(!$('#choices em'));pins.A.click();act('A1');pins.B.click();act('B2');
$('#reset').click();pins.B.click();act('B1');check(!$('#choices em')&&!pins.B.classList.contains('done'));
pins.F.click();act('F1');pins.B.click();act('B4');check(pins.B.classList.contains('done'));
change('梅原');act('A2');$('#sleep').click();check($('#dialog').textContent.includes('到底没去'));
change('梅改');check($('#choices').textContent.includes('劝他今晚去客栈谈谈'));act('A3');
$('#sleep').click();check($('#dialog').textContent.includes('两人说到日头红'));
check(document.body.scrollWidth<=innerWidth);
document.title='OK'+innerWidth;
</script>"""
def run(page,script,tmp):
    f=Path(tmp)/'test.html'
    html=Path(__file__).with_name(page).read_text(encoding='utf8')
    f.write_text(html.replace('</html>',script+'</html>'),encoding='utf8')
    for width in (520,1440):
        proc=subprocess.run([chrome,'--headless','--disable-gpu','--no-first-run','--disable-background-networking',
              '--user-data-dir='+tmp+'/profile','--window-size='+str(width)+',960','--dump-dom',f.as_uri()],
              capture_output=True,timeout=30)
        assert b'<title>OK' in proc.stdout,proc.stderr[-350:]
        print(page,proc.stdout.split(b'<title>')[1].split(b'</title>')[0].decode())

for page,script in [('play.html',test),('retry.html',retry)]:
    with TemporaryDirectory() as tmp:
        run(page,script,tmp)
