"""按最小区间枚举《玻璃花房》。题底在发题前已复算，末段是评审以外的补充。"""
from fractions import Fraction as F
from itertools import product
from collections import Counter
def play(cloud, shots, lens, redraw):
    plant=0
    track=[]
    for n, number in enumerate(shots):
        # 号码以百分点的百分之一表示。先选择同株光线，再取该快门判定。
        light = cloud[n] if redraw else cloud[plant]
        good = number < lens[light]
        track.append((plant, light, good))
        plant += int(good)
        if plant==2:
            break
    return tuple(track)
def enumerate_paths(lens,redraw):
    f=Counter()
    for clouds in product((0,1),repeat=3):
        for shots in product(range(0,100,10),repeat=3):
            trajectory=play(clouds,shots,lens,redraw)
            key=''.join('成' if good else '败' for _,_,good in trajectory)
            f[key]+=1
    assert sum(f.values())==8000
    return f
def proof():
    std,A,B=(60,30),(100,30),(60,60)
    # 失败后下次的光线。所有例子取落在区间内部的百分位以避开等号。
    assert play((1,0,0),(42,72),A,False)==((0,1,False),(0,1,False))
    assert play((1,0,0),(42,72),A,True)==((0,1,False),(0,0,True))
    assert play((0,1,1),(20,45,50),A,False)==((0,0,True),(1,1,False),(1,1,False))
    assert play((0,1,1),(20,45,50),B,False)==((0,0,True),(1,1,True))
    for redraw,tally in [(True,[3402,5746,5184]),(False,[3240,4472,5184])]:
        for i,lens in enumerate([std,A,B]):
            f=enumerate_paths(lens,redraw)
            wins=sum(n for k,n in f.items() if k.count('成')==2)
            assert wins == tally[i]
            print("抽" if redraw else "定",lens,dict(f),wins,"/ 8000",float(F(wins,80)),float(F(f["败败败"],80)))


def sensitivity():
    # 新株始终各半。令 x 为甲在背光首败后同株第二拍见到顺光的概率。
    # 若两株随拍次/历史改变，在此只对“一株首败二拍成，另一株首次成”用同一 x。
    def chance(ps, after):
        m=sum(ps)/2
        q=sum((1-p)*(x*ps[0]+(1-x)*ps[1])/2 for p,x in zip(ps,after))
        return m*m+2*m*q
    std,A,B=(F(6,10),F(3,10)),(F(1),F(3,10)),(F(6,10),F(6,10))
    lo=chance(A,(1,0))
    hi=chance(A,(0,1))
    base=chance(B,(0,0))
    cross=(base-lo)/(hi-lo)
    assert (lo,hi-lo,cross)==(F(559,1000),F(637,2000),F(178,637))
    for u,x in product([F(0),cross,F(1,2),F(1)],repeat=2):
        a=chance(A,(u,x))
        assert a==lo+(hi-lo)*x
        assert chance(B,(u,x))==base and chance(std,(u,x))<=F(999,2000)<lo
        assert (a>base)==(x>cross) and (a==base)==(x==cross)
    assert chance(A,(F(1,2),F(1,2)))==F(5746,8000)
    # 把D的转顺系数放回原本已算过的两个端点，再用四分之一检验投产建议。
    wrong=lambda x:lo+F(455,1000)*x
    assert wrong(F(1,2))==F(7865,10000)!=chance(A,(0,F(1,2)))
    assert wrong(F(1,4))>base>chance(A,(0,F(1,4)))==F(638625,1000000)
    assert chance(A,(0,F(23,100)))==F(632255,1000000)<base
    assert hi-lo==2*F(15925,100000)
    print("补查交点",cross,"≈",round(100*float(cross),4),"%")
if __name__=="__main__":
    if not __debug__:raise SystemExit("复核时请启用 Python 断言")
    proof()
    sensitivity()
