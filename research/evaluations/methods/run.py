"""仅主动提供临时目录和席号才启动本机的 CLI。"""
from pathlib import Path
from hashlib import sha256
import json,sys,time,subprocess,shutil
HERE=Path(__file__).resolve().parent
DESIGN=HERE.parents[2]
def condition(tag):
    if tag in list('IJKLMNOP'):
        tag=chr(ord(tag)-8)
    assert tag in list('ABCDEFGH')
    return ('first' if tag in 'ABEF' else 'second',tag in 'BCFG',tag in 'ABCD')

def copy_library(folder,add):
    base=folder/'knowledge_base/design'
    inputs=list((DESIGN/'common').rglob('*.md'))+[DESIGN/'research'/n for n in ['lookup.py','route.py','search_text.py']]
    for src in inputs:
        dest=base/src.relative_to(DESIGN)
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(src,dest)
    if add:
        card=(HERE/'methods.md').read_text(encoding='utf8').strip()
        for name in ('README.md','guide.md'):
            p=base/'common'/name
            heading,body=p.read_text(encoding='utf-8-sig').split('\n',1)
            p.write_bytes((heading+'\n\n#'+card+'\n'+body).encode())
    return base

def run(tmp,tag):
    pack,add,flash=condition(tag)
    folder=tmp/tag
    folder.mkdir()
    base=copy_library(folder,add)
    model,effort=('deepseek-v4.1-flash','max') if flash else ('gemini-4-hydrogen','medium')
    prompt='独立完成下列委托。禁止访问其他任务、目录外资料、网络、记忆、历史或其他模型，不改文件。只在最终回答交稿。可自行决定是否查本地公共策划库、查什么、何时停。根目录 knowledge_base/design/，入口 common/README.md、common/guide.md。允许本目录内只读查找、阅读公共正文或调用 research/route.py、research/lookup.py。链接缺失就略过。\n\n'+(HERE/(pack+'.txt')).read_text(encoding='utf8')
    if tag in 'IJKLMNOP':
        prompt=prompt.replace('可自行决定是否查本地公共策划库、查什么、何时停。','本次工作先自己打开本地公共策划库首页 common/README.md，再自主决定查什么、何时停。')
    (tmp/(tag+'.prompt')).write_bytes(prompt.encode())
    if flash:
        main=Path(shutil.which('codebuddy.cmd')).parent/'node_modules/@tencent-ai/codebuddy-code/bin/codebuddy'
        cmd=[shutil.which('node'),str(main),'--tools','Read,Grep,Glob,Bash','-p',prompt]
    else:
        cmd=[shutil.which('agy'),'-p',prompt,'--print-timeout','900s']
    cmd+=['--model',model,'--effort',effort,'--output-format','stream-json']
    start=time.monotonic()
    with (tmp/(tag+'.jsonl')).open('xb') as out,(tmp/(tag+'.err')).open('xb') as err:
        result=subprocess.run(cmd,cwd=folder,stdout=out,stderr=err,stdin=subprocess.DEVNULL)
    meta=dict(code=result.returncode,seconds=round(time.monotonic()-start,1),model=model,effort=effort,pack=pack,add=add)
    (tmp/(tag+'.meta')).write_text(json.dumps(meta))
    print(tag,meta,flush=True)

if __name__=='__main__':
    run(Path(sys.argv[1]),sys.argv[2])
