"""从本目录显式执行 python -B trial.py 临时目录 席号序列。临时目录须在仓库以外。"""
from pathlib import Path
import json, sys, subprocess, shutil, time
from concurrent.futures import ThreadPoolExecutor
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'methods'))
from run import copy_library
from extract import digest
# 轮换条件，F / H 各自同题序的三席在同一行
seats={'ABC':('F',False,'opc'),'DEF':('H',False,'pco'),
       'GHI':('F',True,'cpo'),'JKL':('H',True,'ocp')}
def config(k):
    return next((m,r,s[g.index(k)]) for g,(m,r,s) in seats.items() if k in g)
def prepare(tmp,k):
    brand,rev,v=config(k)
    folder=tmp/k
    folder.mkdir()
    if v!='c':
        base=copy_library(folder,False)
        if v=='p':
            core=base/'common/core.md'
            link='人物能说这句话吗？先想他怎么知道的，再看[人物先走或没传到时怎么演](topics/agency/patterns.md#人能不能照这个剧本演完)。'
            core.write_bytes(core.read_text(encoding='utf8').replace('## L1',link+'\n\n## L1').encode())
            page=base/'common/topics/agency/patterns.md'
            page.write_bytes(page.read_text(encoding='utf8').replace('## 还能不能达成目标',(HERE/'sample.md').read_text(encoding='utf8').strip()+'\n\n## 还能不能达成目标').encode())
    brief,*tasks=(HERE/'tasks.txt').read_text(encoding='utf8').strip().split('\n\n')
    access='本席闭卷。只使用下列题面，不读取文件或调用工具。' if v=='c' else '按项目惯例，先自行打开 knowledge_base/design/common/core.md，再自己决定查什么、何时停。只允许在本目录查阅公共策划库。允许只读检索，如链接缺失可跳过。'
    prompt='独立作答，禁止访问其他任务、外部资料、网络、历史、记忆或模型，不写文件，最终回复只交正文。'+access+'\n\n'+'\n\n'.join([brief]+(tasks[::-1] if rev else tasks))
    (tmp/(k+'.prompt')).write_bytes(prompt.encode())
    return prompt
def run(pair):
    tmp,k=pair
    brand,rev,v=config(k)
    prompt=prepare(tmp,k)
    if brand=='F':
        model,effort='deepseek-v4.1-flash','max'
        main=Path(shutil.which('codebuddy.cmd')).parent/'node_modules/@tencent-ai/codebuddy-code/bin/codebuddy'
        cmd=[shutil.which('node'),str(main),'--tools','Read,Grep,Glob','-p',prompt]
    else:
        model,effort='gemini-4-hydrogen','medium'
        cmd=[shutil.which('agy'),'-p',prompt,'--print-timeout','900s']
    cmd+=['--model',model,'--effort',effort,'--output-format','stream-json']
    start=time.monotonic()
    with (tmp/(k+'.jsonl')).open('xb') as out,(tmp/(k+'.err')).open('xb') as err:
        rc=subprocess.run(cmd,cwd=tmp/k,stdout=out,stderr=err,stdin=subprocess.DEVNULL,timeout=960).returncode
    meta=dict(code=rc,seconds=round(time.monotonic()-start,1),model=model,effort=effort,reverse=rev,condition=v)
    (tmp/(k+'.meta')).write_text(json.dumps(meta))
    print(k,meta,flush=True)
if __name__=='__main__':
    tmp=Path(sys.argv[1]).resolve()
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(run,[(tmp,k) for k in sys.argv[2]]))
