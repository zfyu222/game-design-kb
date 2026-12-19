"""追加的本地候选与重排诊断，保留三个入口各自最靠前的结果。"""
from collections import defaultdict
from pool import Path,HERE,Index,loaded,order,content_hash,clean,snippets,desk,save,time,sys,PREFIX
from probe import lookup
from cross import Cross

def describe(docs):
    terms=defaultdict(list)
    for label,_,ref,hint in lookup.entries():
        f=ref.partition('#')[0]
        terms[f].append(label.partition(' · ')[0]+' '+hint)
    titles=defaultdict(list)
    for name,title,_ in docs:
        titles[name].extend(title.split(' · '))
    desc={}
    for f,heads in titles.items():
        title=list(dict.fromkeys(heads))
        desc[f]=clean(' '.join(title[:2]+terms[f]+title[2:]))[:160]
    return desc

class Extended:
    def __init__(self,cache):
        self.index=Index(cache)
        self.cross=Cross(cache.parent/'bge-reranker-base')
        self.desc=describe(self.index.docs)
        self.files=list(self.desc)
        self.summaries=self.index.encoder.encode(list(self.desc.values()))

    def query(self,q,row):
        docs=self.index.docs
        vec=self.index.encoder.encode([PREFIX+q])[0]
        dense=self.index.matrix @ vec
        sem=order(docs,dense)
        descriptions=self.summaries @ vec
        by_desc=[self.files[i] for i in sorted(range(len(self.files)),key=lambda i:-descriptions[i])[:3]]
        files=list(dict.fromkeys(row['base']+list(sem)[:3]+by_desc+row['rrf']))[:12]
        best=dict(zip(row['rrf'],row['docs']))
        ids=[best.get(f,sem[f]) for f in files]
        excerpts=snippets(docs,dict(docs=ids))
        texts=[self.desc[f][:80]+'\n'+s for f,s in zip(files,excerpts)]
        scores=self.cross.scores(q,texts)
        ranked=sorted(range(len(files)),key=lambda i:-scores[i])
        cross=[files[i] for i in ranked[:3]]
        keep=list(dict.fromkeys(row['base'][:1]+cross))[:3]
        return dict(coverage=files,scores=scores,top=cross,keep=keep,heads=by_desc,semantic=list(sem)[:3],
                    digest=content_hash(texts))

if __name__=='__main__':
    cache=Path(sys.argv[1])
    ext=Extended(cache)
    if sys.argv[2]=='--query':
        q=sys.argv[3]
        row=ext.index.retrieve(q)
        answer=ext.query(q,row)
        for f in answer['keep']:
            print('common/'+f,ext.desc[f][:100])
    else:
        docs,rows=loaded()
        assert docs==ext.index.docs
        results={}
        for k,row in rows.items():
            t=time.perf_counter()
            results[k]=ext.query(row['query'],row)
            results[k]['ms']=round((time.perf_counter()-t)*1000,2)
        save(Path(sys.argv[2]),results)
