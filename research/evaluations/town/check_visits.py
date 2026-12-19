"""回放实际试走，区分打开过、点过、换了选择才出现。"""
from visit import keys,screen,places
from audit import P,base,original,buttons,parse,morning
import json

def verify(who):
    path=P/(who+'.jsonl')
    b=parse(original(keys[who]))
    rows=[json.loads(l) for l in base.read(path).splitlines()]
    steps=[]
    # 记录当屏出现的新增动作，无法判断读者是否留意。
    moves=[]
    first=buttons(b,steps)
    added=[]
    for i,(cmd,after,msg) in enumerate(rows):
        now=buttons(b,steps)
        if cmd=='end':
            assert i==len(rows)-1
            assert msg=='天亮了。'+'\n'.join(b['ends'][j-1][1] for j in morning(b,steps))
        elif cmd in places:
            assert msg==screen(b,steps,cmd)
            added.extend(k for k in now if k[0]==cmd and k not in first)
        else:
            assert cmd in now and i and rows[i-1][0]==cmd[0]
            steps.append(cmd)
            assert msg==b['options'][cmd][2]
            if cmd not in first:moves.append(cmd)
        assert steps==after
    assert rows[-1][0]=='end' and len(rows)<=18
    print(who,' '.join(r[0] for r in rows),'见过新增',sorted(set(added)),'选过新增',moves)
    print(base.read(P/(who+'.txt')))
if __name__=='__main__':
    for who in keys:verify(who)
