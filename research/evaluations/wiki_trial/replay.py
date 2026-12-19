"""对照题面验证候选规则，不能将本脚本的补充算进作者答卷。"""
from collections import deque
from itertools import combinations

def reach(start,step):
    paths={start:()}
    todo=deque([start])
    while todo:
        s=todo.popleft()
        for a,t in step(s).items():
            if t not in paths:
                paths[t]=paths[s]+(a,)
                todo.append(t)
    return paths

def medicine(s):
    goods,reply=s
    ways={}
    if reply!='见条':
        ways['应下']=goods,'等'
        if reply=='等':
            ways['改口']=goods,'改'
    if goods=='柜':
        ways['拿药']='手',reply
    if goods=='手':
        ways['放回']='柜',reply
        ways['交药']='有条',reply
    if goods=='有条':
        ways['交条']='已交条','见条'
    return ways

def tomorrow(s):
    goods,reply=s
    return goods in ('有条','已交条'),reply

def dock(s):
    bank,ticket,reserved=s
    ways={'往返':('北' if bank=='南' else '南',ticket,reserved)}
    if bank=='南':
        ways['退帖' if ticket else '领帖']=('南',not ticket,reserved)
    else:
        if ticket:ways['亮帖']=('北',True,True)
        if reserved:ways['取消']=('北',ticket,False)
    return ways

def walk(start,step,*acts):
    for a in acts:start=step(start)[a]
    return start

def test_medicine():
    start=('柜','未')
    paths=reach(start,medicine)
    assert len(paths)==10
    for s in paths:
        goods,reply=s
        assert (reply=='见条')==(goods=='已交条')
        for a,t in medicine(s).items():
            if a in ['拿药','放回','交药']:assert t[1]==reply
            if a in ['应下','改口','交条']:assert tomorrow(t)[0]==tomorrow(s)[0]
        if goods=='有条':assert '交条' in medicine(s)
        if reply=='见条':assert not medicine(s)
    assert walk(start,medicine,'拿药','应下','放回')==('柜','等')
    for actions,reply in [((),'未'),(('应下',),'等'),(('应下','改口'),'改')]:
        s=walk(start,medicine,*actions,'拿药','交药')
        assert tomorrow(s)==(True,reply)
        assert tomorrow(medicine(s)['交条'])==(True,'见条')
    print('药铺可达',len(paths),'交药未交条',[(s,tomorrow(s)) for s in paths if s[0]=='有条'])

def test_dock():
    start=('南',False,False)
    paths=reach(start,dock)
    assert len(paths)==8
    can_board=lambda s:s[0]=='北' and s[2]
    assert sum(map(can_board,paths))==2
    show=walk(start,dock,'领帖','往返','亮帖')
    assert show==('北',True,True) and dock(show)['亮帖']==show
    assert not dock(start)['领帖'][2] and not can_board(dock(show)['往返'])
    assert dock(dock(show)['取消'])['亮帖']==show
    empty=walk(show,dock,'往返','退帖','往返')
    assert can_board(empty) and not can_board(dock(empty)['取消'])
    assert not dock(start)['往返'][1]  # 空手也可能从未领过
    print('夜渡可达',len(paths),'可登船',[s for s in paths if can_board(s)],'无帖取消',dock(empty)['取消'])

def test_budget():
    cost=dict(甲=2,乙=3,丙=2,丁=4)
    bundles=[set(p) for n in range(5) for p in combinations(cost,n)]
    def choose(days,goal):
        feasible=[(sum(cost[x] for x in p),''.join(x for x in cost if x in p)) for p in bundles if goal(p)]
        return min((r for r in feasible if r[0]<=days),default=None)
    def routes(p):
        return {'前门','翻墙'} | ({'挖洞'} if '丁' in p else set())
    def chances(p):
        records=routes(p) if '丙' in p else set()
        actions={'前门':'查账','翻墙':'取兵器'} if '乙' in p else {}
        return {r:actions[r] for r in records if r in actions}
    two=lambda p:len(set(chances(p).values()))==2
    entry=lambda p:len(routes(p))==3
    three=lambda p:entry(p) and len(set(chances(p).values()))==3
    assert not chances({'甲','乙'}) and '挖洞' not in chances(set(cost))
    assert choose(5,two)==(5,'乙丙') and choose(5,entry)==(4,'丁')
    assert choose(4,two) is None and choose(7,three) is None and choose(11,three) is None
    print('山寨组合',len(bundles),[choose(d,g) for d,g in [(5,two),(5,entry),(4,two),(7,three)]])

if __name__=='__main__':
    test_medicine()
    test_dock()
    test_budget()
