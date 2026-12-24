"""先查本地公共材料。无网络，不读取任何交稿与评语。"""
from pathlib import Path
from collections import Counter
from hashlib import sha256
import json
import math
import random
import re
import sys
import time

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from probe import Encoder, PREFIX, desk, materials, questions, supplement

def samples():
    for group,n,q,want in questions():
        yield {'新题':'A','库外':'X','旧口语':'C','旧改写':'D'}[group]+f'{n:02}',q,want
    courses={c['n']:set(c['pages']) for c in desk.data()[0]}
    for i,line in enumerate(desk.read(HERE/'fresh.tsv').splitlines(),1):
        n,q=line.split('\t')
        yield ('Y' if n=='-' else 'B')+f'{i:02}',q,courses[n] if n!='-' else set()

def read(name):
    return json.loads(desk.read(HERE/name))

def save(path,records):
    with path.open('x',encoding='utf8',newline='\n') as out:
        json.dump(records,out,ensure_ascii=False,indent=1)
        out.write('\n')

def content_hash(docs):
    return sha256(json.dumps(docs,ensure_ascii=False).encode()).hexdigest()

def words(s):
    for token in re.findall('[一-龥]+|[a-z0-9_]+',s.lower()):
        if token.isascii():
            yield token
        else:
            for size in (1,2,3):
                for i in range(len(token)-size+1):
                    yield token[i:i+size]

class Lexical:
    def __init__(self,docs):
        self.freqs=[Counter(words(title+' '+title+' '+body)) for _,title,body in docs]
        self.mean=sum(f.total() for f in self.freqs)/len(docs)
        counts=Counter(w for f in self.freqs for w in f)
        self.idf={w:math.log(1+(len(docs)-n+0.5)/(n+0.5)) for w,n in counts.items()}

    def scores(self,q):
        weights={w:self.idf[w]*(0.12 if len(w)==1 else 1) for w in sorted(set(words(q))) if w in self.idf}
        for f in self.freqs:
            norm=1.2*(0.25+0.75*f.total()/self.mean)
            yield sum(weights[w]*2.2*f[w]/(f[w]+norm) for w in weights if w in f)

def order(docs,scores):
    best={}
    for j in sorted(range(len(docs)),key=lambda j:-scores[j]):
        best.setdefault(docs[j][0],j)
    return best

def clean(s):
    return re.sub(r'第\s*\d+\s*(?:课|专题)|\bL[0-4]\s*候选|[a-z]+(?:_[a-z]+)+','',s).strip(' ·')

def snippets(docs,row):
    out=[]
    for j in row['docs']:
        _,title,s=docs[j]
        out.append(clean(title)+'\n'+clean(s)[:180])
    return out

def shuffle(n,q):
    indices=list(range(n))
    random.Random(sha256(q.encode()).digest()).shuffle(indices)
    return indices

class Index:
    def __init__(self,model,encode_corpus=None):
        self.encoder=Encoder(model)
        self.docs=list(materials())
        self.lex=Lexical(self.docs)
        texts=[title+'\n'+s for _,title,s in self.docs]
        self.matrix=self.encoder.encode(texts) if encode_corpus is None else encode_corpus(self.encoder,texts)

    def retrieve(self,q,task='设计'):
        docs=self.docs
        dense=self.matrix @ self.encoder.encode([PREFIX+q])[0]
        lex=list(self.lex.scores(q))
        sem=order(docs,dense)
        bm=order(docs,lex)
        base=[ref.partition('#')[0] for _,ref,_,_ in desk.locate_by_course(q,3,task)]
        courses=[f for _,f,_ in desk.find(q,12)]
        lists=[base,courses,list(sem)[:16],[k for k in bm if lex[bm[k]]>0][:16]]
        score=Counter()
        for refs in lists:
            for i,f in enumerate(dict.fromkeys(refs),1):
                if f in sem:score[f]+=1/(20+i)
        files=list(dict.fromkeys([f for f in base if f in sem]+[k for k,_ in score.most_common()]))[:12]
        files.sort(key=lambda f:-score[f])
        # One passage per page, balancing within-page lexical and semantic signals.
        ids=[]
        for f in files:
            group=[j for j,d in enumerate(docs) if d[0]==f]
            top=max(lex[bm[f]],1e-6)
            ids.append(max(group,key=lambda j:float(dense[j])+0.08*lex[j]/top))
        return dict(base=base,previous=supplement(base,list(sem)[:3]),rrf=files,docs=ids)

def build(path,dest):
    t=time.perf_counter()
    index=Index(path)
    t1=time.perf_counter()
    records={}
    for key,q,_ in samples():
        result=index.retrieve(q)
        assert len(set(result['rrf']))==12
        records[key]=dict(query=q,**result)
    save(dest,dict(corpus=content_hash(index.docs),rows=records))
    print(len(records),'建库、查找秒',round(t1-t,2),round(time.perf_counter()-t1,2))

def loaded():
    data=read('pool.json')
    docs=list(materials())
    if content_hash(docs)!=data['corpus']:
        raise ValueError('公共正文已有改动，不能用新正文重建旧候选')
    for key,q,_ in samples():
        row=data['rows'][key]
        assert row['query']==q and [docs[i][0] for i in row['docs']]==row['rrf']
    return docs,data['rows']

if __name__=='__main__':
    build(Path(sys.argv[1]),Path(sys.argv[2]))
