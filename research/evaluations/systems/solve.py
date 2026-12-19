"""标准库复算。拾色格用广度优先搜索，盖章按剩余局面逐一比较。"""
from collections import deque
from functools import lru_cache
from fractions import Fraction as Q

DIRECTIONS = {"右":(1,0),"上":(0,-1),"下":(0,1),"左":(-1,0)}
END = (4,1)
START = (0,1)
BLUE = (1,0)
ORANGE = (3,2)


def move(cell, key):
    dx,dy = DIRECTIONS[key]
    x,y = cell[0]+dx,cell[1]+dy
    if not (0<=x<5 and 0<=y<3) or (x,y)==(2,1):
        return None
    return x,y


def history(prefix):
    path=[(START,"")]
    for key in prefix:
        assert path[-1][0]!=END
        z=move(path[-1][0],key)
        assert z is not None
        colors=path[-1][1]
        if z==BLUE and "蓝" not in colors:
            colors+="蓝"
        if z==ORANGE and "橙" not in colors:
            colors+="橙"
        path.append((z,colors))
    return path


def shortest(prefix="", orangeFirst=False):
    # 撤销只会把位置、颜色和步数恢复到上一步。之后新走再撤销不会缩短最短路。
    queue=deque([prefix])
    seen=set()
    while queue:
        path=queue.popleft()
        z,c=history(path)[-1]
        if (z,c) in seen or (orangeFirst and c.startswith("蓝")):
            continue
        seen.add((z,c))
        if z==END:
            if len(c)==2:
                return path
            continue
        for k in DIRECTIONS:
            if move(z,k) is not None:
                queue.append(path+k)
    return None


def rescue(prefix,limit,undo=False):
    if len(prefix)>limit:
        return None
    path=shortest(prefix)
    if path is not None and len(path)<=limit:
        return path[len(prefix):]
    if undo and prefix and len(prefix)<limit and history(prefix)[-1][0]!=END:
        path=shortest(prefix[:-1])
        if path is not None and len(path)<=limit:
            return "撤"+path[len(prefix)-1:]
    return None


@lru_cache(None)
def values(gold,perk,turns,need,bonus):
    # bonus 对甲表示紧邻一次绿章失败，对乙表示首手返次尚可用。
    def best(n,r,available=False):
        if r<=0:
            return Q(1)
        if n<=0:
            return Q(0)
        return max(values(gold,perk,n,r,available))
    p=Q(1) if perk=="甲" and bonus else Q(3,5)
    green=p*best(turns-1,need-1)+(1-p)*best(turns-1,need,perk=="甲")
    refund=int(perk=="乙" and bonus)
    yellow=gold+(1-gold)*best(turns-1+refund,need)
    return green,yellow


def opening(g,perk):
    return values(g,perk,3,2,perk=="乙")


def report():
    prefix="右上右右右"
    for i in range(6):
        step=prefix[:i]
        print(step or "起", shortest(step),len(shortest(step)),
              [rescue(step,*v) for v in [(8,False),(10,False),(8,True)]])
    print("先橙",shortest("",True),len(shortest("",True)))
    print("先下",shortest("下"),rescue("下",8,True))
    assert shortest("",True) and len(shortest("",True))==12
    assert len(shortest("下"))==10 and not rescue("下",8)
    assert rescue("下",8,True).startswith("撤")
    assert rescue(prefix,8) is None and rescue(prefix[:-1],8)
    assert rescue(prefix,10) and rescue(prefix,8,True).startswith("撤")
    for percent in (30,35,36,37,40):
        g=Q(percent,100)
        for perk in ("甲","乙"):
            green,yellow=opening(g,perk)
            print(percent,perk,"起手绿、金",float(green),float(yellow),"最优",max(green,yellow))
        print("首金退回后", *map(float,values(g,"乙",3,2,False)))
        print("首绿失败保底",*map(float,values(g,"甲",2,2,True)))
    assert [max(opening(Q(g,100),p)) for g in (30,35) for p in ("甲","乙")]==[
        Q(84,100),Q(7956,10000),Q(84,100),Q(82775,100000)]


if __name__=="__main__":
    report()
