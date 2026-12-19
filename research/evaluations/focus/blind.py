"""按题混排。只给评审题面、判据和匿名正文。"""
from extract import parts, HERE, digest
import json,random,sys

def pack(test):
    tags='ABCDEF' if test=='first' else 'GHIT'
    answers={}
    for k in tags:
        path=HERE/(k+'.txt')
        row=json.loads((HERE/(k+'.json')).read_text(encoding='utf8'))
        assert row['response_hash']==digest(path)
        answers[k]=parts(path.read_text(encoding='utf8'))
    path=HERE/(test+'.key.json')
    if path.exists():
        key=json.loads(path.read_text(encoding='utf8'))
    else:
        key=[]
        for title in ['小岛','石桥','镖局']:
            for k in random.SystemRandom().sample(tags,len(tags)):
                key.append([k,title])
        path.write_bytes(json.dumps(key,indent=1,ensure_ascii=False).encode())
    assert sorted(map(tuple,key))==sorted((k,t) for k,v in answers.items() for t in v)
    for panel in ('one','two'):
        items=[f"【{i}】\n{answers[k][title]}" for i,(k,title) in enumerate(key,1)]
        if panel=='two':items.reverse()
        dest=HERE/(test+'-'+panel+'.txt')
        payload=('\n\n'.join(items)+'\n').encode()
        if dest.exists():assert dest.read_bytes()==payload
        else:dest.write_bytes(payload)
        print(dest.name, digest(dest))
if __name__=='__main__':
    pack(sys.argv[1])
