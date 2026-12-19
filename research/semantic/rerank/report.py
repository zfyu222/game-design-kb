"""按存档复算，不加载神经网络，不调用其他模型。"""
from statistics import median
from pool import HERE, loaded, read, samples, content_hash, snippets
from select_pages import prompt,decode,MODEL
from probe import rank

def cases():
    docs,rows=loaded()
    local=read('scores.json')
    extra=read('extra.json')
    for k,q,want in samples():
        row=rows[k]
        assert row['query']==q
        files=row['rrf']
        texts=snippets(docs,row)
        v=local[k]
        assert content_hash([q,texts])==v['materials']
        assert len(files)==len(set(files))==len(v['scores'])==12
        assert set(row['base'])<=set(files)
        def best(paths,scores):
            return [f for f,_ in sorted(zip(paths,scores),key=lambda x:-x[1])[:3]]
        e=extra[k]
        assert e['top']==best(e['coverage'],e['scores'])
        assert e['keep']==list(dict.fromkeys(row['base'][:1]+e['top']))[:3]
        assert set(row['base']+e['semantic']+e['heads'])<=set(e['coverage'])
        methods=dict(入口=row['base'],旧混合=row['previous'],融合=files[:3],
             本地=best(files,v['scores']),候选=files,扩展候选=e['coverage'],扩展本地=e['top'],保首项=e['keep'])
        record=None
        if k[0] in 'ABXY':
            record=read('replies/'+k+'.json')
            msg,order=prompt(q,texts)
            assert record['prompt']==content_hash(msg) and record['chars']==len(msg)
            assert record['model']==MODEL and record['effort']=='medium'
            assert decode(record['reply'],order)==record['picks']
            methods['独立AI']=[files[j] for j in record['picks']]
        yield k,q,want,methods,v,record,e

def report():
    rows=list(cases())
    assert len(rows)==72
    for group in 'ABCDXY':
        subset=[r for r in rows if r[0][0]==group]
        print(group,len(subset))
        for method in subset[0][3]:
            hits={k:rank(w,m[method]) for k,q,w,m,*_ in subset}
            if group in 'XY':
                print(method,'空',sum(not r[3][method] for r in subset))
                continue
            lost=[k for k,_,w,m,*_ in subset if not hits[k] and rank(w,m['入口'])]
            gain=[k for k,_,w,m,*_ in subset if hits[k] and not rank(w,m['入口'])]
            print(method,sum(i==1 for i in hits.values()),sum(bool(i) for i in hits.values()),'增',','.join(gain),'减',','.join(lost))
        if group in 'AB':
            for k,q,w,m,*_ in subset:
                if not rank(w,m['独立AI']):
                    print(k,'候选',rank(w,m['候选']),'扩展',rank(w,m['扩展候选']),'AI选择',m['独立AI'])
    replies=[r[5] for r in rows if r[5]]
    assert len(replies)==44
    print('本地毫秒中位数',median(r[4]['ms'] for r in rows),'追加版',median(r[6]['ms'] for r in rows))
    print('AI 秒中位数、最小、最大、提示字数中位数、重试次数',
          median(r['seconds'] for r in replies),min(r['seconds'] for r in replies),
          max(r['seconds'] for r in replies),median(r['chars'] for r in replies),
          sum(len(r['errors']) for r in replies))

if __name__=='__main__':
    report()
