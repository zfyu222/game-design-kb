"""显式提供空临时目录和席号才运行作者，不读取原始书库。"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json, subprocess, sys, shutil, time, re
HERE = Path(__file__).resolve().parent
DESIGN = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / 'methods'))
from run import copy_library
from extract import digest

SEATS = "ABCDEFGH"
def config(k):
    assert k in SEATS
    return k in 'ABEF', k in 'EFGH', k in 'BDEG'

def prepare(root,k):
    flash, reverse, extra = config(k)
    room=root/k
    room.mkdir()
    base=copy_library(room,False)
    def read(p):
        return p.read_text(encoding='utf-8-sig')
    def put(p,s):
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(s.encode())
    goals=read(DESIGN/'README.md').split('## 游戏设计目标\n',1)[1].split('\n## 当前玩法',1)[0]
    put(base/'README.md','## 游戏设计目标\n'+goals)
    instructions=read(DESIGN.parents[1]/'AGENTS.md').splitlines()
    entry=instructions[:3]+['- 可自由阅读[公共知识](knowledge_base/design/common/README.md)。']
    if extra:
        entry.append(next(s for s in instructions if '经验索引' in s).split('。')[0]+'。')
        db=DESIGN/'research/wiki'
        # 隔离盲评原件。索引只留问题、范围、状态和主条目，不复制审核日志。
        table=read(db/'index.md').split('| 问题 |',1)[1].split('## 历次判断')[0]
        # 只取试验前已有的四条，后续复盘不能泄露给作者。
        ids=['guard','jobs','message','stock']
        table='\n'.join(line for line in table.split('\n')
                        if '](cases/' not in line or any(f'](cases/{key}.md)' in line for key in ids))
        put(base/'research/wiki/index.md','# 经验索引\n\n| 问题 |'+table)
        for key in ids:
            page=db/'cases'/(key+'.md')
            body=re.sub(r'^\*\*依据\*\*.*$', '', read(page),flags=re.M)
            body=re.sub(r'\[([^\]]+)\]\(\.\./\.\./evaluations/[^)]+\)',r'\1',body)
            put(base/'research/wiki/cases'/page.name,body)
    put(room/'AGENTS.md','\n'.join(entry)+'\n')
    header,*tasks=read(HERE/'tasks.txt').strip().split('\n\n')
    assert len(tasks)==4
    prompt='独立完成下列委托。先自行读取本目录 AGENTS.md 和其中要求的项目目标、常驻摘要。其他资料自己决定查不查、查什么、何时停。仅允许只读查看本目录，缺失链接跳过，不访问其他目录、任务、模型、网络、历史或记忆，不改文件。最终回复只交作品。\n\n'
    prompt+='\n\n'.join([header]+(tasks[::-1] if reverse else tasks))
    put(root/(k+'.prompt'),prompt)
    return prompt

def launch(root,k,retry=False):
    flash,reverse,extra=config(k)
    if retry:
        assert not (root/(k+'.meta')).exists()
        prompt=(root/(k+'.prompt')).read_text(encoding='utf8')
        records=[json.loads(s) for s in (root/(k+'.jsonl')).read_text(encoding='utf8').splitlines() if s]
        assert not any(e['type']=='result' for e in records)
        assert not any(b.get('type')=='text' for e in records if e['type']=='assistant'
                       for b in e['message']['content'] if isinstance(b,dict))
        for suffix in ['.err','.jsonl']:
            previous=root/(k+suffix)
            if suffix=='.err' and not previous.exists():continue
            previous.rename(root/(k+'.timeout'+suffix))
    else:
        prompt=prepare(root,k)
    if flash:
        model,effort='deepseek-v4.1-flash','max'
        main=Path(shutil.which('codebuddy.cmd')).parent/'node_modules/@tencent-ai/codebuddy-code/bin/codebuddy'
        cmd=[shutil.which('node'),str(main),'--tools','Read,Glob,Grep','-p',prompt]
    else:
        model,effort='gemini-4-hydrogen','medium'
        cmd=[shutil.which('agy'),'-p',prompt,'--print-timeout','1000s']
    cmd+=['--model',model,'--effort',effort,'--output-format','stream-json']
    start=time.monotonic()
    with (root/(k+'.jsonl')).open('xb') as out,(root/(k+'.err')).open('xb') as err:
        rc=subprocess.run(cmd,cwd=root/k,stdin=subprocess.DEVNULL,stdout=out,stderr=err,timeout=1200).returncode
    meta=dict(code=rc,model=model,effort=effort,reverse=reverse,extra=extra,
              seconds=round(time.monotonic()-start,1),prompt=digest(root/(k+'.prompt')))
    if retry:meta['prior_timeout_seconds']=1200
    (root/(k+'.meta')).write_text(json.dumps(meta))
    print(k,meta,flush=True)

if __name__=='__main__':
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda k:launch(Path(sys.argv[1]).resolve(),k,'--retry-empty' in sys.argv),sys.argv[2]))
