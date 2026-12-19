"""收稿后补测。枚举只改一条去向、一个按键或一个按钮的误写。"""
import sys,copy
sys.dont_write_bytecode=True
from walk import P,parse,load,use
sys.path.insert(0,str(P.parents[1]))
from rehearse import inspect
from score import score

def variants(story):
    for n,row in story.items():
        for i,raw in enumerate(row[1:],1):
            a,k,title,dest=raw.split('|')
            for target in sorted(set(story)-{dest}):
                v=copy.deepcopy(story)
                v[n][i]='|'.join((a,k,title,target))
                yield '去向',f'{n}.{a}→{target}',v
            for key in sorted({'E'}|{r.split('|')[1] for r in row[1:] if r!=raw}):
                v=copy.deepcopy(story)
                v[n][i]='|'.join((a,key,title,dest))
                edges=parse(v)
                if any(use(edges,n,b,"键")!=use(edges,n,b,"点") for b in edges[n]):
                    yield '冲突',f'{n}.{a}={key}',v
            v=copy.deepcopy(story)
            v[n].pop(i)
            yield '缺按钮',f'{n}.{a}',v
    for n in ['m1','b2']:
        v=copy.deepcopy(story)
        v[n].append('take|T|隔空取回|c0')
        yield '多按钮',n,v

def run():
    table=load('release')
    assert score(table)=='1'*12
    cases=load('cases')
    plans=[dict(cases,cases={},forbid={}),cases,load('extended')]
    assert all(not inspect(table,plan) for plan in plans)
    data={}
    missed=[]
    for fault,name,variant in variants(table):
        hits=[bool(inspect(variant,plan)) for plan in plans]+[score(variant)!='1'*12]
        row=data.setdefault(fault,[0]*5)
        for i,hit in enumerate([1]+hits):
            row[i]+=hit
        if not hits[1]: missed.append(name)
    print("总量、仅输入和可达性、加验收经过、加回访、专用判据",data)
    print("加验收经过后漏掉",len(missed),missed[:8])
    # 输入与去向正确，台词提前宣告结果。此类错误需要检查玩家能看见的内容。
    wrong=copy.deepcopy(table)
    wrong['b0'][0]='你已经把灯交给了船工，他补好了篷。'
    assert not inspect(wrong,cases) and score(wrong)=='1'*12
    cue=copy.deepcopy(cases)
    cue['cases']['借前仍在商量']=[['boat','b0','借我照一晚']]
    assert not inspect(table,cue) and inspect(wrong,cue)
    assert all(row[0]==row[3]==row[4] for row in data.values())
    return data,missed

if __name__=='__main__':
    run()
