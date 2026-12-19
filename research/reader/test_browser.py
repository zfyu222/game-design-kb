"""用临时浏览器配置打开本地页面，不接触日常浏览器。"""
from pathlib import Path
import shutil
import subprocess
import tempfile
import sys

root=Path(__file__).resolve().parents[2]
test=r"""
<script>
(() => {
  const $=id=>document.getElementById(id);
  function check(val,why) {if(!val) throw Error(why);}
  function openPage(ref) {
    location.hash=ref;
    dispatchEvent(new Event("hashchange"));
    check($("article").querySelector("h1"),ref);
    check(document.documentElement.scrollWidth<=innerWidth,"宽度 "+ref);
    check($("article").innerText.trim().length>30,"正文 "+ref);
    for(const a of $("article").querySelectorAll("a")) {
      check(!a.href.startsWith("javascript:"),"协议");
      if(a.hash.startsWith("#topics/")) check(a.target!=="_blank",a.href);
    }
  }
  try {
    check($("catalog").children.length===60,"课数");
    const lessons=new Set(STUDY.courses.map(c=>c.ref));
    for (const ref of Object.keys(STUDY.pages)) if(!lessons.has(ref)) openPage(ref);
    for (const c of STUDY.courses) {
      openPage(c.ref);
      check($("where").textContent.includes(c.n) && $("refs").children.length>=2,c.ref);
      check($("catalog").querySelector("[aria-current]").hash==="#"+c.ref,"选中");
    }
    $("save").click(); $("only").click();
    check($("catalog").querySelectorAll("a").length===1,"收藏");
    $("only").click(); $("save").click();
    $("search").value="26"; $("search").dispatchEvent(new Event("input"));
    check($("catalog").querySelector("small").textContent==="26","课号");
    $("search").value="玩家"; $("search").dispatchEvent(new Event("input"));
    check($("catalog").querySelector("small"),"搜索");
    $("search").value=""; $("section").value="4"; $("section").dispatchEvent(new Event("change"));
    check($("catalog").children.length===11,"分组");
    openPage("learn.md#按编号找课");
    check($("s-按编号找课"),"锚点");
    document.body.textContent="READER_OK "+Object.keys(STUDY.pages).length;
  } catch(e) {document.body.textContent="READER_ERROR "+String(e);}
})();
</script>
"""
if __name__=="__main__":
    chrome=sys.argv[1] if len(sys.argv)>1 else next((shutil.which(b) for b in ("chrome","chromium","google-chrome") if shutil.which(b)),r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    html=(root/'study.html').read_text(encoding="utf8").replace('</body>',test+'</body>')
    with tempfile.NamedTemporaryFile(dir=root,suffix=".html",delete=False) as f:
        name=Path(f.name)
        f.write(html.encode())
    try:
        for size in ("1360,850","390,844"):
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as user:
                out=subprocess.run([chrome,'--headless','--no-first-run','--disable-gpu','--disable-background-networking',
                      '--user-data-dir='+user,'--window-size='+size,'--dump-dom',name.as_uri()],
                      check=True,capture_output=True,timeout=75).stdout.decode('utf8')
                assert '<body>READER_OK ' in out,out[-460:]
                print(size,out.split('<body>')[1].split('<')[0])
    finally:
        name.unlink()
