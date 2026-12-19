"""只比较一个条件不同的稿件。令第二稿优于第一稿为正。"""
from collections import Counter,defaultdict
from study import groups,sequence,load,parts,TAGS

def marks():
    out=defaultdict(list)
    for i in (1,2):
        for (topic,t,n),r in zip(sequence(i),load('judge'+str(i))):
            assert r['topic']==topic and sorted(n)==sorted(''.join(r['rank']))
            pos={t[n.index(a)]:j for j,tier in enumerate(r['rank']) for a in tier}
            model='Codex' if 'H' in t else 'DeepSeek'
            out[topic,model].append(pos)
    return out

def compare():
    for (topic,model),votes in marks().items():
        a,b,c,d='HJQD' if model=='Codex' else 'FGAS'
        for axis,fixed,p,q in [('双提案','无库',a,b),('双提案','有库',c,d),
                               ('自查','单提案',a,c),('自查','双提案',b,d)]:
            pair=''.join('+' if row[q]<row[p] else '-' if row[q]>row[p] else '=' for row in votes)
            code={'++':'胜','--':'负'}.get(pair,'分歧或平')
            yield axis,model,topic,fixed,p+q,pair,code

if __name__=='__main__':
    for axis in ['双提案','自查']:
        rows=[r for r in compare() if r[0]==axis]
        assert len(rows)==8
        for row in rows: print(*row)
        for col in (0,1,2,3):
            for k in sorted({r[col] for r in rows}):
                print(k,dict(Counter(r[-1] for r in rows if r[col]==k)))
    for field in ('rank','write'):
        top=Counter()
        for i in (1,2):
            for (topic,t,n),r in zip(sequence(i),load('judge'+str(i))):
                for a in (r[field][0] if field=='rank' else r[field]):
                    top[t[n.index(a)]]+=1
        print(field,top)
    for deck in ('HF','JG','QA','DS'):
        for first in (True,False):
            counts=[len(''.join(v.split())) for t in deck for v in parts(t,first).values()]
            print(deck,'提案' if first else '正文',counts,sum(counts)/len(counts))
