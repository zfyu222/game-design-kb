"""核对初稿、复查材料、终稿、可见文字和页面。"""
import sys,json
sys.dont_write_bytecode=True
from prepare import read,task
from review import P,pack,digest
from walk import load
from score import score
from blind import shown
from build import render
from sweep import run
from rehearse import inspect

def capture(folder):
    meta={}
    for t in 'GRPL':
        assert (folder/(t+'.txt')).read_text(encoding='utf8')==task(t)
        meta[t]=dict(final=digest(read(t+'2.json')))
        if t in 'PL':
            r=json.loads((folder/(t+'.out')).read_text(encoding='utf-8-sig'))['result']
            meta[t]['receipt']={k:r[k] for k in ('dispatchId','taskId','agent','model','effort','state')}
    for file in ('reader.json','release.json','pages.json'):
        meta[file]=digest(read(file))
    with (P/'records.json').open('x',encoding='utf8') as f:
        json.dump(meta,f,indent=2)
def check():
    for f,h in load("sealed").items():
        assert digest(task(f) if len(f)==1 else read(f))==h,f
    pages,order=shown()
    assert load("pages")==pages
    judgments=load('reader')
    assert set(judgments)==set(pages)
    meta=load('records')
    for file in ('reader.json','release.json','pages.json'):
        assert meta[file]==digest(read(file))
    for t in 'GRPL':
        a,b=t+'1',t+'2'
        v=read(a+'.json')
        record=load(t+'.log')
        assert record==dict(sha=digest(v),info=pack(t,v))
        assert meta[t]['final']==digest(read(b+'.json'))
        if t in "PL":
            r=meta[t]['receipt']
            assert (r['agent'],r['model'],r['effort'])==('codebuddy','deepseek-v4.1-flash','max')
        before,after=[score(load(name)) for name in [a,b]]
        fix=[i+1 for i,(x,y) in enumerate(zip(before,after)) if x<y]
        lost=[i+1 for i,(x,y) in enumerate(zip(before,after)) if x>y]
        changed=[n for n in load(a) if load(a)[n]!=load(b)[n]]
        print(t,before,after,'修复',fix,'新错',lost,'文字判定',[(order[n],judgments[order[n]]['bits']) for n in (a,b)],'变动行',changed,'复查附文长度',len(record['info']))
        for variant in [a,b]:
            assert not inspect(load(variant),load('extended'))
    assert (P/'play.html').read_text(encoding='utf8')==render()
    print('旧表',score(load('old')),'试玩稿',score(load('release')),order['release'],judgments[order['release']]['bits'])
    run()
if __name__=='__main__':
    if '--capture' in sys.argv:
        from pathlib import Path
        capture(Path(sys.argv[-1]))
    check()
