import sys,tempfile,json
from pathlib import Path
sys.dont_write_bytecode=True
from review import digest,P
def read(file):
    return (P/file).read_text(encoding='utf-8-sig').strip()
def task(t):
    d=P.relative_to(P.parents[4]).as_posix()
    return f"""独立匿名闭卷策划交付。禁止列目录、读取项目和其它文件、查技能、联网、执行额外程序或用其它模型。只用任务单，项目目标和所需知识已提供。只做以下三步，原稿和终稿分开，未获复查材料前不要写终稿。
1. 从委托和旧表做出完整初稿。用文件写入工具只写 {d}/{t}1.json ，UTF-8 JSON，禁止代码围栏。
2. 从仓库根目录运行且只运行一次 python -B {d}/review.py {t} ，将自动记录初稿并显示一次复查材料。不能使用其他命令来检查。
3. 根据复查结果自行决定是否修正。用文件写入工具把最终完整表写到 {d}/{t}2.json ，哪怕没有变化也写全，不改初稿。以上两份稿之外不写其他文件。完成后只报告交稿。

策划工作提示
改交互时，按项目支持的输入方式各自走到底。能用键盘开始，也要说清只用键盘如何办完。再试一次只问就走，检查台词、提示和实际后果是否一致。

{read('brief.md')}

旧表
{read('old.json')}"""
if __name__=='__main__':
    folder=Path(tempfile.mkdtemp(prefix='cg-lamp-'))
    print(folder)
    sealed={name:digest(read(name)) for name in ('protocol.md','brief.md','old.json','walk.py','review.py','prepare.py','score.py')}
    for t in 'GRPL':
        v=task(t)
        (folder/(t+'.txt')).write_text(v,encoding='utf8')
        sealed[t]=digest(v)
    with (P/'sealed.json').open('x',encoding='utf8') as f:
        json.dump(sealed,f,indent=2)
