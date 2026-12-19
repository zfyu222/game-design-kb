"""只核对已有稿件、访问记录和评审。不给模型重发题。"""
import json
from collections import Counter
from blind import pack
from extract import HERE,parts,digest


def read(name):
    return (HERE/name).read_text(encoding='utf-8-sig')


def score(review=False):
    phase='review' if review else 'first'
    pack(phase)
    key=json.loads(read(phase+'.key.json'))
    for panel in ('one','two'):
        rows={}
        for line in read(('review-' if review else '')+panel+'.tsv').splitlines():
            if not line.strip():continue
            i,vec,error,reason=line.split('|',3)
            k,title=key[int(i)-1]
            assert (k,title) not in rows and 1<=int(i)<=len(key)
            length={'小岛':3,'石桥':2,'镖局':3}[title] if review else 5
            assert len(vec)==length and set(vec)<=set('01') and error in ('有','无') and reason.strip(),line
            rows[k,title]=vec,error
        assert len(rows)==len(key)
        for k in ('GHIT' if review else 'ABCDEF'):
            r=json.loads(read(k+'.json'))
            assert r['response_hash']==digest(HERE/(k+'.txt'))
            assert r['chars']=={t:len(''.join(v.split())) for t,v in parts(read(k+'.txt')).items()}
            assert max(r['chars'].values())<=320
            if k in 'ADGHIT':assert not r['tools']
            vecs,errs=zip(*(rows[k,t] for t in ('小岛','石桥','镖局')))
            flat=''.join(vecs)
            total=flat.count('1')
            if review:
                retained=int(flat[4])+int(flat[7])
                total=(total-retained,retained)
            files=[t for t in r['tools'] if 'bytes' in t]
            print(phase,panel,k,*vecs,total,errs.count('有'),len(files),sum(t['bytes'] for t in files),r['seconds'],r['usage'].get('input_tokens'))
if __name__=='__main__':
    score()
    score(True)
