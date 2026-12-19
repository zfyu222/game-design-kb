"""复算答卷、工具记录与匿名选稿。历史正文与当时返回内容一起封存。"""
import json,sys,re
sys.dont_write_bytecode=True
from pathlib import Path
from desk import P,D,read,sha,TAGS,lookup_request,files,goal
from prepare import commission
from blind import groups,parts,judge

def load(name):
    return json.loads(read(P/(name+'.json')))
def save(name,d):
    with (P/(name+'.json')).open('x',encoding='utf8') as f:
        json.dump(d,f,ensure_ascii=False,indent=2)
def logs(t):
    f=P/(t+'.jsonl')
    return [json.loads(line) for line in read(f).splitlines()] if f.exists() else []
def receipt(folder,t):
    r=json.loads(read(folder/(t+'.out')))['result']
    assert (r['agent'],r['model'],r['effort'])==('codebuddy','deepseek-v4.1-flash','max')
    return {k:r[k] for k in ('dispatchId','taskId','agent','model','effort','state')}
def capture(folder):
    sealed=load('sealed')
    assert sealed['files']=={n:sha(read(f)) for n,f in files(True).items()}
    assert all(sha(read(D/'research'/n))==h for n,h in sealed['routes'].items())
    returns,authors={},{}
    for t in TAGS:
        assert read(folder/(t+'.txt'))==commission(t)
        for item in logs(t):
            s=lookup_request(t,item['args'])
            assert sha(s)==item['sha'] and len(s)==item['length'],(t,item['args'])
            returns[item['sha']]=s
        authors[t]=dict(draft=read(P/(t+'.sha')),note=sha(read(P/(t+'.note.txt'))),log=sha(json.dumps(logs(t))))
        if t in 'FAS':authors[t]['receipt']=receipt(folder,t)
        parts(t)
    save('archive',dict(returns=returns,authors=authors))

def check():
    sealed=load('sealed')
    assert all(sha(read(P/k))==v for k,v in sealed['sources'].items())
    assert goal()==sealed['goal']
    archive=load('archive')
    for t in TAGS:
        assert sealed['jobs'][t]==sha(commission(t))
        r=archive['authors'][t]
        assert r['draft']==read(P/(t+'.sha')) and r['note']==sha(read(P/(t+'.note.txt')))
        assert r['log']==sha(json.dumps(logs(t)))
        for entry in logs(t):
            text=archive['returns'][entry['sha']]
            assert sha(text)==entry['sha'] and len(text)==entry['length']
        sizes={topic:len(''.join(s.split())) for topic,s in parts(t).items()}
        print(t,sizes,'超长' if max(sizes.values())>500 else '合规','请求',len(logs(t)),'返回',sum(x['length'] for x in logs(t)))
def groups_for(no):
    return groups if no==1 else [(topic,tags[1:]+tags[:1]) for topic,tags in reversed(groups)]
def ballots(no):
    votes=load('judge'+str(no))
    assert len(votes)==4
    out={}
    for (topic,tags),v in zip(groups_for(no),votes):
        assert v['topic']==topic and set(v['scores'])==set(tags)
        assert set(v['pick'])<=set(tags) and set(v['risks'])<=set(tags)
        assert all(re.fullmatch('[012]{4}',bits) for bits in v['scores'].values())
        out[topic,tuple(sorted(tags))]=v
    return out
def results():
    records=load('review')
    for no in (1,2):
        assert sha(judge(no))==records[str(no)]['prompt']
        assert sha(read(P/f'judge{no}.json'))==records[str(no)]['answer']
        choices=ballots(no)
        for topic,tags in groups:
            v=choices[topic,tuple(sorted(tags))]
            order='HQD' if 'D' in tags else 'FAS'
            print(no,topic,order,[sum(map(int,v['scores'][t])) for t in order],v['pick'],v['risks'])
if __name__=='__main__':
    if '--capture' in sys.argv:capture(Path(sys.argv[-1]))
    check()
    if '--review' in sys.argv:
        folder=Path(sys.argv[-1])
        r={}
        for no in (1,2):
            ballots(no)
            assert read(folder/f'judge{no}.txt')==judge(no).strip()
            r[str(no)]=dict(prompt=sha(judge(no)),answer=sha(read(P/f'judge{no}.json')))
        r['2']['receipt']=receipt(folder,'judge2')
        save('review',r)
    if (P/'review.json').exists():results()
