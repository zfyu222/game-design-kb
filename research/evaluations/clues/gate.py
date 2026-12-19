"""每人只读一份开场。写下意图后才能看到作者原菜单。"""
from desk import P,base
import sys
import json
seats={'H':'LG','B':'YX','P':'CV'}
out=P.relative_to(base.ROOT).as_posix()

def parts(tag):
    s=base.read(P/(tag+'.txt'))
    assert base.sha(s)==base.read(P/(tag+'.sha'))
    intro,tail=s.removeprefix('初见\n').split('\n动作\n')
    menu,rest=tail.split('\n后续\n')
    return intro.strip(),menu.strip(),rest.strip()

def issue(tag):
    intro=parts(tag)[0]
    for reader in seats[tag]:
        prompt=f"""当作你刚玩到下面这一幕。不要访问其他资料、目录、任务、技能、网络或模型。不要猜测出题用意。
先用一句话写你接下来最想做的一件事，具体点，最多55字。只把这句话写到 {out}/{reader}.first.txt，不得回头修改。再执行 python -X utf8 -B {out}/gate.py {reader} menu 并按输出交稿。最后只报交稿。

{intro}"""
        with (P/(reader+'.task.txt')).open('x',encoding='utf8') as f:
            f.write(prompt)

def menu(reader):
    tag=next(k for k,v in seats.items() if reader in v)
    m=parts(tag)[1]
    first=base.read(P/(reader+'.first.txt'))
    assert first
    with (P/(reader+'.seal')).open('x',encoding='utf8') as f:
        print(base.sha(first),base.sha(m),file=f)
    print(m)
    print(f'这是接着出现的选项。选一个或写都不选，简述能不能按刚才想的做。只写入 {out}/{reader}.pick.txt，最多80字。完成后只报交稿。')

def check():
    for tag,readers in seats.items():
        intro,m,rest=parts(tag)
        print(tag, len("".join(base.read(P/(tag+'.txt')).split())),len(m.splitlines()))
        for r in readers:
            first=base.read(P/(r+'.first.txt'))
            assert base.read(P/(r+'.seal')).split()==[base.sha(first),base.sha(m)]
            print(r,first,'→',base.read(P/(r+'.pick.txt')))
        if tag=='H':continue
        log=list(map(json.loads,base.read(P/(tag+'.jsonl')).splitlines()))
        returned=list(map(json.loads,base.read(P/(tag+'.returns.jsonl')).splitlines()))
        assert len(log)==len(returned)
        for it,(args,v) in zip(log,returned):
            assert it==dict(args=args,length=len(v),sha=base.sha(v))
        print(len(log),sum(it['length'] for it in log))
if __name__=='__main__':
    if sys.argv[1:] == ['check']:check()
    elif sys.argv[2]=='issue':issue(sys.argv[1])
    elif sys.argv[2]=='menu':menu(sys.argv[1])
