"""穷举试玩规则。只数实际可达的选择，不按条件数量推断体验。"""
import itertools
import json
from collections import Counter
import re
import sys
from desk import P, base

CAST='ABCDEF'
ALIASES={'松':'B','竹':'H','梅':'W','兰':'D'}
def original(t):
    text=base.read(P/(t+'.txt'))
    assert base.sha(text)==base.read(P/(t+'.sha')),t
    return text

def parse(text):
    people={}
    options={}
    ends=[]
    for n,line in enumerate(text.splitlines(),1):
        if not line.strip():continue
        kind,*a=(x.strip() for x in line.split('|'))
        assert all(a),(n,line)
        if kind=='人':
            k,title,opening=a
            assert k in set(CAST) and k not in people,(n,line)
            people[k]=[title,opening]
        elif kind=='选':
            k,cond,action,effect=a
            assert re.fullmatch('[A-F][1-4]',k) and k not in options,(n,line)
            options[k]=[conditions(cond),action,effect]
        elif kind=='晨':
            cond,outcome=a
            ends.append([conditions(cond),outcome])
        else: raise ValueError((n,line))
    assert set(people)==set(CAST)
    for expr,*_ in [*options.values(),*ends]:
        assert all(x.removeprefix('!') in options for x in expr),expr
    return dict(people=people,options=options,ends=ends)

def conditions(cond):
    return [] if cond=='*' else cond.split()

def ok(expr,s):
    return all(x[1:] not in s if x.startswith('!') else x in s for x in expr)

def buttons(book,s):
    taken={k[0] for k in s}
    return {k for k,(cond,*_) in book['options'].items() if k[0] not in taken and ok(cond,s)}

def morning(book,s):
    return tuple(n for n,(cond,_) in enumerate(book['ends'],1) if ok(cond,s))

def walk(book,steps):
    s=frozenset()
    for k in steps.split():
        assert k in buttons(book,s),(s,k)
        s=s|{k}
    return morning(book,s)

def audit(book):
    root=frozenset()
    paths={root:()}
    ways=Counter({root:1})
    outcomes=Counter()
    seen=set()
    missing={}
    effects={}
    order={}
    swap={}
    for depth in range(7):
        for s in [s for s in paths if len(s)==depth]:
            prefix=paths[s]
            final=morning(book,s)
            outcomes[final]+=1
            now=buttons(book,s)
            seen.update(now)
            blocked=set(CAST)-{x[0] for x in now|s}
            for person in sorted(blocked):
                missing.setdefault(person,dict(count=0,example=prefix))['count']+=1
            after={}
            for k in sorted(now):
                target=s|{k}
                ways[target]+=ways[s]
                paths.setdefault(target,prefix+(k,))
                nxt=buttons(book,target)
                after[k]=nxt
                for z in sorted(now^nxt):
                    if z[0]==k[0]:continue
                    edge=k[0]+'→'+z[0]
                    effects.setdefault(edge,[*prefix,k,('+' if z in nxt else '-')+z])
                    # 已可选的 z 被 k 取消，反过来却能都做。
                    if z in now and k in buttons(book,s|{z}):
                        order.setdefault(edge,[*prefix,k,z])
            for a,b in itertools.combinations(sorted(after),2):
                if a[0]!=b[0]:continue
                for z in sorted(after[a]^after[b]):
                    swap.setdefault(a[0]+'→'+z[0],[*prefix,a+'/'+b,z])
    all_ends=set(range(1,len(book['ends'])+1))
    count=Counter(k[0] for k in book['options'])
    return dict(states=len(paths),sequences=sum(ways.values()),full=sum(len(s)==6 for s in paths),
        starts=''.join(sorted({k[0] for k in buttons(book,root)})),
        endings=len(outcomes),blank=outcomes[()],blocked=missing,
        unused=sorted(book['options'].keys()-seen),
        unusedMorning=sorted(all_ends-set().union(*outcomes)),
        shape=[a for a in CAST if not 2<=count[a]<=4 or len(book['people'][a][0])>10]
            +([] if 4<=len(book['ends'])<=10 else ['晨']),
        effects=effects,alternatives=swap,asymmetric=order)

def access(t):
    log=P/(t+'.jsonl')
    if t in 'HW':
        assert not log.exists()
        return None
    lines=list(map(json.loads,base.read(log).splitlines()))
    values=list(map(json.loads,base.read(P/(t+'.returns.jsonl')).splitlines()))
    assert len(lines)==len(values)
    for entry,(args,v) in zip(lines,values):
        assert entry==dict(args=args,length=len(v),sha=base.sha(v))
    return [len(lines),sum(it['length'] for it in lines)]

def run():
    results={}
    for code,t in ALIASES.items():
        text=original(t)
        r=audit(parse(text))
        r.update(chars=len(''.join(text.split())),access=access(t))
        for name in ['effects','alternatives','asymmetric']:
            r[name]=dict(sorted(r[name].items()))
        results[code]=r
        print(code,{k:len(v) if k in ['effects','alternatives','asymmetric'] else v for k,v in r.items()})
    (P/'counts.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n',encoding='utf8')

if __name__=='__main__':run()
