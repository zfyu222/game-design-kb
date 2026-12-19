"""按课程问题查读。仅 build 生成离线阅读页使用的数据。"""
import argparse
from collections import Counter
from functools import lru_cache
import json
import os
import subprocess
from math import log
from pathlib import Path
import re
import sys
if __package__:
    from . import search_text, wiki, route
else:
    import search_text, wiki, route

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PUBLIC = ROOT / 'common'
OUTPUT = HERE / 'reader/catalog.js'
links = re.compile(r'\[([^\]]+)\]\(([^)]+)\)')

def read(path):
    return path.read_text(encoding='utf-8-sig')

def plain(s):
    return links.sub(r'\1',s).replace('**','').replace(chr(96),'').strip()

def courses():
    for n,title,ref in re.findall(r'(\d\d) \[([^\]]+)\]\((topics/[^/]+/README.md)\)',read(PUBLIC/'learn.md')):
        yield n,title,ref,''
    for group in ('revisit','choices','practice'):
        base=Path('topics')/group
        for line in read(PUBLIC/base/'README.md').splitlines():
            m=re.match(r'^(?:- |\| )(\d\d)(?:\s+| \| )\[([^\]]+)\]\(([^)]+\.md)\)(.*)$',line)
            if m:
                n,title,ref,hint=m.groups()
                yield n,title,(base/ref).as_posix(),hint.strip('　 ·|')

@lru_cache(maxsize=1)
def data():
    pages={p.relative_to(PUBLIC).as_posix():read(p) for p in sorted(PUBLIC.rglob('*.md'))}
    items=[]
    for n,title,ref,hint in courses():
        body=pages[ref]
        names=[ref]
        if int(n)<20:
            names.extend((Path(ref).parent/x).as_posix() for x in ['model.md','patterns.md','case.md'])
        sources={}
        labs={}
        for name in names:
            for label,target in links.findall(pages[name]):
                file,_,anchor=target.partition('#')
                if not file or ':' in file:continue
                dest=(PUBLIC/name).parent.joinpath(file).resolve()
                if not dest.is_relative_to(ROOT) or not dest.is_file():continue
                path=dest.relative_to(ROOT).as_posix()
                if anchor:path+='#'+anchor
                if dest.suffix=='.html':
                    labs.setdefault(path,label)
                if path.startswith('research/') and dest.suffix=='.md':
                    sources.setdefault(path,label)
        lead=next(plain(s) for s in body.splitlines() if len(s)>18 and not s.startswith(('#','[','|','-')))
        items.append(dict(n=n,title=title,hint=hint,lead=lead,ref=ref,pages=names,
                          sources=list(sources.items()),labs=list(labs.items())))
    assert [r['n'] for r in items]==[f'{n:02}' for n in range(1,61)]
    assert all(r['sources'] for r in items)
    return items,pages

@lru_cache(maxsize=1)
def index():
    items,pages=data()
    rows=[]
    count=Counter()
    for r in items:
        head=search_text.words(r['title']+' '+r['hint'])
        lines=[]
        unique=set(head)
        for name in r['pages']:
            for line in pages[name].splitlines():
                if line.startswith('[') or not line.strip():continue
                s=plain(line).strip('# |>-')
                ws=search_text.words(s)
                if ws:
                    lines.append((ws,s,name))
                    unique.update(ws)
        count.update(unique)
        rows.append((r,head,unique,lines))
    return rows,count

def find(query,limit=3):
    rows,count=index()
    if re.fullmatch(r'0?[1-9]|[1-5][0-9]|60',query.strip()):
        r=rows[int(query)-1][0]
        return [(r,r['ref'],r['lead'])]
    q=search_text.words(query)
    w={k:log((len(rows)+1)/(1+count[k])) for k in q}
    def value(tokens):
        return sum(w[k] for k in sorted(q & tokens))
    matches=[]
    for r,head,unique,lines in rows:
        if len(q & unique)<2 and not q & head:continue
        top,s,name=max(((value(tokens),s,name) for tokens,s,name in lines),key=lambda t:t[0])
        score=top+value(head)*1.25+value(unique)*0.25
        if score>0:matches.append((score,r,name,r['lead'] if s==r['title'] or len(s)<18 else s))
    return [(r,name,s) for score,r,name,s in sorted(matches,key=lambda t:-t[0])[:limit]]

def locate(query,limit=2,task=None):
    terms=list(route.recommend(task,query,limit)) if task else []
    seen=set()
    for key,_,ref,body in terms:
        yield key,ref,body,None
        seen.add(ref.partition('#')[0])
    remaining=limit-len(terms)
    if not remaining:return
    for r,name,s in find(query,limit):
        if seen.intersection(r['pages']):continue
        yield r['n']+' '+r['title'],name,s,r
        remaining-=1
        if not remaining:return

