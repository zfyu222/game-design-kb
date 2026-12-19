"""隔离目录下用本机 CLI 运行一席。原始日志只写入本机临时目录。"""
import json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
DESIGN = HERE.parents[2]
def prepare(root, seat):
    folder = root / seat
    folder.mkdir(parents=True, exist_ok=False)
    source = (HERE / 'tasks.txt').read_text(encoding='utf-8').strip().split('\n\n')
    assert len(source)==4
    mode, model, effort, reverse = json.loads((root/'settings.json').read_text(encoding='utf8'))[seat]
    if reverse:
        source[1:] = reversed(source[1:])
    prompt = '独立完成下方三个游戏委托。只用本题允许的材料。不查网络、其他任务、外部目录、记忆或其他模型，不改文件，只在最终回答交稿。'
    if mode=='open':
        base = folder / 'knowledge_base/design'
        for p in (DESIGN/'common').rglob('*.md'):
            dest=base / p.relative_to(DESIGN)
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(p,dest)
        (base/'research').mkdir()
        for name in ('lookup.py','route.py','search_text.py'):
            shutil.copyfile(DESIGN/'research'/name,base/'research'/name)
        prompt+='可自行决定要不要查本地公共策划库、查什么、什么时候停。入口 knowledge_base/design/common/README.md 和 common/guide.md（相对同一设计目录），可在本目录内只读查找、阅读公共正文或运行 knowledge_base/design/research/route.py 和 lookup.py。资料仅限本目录已有文件，缺失的链接略过。'
    else:
        prompt+='仅根据题面独立作答，不读文件，不使用工具。'
    prompt+='\n\n'+'\n\n'.join(source)
    (root/(seat+'.prompt')).write_text(prompt,encoding='utf8')
    if model.startswith('deepseek'):
        main=Path(shutil.which('codebuddy.cmd')).parent/'node_modules/@tencent-ai/codebuddy-code/bin/codebuddy'
        cmd=[shutil.which('node'),str(main),'--tools','Read,Grep,Glob,Bash','-p',prompt]
    else:
        cmd=[shutil.which('agy'),'-p',prompt,'--print-timeout','360s']
    cmd+=['--model',model,'--effort',effort,'--output-format','stream-json']
    return folder,cmd

def run(root,seat):
    folder,cmd=prepare(root,seat)
    start=time.monotonic()
    with (root/(seat+'.jsonl')).open('xb') as out,(root/(seat+'.err')).open('xb') as err:
        task=subprocess.run(cmd,cwd=folder,stdout=out,stderr=err,stdin=subprocess.DEVNULL,timeout=420)
    meta=dict(code=task.returncode,seconds=round(time.monotonic()-start,1))
    (root/(seat+'.meta')).write_text(json.dumps(meta))
    print(seat,meta,flush=True)

if __name__=='__main__':
    run(Path(sys.argv[1]),sys.argv[2])
