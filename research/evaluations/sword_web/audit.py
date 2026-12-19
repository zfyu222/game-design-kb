"""匿名发卷、封开场。默认只读核验。"""
from pack import *
import re
labels=dict(zip('KRMT','VPJH'))
def collect():
    work={}
    for t,n in labels.items():
        v=read(P/(t+'.txt'))
        assert sha(v)==read(P/(t+'.sha'))
        note=read(P/(t+'.note.txt'))
        def rows(ext):
            path=P/(t+ext)
            return [json.loads(s) for s in read(path).splitlines()] if path.exists() else []
        log=rows('.jsonl')
        replies=iter(rows('.returns.jsonl'))
        for row in log:
            assert t in 'RT'
            args,text=next(replies)
            assert row==dict(args=args,length=len(text),sha=sha(text))
        assert next(replies,None) is None
        length=len(''.join(v.split()))
        print(n,t,length,'合规' if length<=850 else '超长',len(log),sum(k['length'] for k in log))
        work[n]=v
    return work
def show(work,pairs,first):
    s=''
    for pair in pairs:
        s+='\n一组 '+pair+'\n'
        for n in pair:
            v=work[n]
            if first:
                v=re.split(r'(?m)^[#*「 ]*经过[」* ：:]*$',v)[0].strip()
                assert 0<len(v)<len(work[n])
            s+=n+' 稿\n'+v+'\n'
    return s.strip()
def tasks(i,work):
    pairs=['PV','JH'] if i==1 else ['HJ','VP']
    name='judge'+str(i)
    first=f"""这是用户授权的两段独立匿名读稿测试。禁止查任何其它资料、目录、项目、技能或网络，不用其他模型。以下是四个游戏开场。仅看这些屏幕文字，分别写你理解对方想干什么，哪句话听不懂或不像人说的，选项能否预料自己会干什么。每组挑一句话就听得懂、说得自然的一稿，允许平。先写入 {out}/{name}.first.txt，再执行 python -B {out}/audit.py --next {i} 封存并读取后半单，按要求继续。不要更改开场意见。\n"""+show(work,pairs,True)
    checks=read(P/'protocol.md').split('给分。')[1].split('事前只把')[0]
    full=f"""这是第二段。只看本次委托、匿名原稿和检查项。按两组分别选更想玩、交程序更省追问的稿，允许平。必须逐稿按六项逐一明确写成立或缺口，给具体的玩家来路和会改变结果的操作。第2、3项分别独立判，不把办完后说一句、纯无关奖励或只按先后解锁当作联动。不得替作者补设定。写入 {out}/{name}.txt，完成只报交稿。\n"""+read(P/'base.txt')+'\n检查项'+checks+show(work,[p[::-1] for p in reversed(pairs)],False)
    return first,full
if __name__=='__main__':
    if '--next' in sys.argv:
        sys.stdout.reconfigure(encoding='utf8')
        name='judge'+str(int(sys.argv[-1]))
        path=P/(name+'.first.sha')
        digest=sha(read(P/(name+'.first.txt')))
        if path.exists():
            assert read(path)==digest
        else:
            put(path.name,digest)
        print(read(P/(name+'.full.txt')))
    else:
        work=collect()
        for i in [1,2]:
            name='judge'+str(i)
            for ext,body in zip(['.task.txt','.full.txt'],tasks(i,work)):
                if '--issue' in sys.argv:put(name+ext,body)
                else: assert read(P/(name+ext))==body.strip()
            if '--issue' not in sys.argv:
                assert sha(read(P/(name+'.first.txt')))==read(P/(name+'.first.sha'))
                assert read(P/(name+'.txt'))
        print('初稿、查询与评审单核对通过')
