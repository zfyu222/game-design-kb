"""复算两位评审的原分，按同模型、同题、同查阅要求配对。"""
from collections import defaultdict
from blind import PANELS,DOMAINS,read,record,blind
import sys,json


def check_reads():
    manifest=json.loads(read('manifest.json'))
    assert set(manifest['changed'])=={'common/README.md','common/guide.md'}
    for k in 'ABCDEFGHIJKLMNOP':
        r=record(k)
        expected=dict(manifest['old'])
        if r['add']:
            expected.update(manifest['changed'])
        for entry in r['tools']:
            if 'sha256' in entry:
                path=entry['path'].removeprefix('knowledge_base/design/')
                assert expected[path]==entry['sha256'],(k,path)
        for title,count in r['chars'].items():
            if count>300: print('超长',k,title,count)


def marks(name,judge,index):
    rows={}
    for line in read(name+'-'+judge+'.tsv').splitlines():
        if not line.strip():continue
        n,vec,error,why=[s.strip() for s in line.split('|',3)]
        assert 1<=int(n)<=24 and len(vec)==5 and set(vec)<=set('01') and error in ('有','无') and why,line
        key=tuple(index[int(n)-1])
        assert key not in rows
        rows[key]=vec,int(error=='有')
    assert len(rows)==len(index)==24
    return rows


def report(names):
    scores=defaultdict(dict)
    for name in names:
        index=blind(name)
        for judge in ('north','south'):
            scores[judge].update(marks(name,judge,index))
    for mode in (0,1):
        print(('自主查阅','入口补测')[mode])
        pairs=[]
        for name in names:
            tags=PANELS[name][4*mode:4*mode+4]
            for i in (0,2):
                first,second=tags[i:i+2]
                old,new=(first,second) if record(second)['add'] else (second,first)
                pairs.append((old,new))
                for k in (old,new):
                    data=record(k)
                    hits=[t for t in data['tools'] if 'bytes' in t]
                    raw=[row for (tag,title),row in scores['north'].items() if tag==k]
                    assert len(raw)==3
                    print(k,'新' if data['add'] else '旧','读',len(hits),'方法',sum(t.get('method_text',0) for t in hits),
                          '计时',data['seconds'],'字数',max(data['chars'].values()),
                          [(sum(s.count('1') for (tag,title),(s,e) in m.items() if tag==k),
                            sum(e for (tag,title),(s,e) in m.items() if tag==k)) for m in scores.values()])
        for judge,m in scores.items():
            totals=[sum(m[k,t][0].count('1') for pair in pairs for k in [pair[pos]] for tag,t in m if tag==k)
                    for pos in (0,1)]
            print(judge,'全部检查点',totals)
        for domain,topics in DOMAINS.items():
            print(domain)
            for judge,m in scores.items():
                by_task=[]
                for topic in topics:
                    matches=[(m[o,topic],m[n,topic]) for o,n in pairs if (o,topic) in m]
                    assert len(matches)==len(names)
                    a,b=(sum(x[i][0].count('1') for x in matches) for i in (0,1))
                    old,new=(sum(x[i][1] for x in matches) for i in (0,1))
                    by_task.append((a,b,old,new))
                print(judge,'分、硬错各原版在前',list(map(sum,zip(*by_task))),by_task)
            for t in topics:
                for o,n in pairs:
                    if (o,t) in scores['north']:
                        print(t,o+n,*[m[o,t][0]+('*' if m[o,t][1] else '')+'→'+m[n,t][0]+('*' if m[n,t][1] else '') for m in scores.values()])
if __name__=='__main__':
    check_reads()
    report(sys.argv[1:] or list(PANELS))
