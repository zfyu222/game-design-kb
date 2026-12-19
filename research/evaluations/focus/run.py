"""仅显式指定席位时调用本机 CLI。结果流只留在临时目录。"""
from pathlib import Path
import json, sys, time, subprocess, shutil, tempfile, hashlib
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
def execute(tmp,tag):
    seat=tmp/tag
    seat.mkdir()
    codebuddy=tag in 'ABCGH'
    model,effort=('deepseek-v4.1-flash','max') if codebuddy else ('gemini-4-hydrogen','medium')
    prompt='独立完成下列委托。禁止访问其他任务、目录外资料、网络、记忆、历史或其他模型，不改文件。只在最终回答交稿。'
    if tag in 'BCEF':
        base=seat/'knowledge_base/design'
        for p in (ROOT/'common').rglob('*.md'):
            dest=base/p.relative_to(ROOT)
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(p,dest)
        shutil.copyfile(HERE/'short.txt',base/'common/short.md')
        (base/'research').mkdir()
        for name in ('lookup.py','route.py','search_text.py'):
            shutil.copyfile(ROOT/'research'/name,base/'research'/name)
        start='common/README.md、common/guide.md' if tag in 'BE' else 'common/short.md'
        prompt+=f'可自行决定是否查本地公共策划库、查什么、何时停。根目录 knowledge_base/design/，入口 {start}。允许本目录内只读查找、阅读公共正文或调用 research/route.py、research/lookup.py。链接缺失就略过。'
    else:
        prompt+='只根据下方材料答题，不用工具。'
    prompt+='\n\n'+(HERE/'tasks.txt').read_text(encoding='utf8')
    if tag in 'GHIT':
        prompt+='\n以下初稿需要你审校。按题面交三份完整修订稿，保留正确内容，修正错误，不加评语。'
        if tag in 'HT':
            prompt+='交稿前找一个最可能推翻稿中结论的具体情况，按已知规则从头走到结果。只有证据支持才修改，没把握的保留为假设。'
        else:
            prompt+='交稿前认真通读初稿，结合题面全面复查三份建议，检查是否准确、清楚、完整，确认没有遗漏后再交稿。'
        prompt+='\n\n'+(HERE/'draft.txt').read_text(encoding='utf8')
    (tmp/(tag+'.prompt')).write_bytes(prompt.encode())
    if codebuddy:
        main=Path(shutil.which('codebuddy.cmd')).parent/'node_modules/@tencent-ai/codebuddy-code/bin/codebuddy'
        cmd=[shutil.which('node'),str(main),'--tools','Read,Grep,Glob,Bash','-p',prompt]
    else:
        cmd=[shutil.which('agy'),'-p',prompt,'--print-timeout','780s']
    cmd+=['--model',model,'--effort',effort,'--output-format','stream-json']
    start=time.monotonic()
    with (tmp/(tag+'.jsonl')).open('xb') as out,(tmp/(tag+'.err')).open('xb') as err:
        result=subprocess.run(cmd,cwd=seat,stdout=out,stderr=err,stdin=subprocess.DEVNULL)
    meta=dict(code=result.returncode,seconds=round(time.monotonic()-start,1),model=model,effort=effort)
    (tmp/(tag+'.meta')).write_text(json.dumps(meta))
    print(tag,meta,flush=True)
if __name__=='__main__':
    assert sys.argv[2] in list('ABCDEFGHIT')
    execute(Path(sys.argv[1]),sys.argv[2])
