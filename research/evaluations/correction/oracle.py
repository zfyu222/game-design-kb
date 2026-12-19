"""只核事实与反例，不从自然语言推断分数。"""
from itertools import product, combinations
from collections import Counter

def decision(signed,copy,letter,issued):
    if issued:
        return "已借"
    if signed and (copy or letter):
        return "借"
    return "请拿凭据"


def histories():
    for signed,am,noon,pm in product([False,True],["没来","空手","出示"],[False,True],[False,True]):
        if not signed and (am=="出示" or pm):
            continue
        morning="没来" if am=="没来" else decision(signed,am=="出示",False,False)
        afternoon=decision(signed,pm,noon,morning=="借")
        yield signed,am,noon,pm,morning,afternoon


def trip(cash,copy,east,work):
    assert not work or east
    time=int(copy)
    if east:
        time+=1
        if work:
            time+=1
            cash+=1
        if not cash:
            return None
        cash-=1
        time+=2
    else:
        time+=3
    time+=1
    return time,cash,cash+1


def verify():
    cases=list(histories())
    assert len(cases)==16
    for signed,am,noon,pm,morning,afternoon in cases:
        if am=="空手":
            assert morning=="请拿凭据"
        if morning=="借":
            assert afternoon=="已借"
        if not signed or (not noon and not pm and morning!="借"):
            assert afternoon=="请拿凭据"
    # 错误实现只认名单，不认副本，仍能通过初稿的一借一拒。
    old=[(True,True),(False,False)]
    new=[(False,True),(False,False)]
    def catches(two):
        return any(decision(True,c,l,False)!=decision(True,False,l,False) for l,c in two)
    assert not catches(old) and catches(new)
    print("借印",len(cases),"种合法经历。A4 同时改变两项会漏掉只认名单的实现。")
    for cash,copy in product(range(2),repeat=2):
        west=trip(cash,copy,False,False)
        east=[trip(cash,copy,True,work) for work in range(2)]
        fast=min(x[0] for x in east if x)
        print("钱",cash,"留底",copy,"西路用时",west[0],"东路最少",fast)
        assert west[0]<=5 and (fast>5)==(copy and not cash)
    assert trip(1,1,True,False)==(5,0,1)
    assert trip(0,0,True,True)[0]==5
    assert trip(0,1,True,False) is None
    assert trip(0,0,False,False)[0]==4 and trip(0,1,False,False)[0]==5
    intersection=Counter(len(set(a)&set(b)) for a in combinations(range(4),3) for b in combinations(range(4),2))
    assert intersection=={1:12,2:12}
    totals={(3+old,3+new) for old,new in product(range(5),range(7))}
    assert {(-1 if a<b else 1 if a>b else 0) for a,b in totals}=={-1,0,1}
    print("四人署名组合",dict(intersection),"全镇总数可能组合",len(totals))


if __name__=="__main__":
    verify()
