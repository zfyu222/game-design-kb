"""复核浏览器计算与 Python 参照解。需要 Python 3.9+ 和 Node。"""
import json
import subprocess
import sys
from itertools import product
sys.dont_write_bytecode = True
from solve import values, opening, Q, history, END, DIRECTIONS, move, rescue
from inputs import ROOT as HERE, read, check


def cases():
    # 去重只合并拥有相同位置、颜色、已用步数和上一步状态的历史。
    q=[""]
    seen=set()
    while q:
        path=q.pop()
        states=history(path)
        z,mask=states[-1]
        key=len(path),tuple(states[-2:])
        if key in seen:
            continue
        seen.add(key)
        for cap,undo in ((8,False),(10,False),(8,True)):
            if len(path)<=cap:
                yield [path,cap,undo,z[0]+5*z[1],mask,rescue(path,cap,undo)]
        if z!=END and len(path)<10:
            q.extend(path+k for k in DIRECTIONS if move(z,k) is not None)


def main():
    assert check()==json.loads(read("inputs.json"))
    grid=list(cases())
    probability=[]
    for rate,perk,n,need,flag in product(range(20,51),("甲","乙"),range(1,4),(1,2),(False,True)):
        a,b=values(Q(rate,100),perk,n,need,flag)
        probability.append([rate,perk,n,need,flag,float(a),float(b)])
    subprocess.run(["node","check.cjs"],cwd=HERE,input=json.dumps([grid,probability]),
                   encoding="utf8",check=True)
    lo,hi=Q(35,100),Q(40,100)
    for _ in range(36):
        p=(lo+hi)/2
        if max(opening(p,"甲"))<max(opening(p,"乙")):
            hi=p
        else:
            lo=p
    print("35%% 到 40%% 间，两加成过关率交叉于约 %.5f%%" % (float(hi)*100))


if __name__=="__main__":
    main()
