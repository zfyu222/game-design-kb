"""作者从项目真实文件中自选资料。不会因题目或作者自动检索内容。"""
import sys,json,hashlib,posixpath
from pathlib import Path
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parent
D=P.parents[2]
ROOT=P.parents[4]
OUT=P.relative_to(ROOT).as_posix()
TAGS='HQDFAS'
def read(f):
    return f.read_text(encoding='utf-8-sig').strip()
def sha(s):
    return hashlib.sha256(s.encode('utf8')).hexdigest()
def files(full):
    paths=[ROOT/'AGENTS.md',D/'common/core.md',ROOT/'.agents/skills/cgame-design/SKILL.md']
    if full:
        paths.extend(x for x in D.rglob('*.md') if 'evaluations' not in x.relative_to(D).parts)
        paths.extend((ROOT/'.agents/skills').glob('cgame-design*/SKILL.md'))
    return {p.relative_to(ROOT).as_posix():p for p in paths}
def goal():
    return '## 游戏设计目标'+read(D/'README.md').split('## 游戏设计目标',1)[1].split('\n## 当前玩法',1)[0].rstrip()
def lookup_request(t,args):
    cmd,*a=args
    if t in 'HF':raise ValueError("无资料权限")
    full=t in 'DS'
    docs=files(full)
    if cmd=='read':
        results=[]
        for spec in a:
            path,_,anchor=spec.partition('#')
            name=posixpath.normpath(path.replace('\\','/'))
            if name not in docs and ('knowledge_base/design/'+name) in docs:
                name='knowledge_base/design/'+name
            if name=='knowledge_base/design/README.md' and (anchor=='游戏设计目标' or not full):
                results.append(goal())
                continue
            if name not in docs:
                results.append('未开放或路径有误 '+name)
                continue
            v=read(docs[name])
            if anchor:
                lines=v.splitlines()
                i=next((i for i,x in enumerate(lines) if x.startswith('#') and x.lstrip('# ')==anchor),None)
                if i is None:
                    results.append('找不到小标题 '+anchor)
                    continue
                level=len(lines[i].split(' ',1)[0])
                j=next((j for j in range(i+1,len(lines)) if lines[j].startswith('#') and len(lines[j].split(' ',1)[0])<=level),len(lines))
                v='\n'.join(lines[i:j]).strip()
            results.append(name+'\n'+v)
        return '\n\n'.join(results)
    if cmd=='list':
        return '\n'.join(n for n in sorted(docs) if not a or a[0] in n) or '没有结果'
    if not full:raise ValueError("本席只开放基础入口")
    if cmd=='find':
        if not a: raise ValueError("提供搜索词")
        rows=[]
        for name,p in sorted(docs.items()):
            if len(a)>1 and a[1] not in name:continue
            for i,line in enumerate(read(p).splitlines(),1):
                if a[0].casefold() in line.casefold():rows.append(f"{name}:{i} {line[:170]}")
        return '\n'.join(rows[:30]) or '没有结果'
    sys.path.insert(0,str(D/'research'))
    if cmd=='route':
        from route import recommend
        n=int(a[a.index('-n')+1]) if '-n' in a else 3
        kind=a[0] if a[0] in ('设计','研究','评审') else '设计'
        v=a[1] if a[0]==kind else a[0]
        return '\n'.join(f"{k}（{'、'.join(words)}） common/{ref}\n{text}" for k,words,ref,text in recommend(kind,v,n)) or '没有匹配的专题'
    if cmd=='lookup':
        import lookup
        return lookup.lookup([x for x in a if x!='--read'],'--read' in a)
    raise ValueError("未知命令")
def main():
    t,cmd,*a=sys.argv[1:]
    assert t in tuple(TAGS)
    log=P/(t+'.jsonl')
    draft=P/(t+'.txt')
    if cmd=='done':
        v=read(draft)
        with (P/(t+'.sha')).open('x',encoding='utf8') as f:f.write(sha(v)+'\n')
        print(f'已封存，不能再改正文。请另写 {OUT}/{t}.note.txt。只写交稿说明，最多150字。若有材料直接影响了某项决定，标文件和成稿中能核对的做法。若无就写无。不要写思考过程，完成后仅报交稿。')
        return
    assert not draft.exists() and not (P/(t+'.sha')).exists()
    try: text=lookup_request(t,[cmd]+a)
    except (ValueError,IndexError,KeyError) as exc:text='调用失败 '+str(exc)
    with log.open('a',encoding='utf8') as f:
        f.write(json.dumps(dict(args=[cmd]+a,length=len(text),sha=sha(text)),ensure_ascii=False)+'\n')
    print(text)
if __name__=='__main__': main()
