"""只核题设与具体示例，不调用外部模型。"""
from itertools import product
from functools import lru_cache


def sale(start, fee, capacity, costs, price, demand):
    """固定两天，穷举每一天所有能付得起的进货量，含主动不买、进多了。"""
    if start<fee:
        return None
    @lru_cache(None)
    def day(i,cash):
        if i==len(demand):
            return cash,()
        candidates=[]
        for n in range(min(capacity,cash//costs[i])+1):
            after=cash-n*costs[i]+price*min(n,demand[i])
            value,tail=day(i+1,after)
            candidates.append((value,((n,after),)+tail))
        return max(candidates)
    return day(0,start-fee)


def market(start,fee=None):
    return sale(start,fee or 0,2 if fee is None else 3,(4,4),7,(3,3))


def fish(start,fee=None):
    cost=3 if fee is None else 2
    return sale(start,fee or 0,3,(cost,cost),5,(2,3))


def economy():
    for shop,capital,expected in [(market,(12,20),[4,5]),(fish,(7,12),[1,2,3])]:
        base=[shop(s)[0] for s in capital]
        good=[]
        for fee in range(1,max(capital)+1):
            plans=[shop(s,fee) for s in capital]
            if None in plans:
                continue
            a,b=[v[0]-ref for v,ref in zip(plans,base)]
            if (shop==market and a<0<b) or (shop==fish and min(a,b)>0):
                good.append(fee)
        assert good==expected
        print(shop.__name__,base,good)
        for price in (3,4,5,6):
            print(price,*(shop(s,price) for s in capital))


def combat():
    def can_dodge(hit,length):
        return {p for p in range(1,hit+1) if p+1<=hit<=p+length}
    for duration,universal in [(3,{5}),(2,set())]:
        fast,slow=(can_dodge(t,duration) for t in (6,8))
        assert fast & slow==universal
        assert 5 in fast and 7 in slow
        print(duration,'快',sorted(fast),'慢',sorted(slow))
    def covered(accept,hit):
        return accept is not None and accept+1<=hit<=accept+2
    for lifetime in range(0,7):
        accept=8 if lifetime>=2 else None
        assert not covered(accept,11)
    # 一种新接令规则。第6拍选快或慢，分别第8或第10拍受理，防御仍只持续两拍。
    success={(p,h) for p,h in product((8,10),(9,11)) if covered(p,h)}
    assert success=={(8,9),(10,11)}
    print('受理拍与命中拍',sorted(success))


def narrative():
    # 比剑。将二人的最后意愿、师父的报名记录分开。撤名后可以再报名。
    def sword(path):
        request,entry='未谈','未报'
        for action in path:
            if action=='请':request='想去'
            if action=='悔' and request=='想去':request='反悔'
            if action=='报' and request=='想去':entry='已报'
            if action=='撤' and entry=='已报':entry='撤过'
        return request,entry
    assert len({sword(p)[1] for p in ('','请报悔撤','请报悔')})==3
    assert sword('请报悔')[1]==sword('请报')[1]
    assert sword('报请报')==sword('请报')
    assert sword('请报悔撤撤')==sword('请报悔撤')
    # 客栈。以首次公开为准。自己守不守诺影响自己次日能做的事，店主只认当场证词。
    def inn(path):
        promise,first=False,'没人公开'
        for action in path:
            if first!='没人公开':continue
            if action=='诺':promise=True
            if action=='说':first='玩家说'
            if action=='证':first='小满作证'
        return promise,first
    assert len({inn(p) for p in ('诺说','说','证')})==3
    assert inn('说诺')==inn('说') and inn('诺说证')==inn('诺说')
    assert inn('诺证说')==inn('诺证')
    print('两份候选规则的顺序、取消与重复检查通过')


if __name__=='__main__':
    economy()
    combat()
    narrative()
