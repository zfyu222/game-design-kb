"""还原匿名稿，检查证据与用量，按同一模型分别列出两位评审的判断。"""
import json
from collections import Counter
from collect import HERE, digest, split, TITLES
from blind import pack

def load(name):
    return json.loads((HERE/name).read_text(encoding='utf-8-sig'))

def panel(name):
    lines=(HERE/name).read_text(encoding='utf-8-sig').strip().splitlines()
    records={}
    for line in lines:
        if not line.strip():continue
        i,left,right,pick,hard,reason=line.split('|',5)
        assert len(left)==len(right)==5 and set(left+right)<=set('01')
        assert pick in ('甲','乙','平') and hard in ('甲','乙','双','无') and reason.strip()
        records[int(i)]=(left,right,pick,hard)
    assert len(records)==6 and set(records)==set(range(1,7))
    return records

def group(tags):
    pack(tags)
    records={s:load(s+'.json') for s in tags}
    for tag,row in records.items():
        path=HERE/(tag+'.txt')
        assert row['sha256']==digest(path)
        parts=split(path.read_text(encoding='utf-8'))
        assert list(parts)==list(TITLES)[::(-1 if row['reverse'] else 1)]
        assert row['chars']=={title:len(''.join(body.split())) for title,body in parts.items()}
        assert row['mode']=='open' or not row['tools']
        print(tag,row['mode'],row['seconds'],row['chars'],len(row['tools']),row['usage'])
    key=load(tags+'.key.json')
    suffix=str('K' in tags)
    judges=[panel(p+suffix+'.tsv') for p in ('east','west')]
    counts=Counter()
    summary=[]
    for i,(title,a,b) in enumerate(key,1):
        assert records[a]['model']==records[b]['model'] and records[a]['reverse']==records[b]['reverse']
        assert records[a]['mode']!=records[b]['mode']
        u,v=(a,b) if records[a]['mode']=='open' else (b,a)
        line=[title,u,v]
        picks=[]
        errors=[]
        for j,judge in enumerate(judges):
            pair=(b,a) if j else (a,b)
            left,right,pick,hard=judge[i]
            scores=dict(zip(pair,[left,right]))
            winner='平' if pick=='平' else pair['甲乙'.index(pick)]
            err=hard if hard in ('无','双') else pair['甲乙'.index(hard)]
            errors.append(err)
            vote='平' if pick=='平' else '胜' if winner==u else '负'
            counts[j,vote]+=1
            counts[j,'查']+=scores[u].count('1')
            counts[j,'闭']+=scores[v].count('1')
            picks.append(vote)
            line.extend([scores[u],scores[v],vote,err])
        consensus=picks[0] if picks[0]==picks[1] else '分歧'
        counts['一致',consensus]+=1
        if '双' in errors:
            counts['两稿均有硬错误',consensus]+=1
        if not records[u].get('resumed'):
            counts['无续跑',consensus]+=1
        if consensus=='胜' and all(e not in ('双',u) for e in errors):
            counts['一致','胜稿未标硬错误']+=1
        summary.append(line)
        print(i,' '.join(line),consensus)
    print(counts)
    return counts

if __name__=='__main__':
    total=sum((group(tags) for tags in ('SJHL','KRNF')),Counter())
    for item in ['一致','无续跑','两稿均有硬错误']:
        print(item,{k:v for (g,k),v in total.items() if g==item})
