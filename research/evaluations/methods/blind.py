"""按领域混排，保留原题名、原稿和编号；两位评审以相反顺序阅读。"""
from extract import HERE,digest,parts
from run import condition
import json,random,sys

PANELS={'river':'EFGHMNOP','lake':'ABCDIJKL'}
DOMAINS={'经济':['早市','鱼铺'],'战斗':['山门','擂鼓'],'叙事':['客栈','比剑']}
def read(name):
    return (HERE/name).read_text(encoding='utf-8-sig')

def record(k):
    return json.loads(read(k+'.json'))

def audit(tags):
    bodies={}
    for tag in tags:
        r=record(tag)
        pack,add,flash=condition(tag)
        assert (pack,add,flash)==(r['pack'],r['add'],r['model'].startswith('deepseek'))
        assert r['response_hash']==digest(HERE/(tag+'.txt'))
        answers=parts(read(tag+'.txt'))
        assert r['chars']=={t:len(''.join(a.split())) for t,a in answers.items()}
        assert list(answers)==[q.splitlines()[0] for q in read(pack+'.txt').strip().split('\n\n')[1:]]
        bodies[tag]=answers
    for old,new in zip(tags[::2],tags[1::2]):
        a,b=record(old),record(new)
        for field in ['prompt_hash','model','effort','pack']:
            assert a[field]==b[field],field
        assert a['add']!=b['add']
    return bodies

def blind(name):
    tags=PANELS[name]
    bodies=audit(tags)
    path=HERE/(name+'.key.json')
    if path.exists():
        index=json.loads(path.read_text(encoding='utf8'))
    else:
        index=[]
        for group in DOMAINS.values():
            for title in group:
                seats=[k for k in tags if title in bodies[k]]
                random.SystemRandom().shuffle(seats)
                index.extend([[k,title] for k in seats])
        path.write_bytes(json.dumps(index,ensure_ascii=False,indent=1).encode())
    assert sorted(map(tuple,index))==sorted((k,t) for k in tags for t in bodies[k])
    for judge in ['north','south']:
        rows=[f'【{i}】\n{bodies[k][t]}' for i,(k,t) in enumerate(index,1)]
        if judge=='south':rows.reverse()
        out=HERE/(name+'-'+judge+'.txt')
        payload=('\n\n'.join(rows)+'\n').encode()
        if out.exists():assert out.read_bytes()==payload
        else:out.write_bytes(payload)
        print(out.name,digest(out))
    return index
if __name__=='__main__':
    blind(sys.argv[1])