def local_results(query,task):
    root=Path(os.environ['LOCALAPPDATA'])/'CGame/design-research'
    python=root/'bge-zh-small/venv/Scripts/python.exe'
    if not python.is_file() or not (root/'qwen-local/rerank.gguf').is_file():
        raise FileNotFoundError('本地检索环境未安装')
    result=subprocess.run([python,'-B','-X','utf8',HERE/'semantic/local/query.py',root],
                          input=json.dumps([query,task]),capture_output=True,
                          encoding='utf8',check=True,timeout=150)
    return json.loads(result.stdout)


def ask(query,limit,task):
    # 精确指定的 ID、全称和课号不参与重排。locate 始终为纯规则入口，供候选生成使用。
    if (not query.strip() or re.fullmatch(r'0?[1-9]|[1-5][0-9]|60',query.strip())
            or route.exact_term(query,route.lookup.entries())):
        return list(locate(query,limit,task))
    try:
        hits=local_results(query,task)
        courses,pages=data()
        if len(hits)!=3 or len({row[0] for row in hits})!=3:
            raise ValueError('重排条数无效')
        source={name:r for r in courses for name in r['pages']}
        base=list(locate(query,3,task))
        terms={ref.partition('#')[0]:(key,ref,s,None)
               for key,ref,s,r in reversed(base) if r is None}
        selected=[]
        for name,title,text in hits:
            if name not in pages or not isinstance(title,str) or not isinstance(text,str):
                raise ValueError('重排结果无效')
            selected.append(terms.get(name,(title,name,text,source.get(name))))
        if base and base[0][1].partition('#')[0] not in {h[0] for h in hits}:
            selected[-1]=base[0]
        return selected[:limit]
    except (OSError,KeyError,TypeError,ValueError,IndexError,subprocess.SubprocessError) as exc:
        print(f'本地重排不可用（{type(exc).__name__}），已退回术语和课程查找。',file=sys.stderr)
        return list(locate(query,limit,task))


def summary(query,limit=2,experience=False,task=None,classic=False):
    lines=[]
    wanted=set()
    results=ask(query,limit,task) if task and not classic else locate(query,limit,task)
    for label,name,s,r in results:
        lines.append(f"{label}　common/{name}")
        lines.append(s[:128]+('…' if len(s)>128 else ''))
        if r:
            lines.append('课程依据 '+r['sources'][0][0])
            wanted.update('common/'+n for n in r['pages'])
        else:
            wanted.add('common/'+name.partition('#')[0])
    if experience:
        notes,history=wiki.load(ROOT)
        direct=[]
        for key,entry in notes.items():
            state,_=wiki.status(key,entry,history)
            if state not in ('已核对','有争议','候选'):continue
            tags=entry['keywords'].split()
            row=f"经验 [{state}] {entry['title']}　research/wiki/cases/{key}.md"
            if any(tag in query for tag in tags):
                direct.append(row)
            elif entry['primary'].partition('#')[0] in wanted:
                lines.append(row)
        lines=direct+lines
    return '\n'.join(lines) or '未匹配到课程。请查 common/guide.md 或按术语查 research/lookup.py。'

def payload():
    items,pages=data()
    obj=json.dumps(dict(courses=items,pages=pages),ensure_ascii=False,separators=(',',':'))
    return '// 由 research/desk.py build 从公共教材生成。\nwindow.STUDY='+obj.replace('<',r'\u003c')+';\n'

def verify():
    return OUTPUT.is_file() and read(OUTPUT)==payload()

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    subs=cli.add_subparsers(dest='mode',required=True)
    for cmd in ['check','build']:subs.add_parser(cmd)
    for mode in ['ask','find']:
        search=subs.add_parser(mode,help='本地混合检索' if mode=='ask' else '直接查课程')
        if mode=='ask':
            search.add_argument('--task',choices=route.PRIORITY,default='设计')
            search.add_argument('--classic',action='store_true',help='只查术语和课程，不启动本地模型')
        search.add_argument('query')
        search.add_argument('-n',type=int,choices=(1,2,3),default=3 if mode=='ask' else 2)
        search.add_argument('--cases',action='store_true',help='另列相关经验标题和状态，不自动展开案例')
    args=cli.parse_args()
    if args.mode in ('find','ask'):
        print(summary(args.query,args.n,args.cases,getattr(args,'task',None),getattr(args,'classic',False)))
    elif args.mode=='build':
        OUTPUT.write_bytes(payload().encode())
        print('更新阅读页',len(data()[0]),'课',len(data()[1]),'份公共资料')
    elif not verify():
        sys.exit('阅读页数据已变化，请运行 research/desk.py build')
    else:
        print('阅读页与公共资料一致。')
