"""生成独立的作者任务，不内嵌专题或角色指引。"""
import tempfile,sys,json
sys.dont_write_bytecode=True
from desk import P,D,TAGS,OUT,files,read,goal,sha,Path
def commission(t):
    cmd=f'python -B {OUT}/desk.py {t}'
    access='本席只用下面的项目目标与委托，不查库，不执行取资料命令。'
    if t in 'QADS':
        access=f"""本席按正常项目入口工作。请先从仓库根目录执行 {cmd} read AGENTS.md 。项目目标正文已附在下方。其余工作资料自行按项目指引取用，不为交稿凑查询。本席的项目文件只通过以下命令读取，不直接访问文件。
{cmd} read 文件路径 [更多路径] （可用 "路径#标题"，使用仓库相对路径，简写时相对 knowledge_base/design）
{cmd} list [路径片段]"""
        if t in 'QA':
            access+='\n本席只有入口、项目目标、当前角色技能和常驻摘要，链接的扩展资料和其它命令未开放。'
        else:
            access+=f"""
{cmd} find 词 [路径片段]
{cmd} route 设计 "原话" （代替项目 route.py）
{cmd} lookup 词 [--read] （代替项目 lookup.py）
提供项目的策划文档与技能，历史评测档案不开放。不要用其它工具绕过此入口。"""
    jobs=['one.md','two.md'] if t in 'HQD' else ['two.md','one.md']
    return f"""独立匿名创作。只遵循本席的资料权限，不读取会话外的任务或其它作者文件，不上网、不使用其它模型。不要在稿中暴露你的身份、资料或检索情况。
{access}

{goal()}

下面是两个独立的原创提案委托，都未实装。每题给一份你愿意让团队先做的短稿，面向同事，说人话。按题目顺序合在同一个纯文本内，每题第一行只写排戏或路上，另起一行写稿，每题连题头最多500个非空白字符。

{read(P/jobs[0])}

{read(P/jobs[1])}

请只用文件写入工具写一次正文 {OUT}/{t}.txt 。随后从仓库根目录执行 {cmd} done ，按返回的交付说明完成交稿。除上述命令、正文和交付说明之外不作其它读写。"""
if __name__=='__main__':
    folder=Path(tempfile.mkdtemp(prefix='cg-open-'))
    print(folder)
    src={f:sha(read(P/f)) for f in ['protocol.md','one.md','two.md','desk.py','prepare.py','blind.py']}
    jobs={}
    for t in TAGS:
        v=commission(t)
        (folder/(t+'.txt')).write_text(v,encoding='utf8')
        jobs[t]=sha(v)
    with (P/'sealed.json').open('x',encoding='utf8') as f:
        json.dump(dict(sources=src,jobs=jobs,goal=goal(),files={n:sha(read(p)) for n,p in files(True).items()},
                       routes={n:sha(read(D/'research'/n)) for n in ['route.py','lookup.py']}),f,indent=2,ensure_ascii=False)
