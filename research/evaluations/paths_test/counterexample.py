"""找出两条记录相同、人物却要给出不同反应的最短示例。只检查显式列出的规则。"""
from collections import deque
from itertools import combinations

def routes(start, actions):
    """保留到达各审查状态的最短走法。状态须含测试所需真相，可比游戏存档更细。"""
    paths={start:()}
    queue=deque([start])
    while queue:
        state=queue.popleft()
        for action,after in actions(state):
            if after not in paths:
                paths[after]=paths[state]+(action,)
                queue.append(after)
    return paths

def conflict(paths, visible, expected):
    """相同的已知事实是否被要求推出两个不同结果？"""
    choices=[]
    for a,b in combinations(paths,2):
        if visible(a)==visible(b) and expected(a)!=expected(b):
            choices.append((len(paths[a])+len(paths[b]),paths[a],paths[b],visible(a),expected(a),expected(b)))
    return min(choices,key=lambda row:row[0]) if choices else None

def inn(state):
    oath,source=state
    if source=='没说':
        if oath=='未见':
            yield '答应保密',('答应','没说')
            yield '听完没答应',('未答应','没说')
        else:
            yield '只报名字',(oath,'玩家')
            yield '请本人作证',(oath,'本人')

def outcome(s):
    oath,source=s
    if source!='玩家':return source
    return '失信' if oath=='答应' else '普通告知'

def shop(s):
    intent,lock=s
    yield '楼上说留',('留',lock)
    if intent=='留':yield '楼上改口',('不留',lock)
    if intent=='留':yield '下楼传留琴',(intent,'锁着')
    if intent=='不留' and lock=='锁着':yield '下楼传取消',(intent,'已开')

def main():
    p=routes(('未见','没说'),inn)
    # 能分开存档，仍可能无法让当事人分开两段经历。
    assert conflict(p,lambda s:s,outcome) is None
    gap=conflict(p,lambda s:s[1],outcome)
    assert gap and gap[3]=='玩家'
    print('只听到名字',gap)
    def heard(s):
        if s==('答应','玩家'):return '我答应过保密，他昨晚来过'
        if s==('未答应','玩家'):return '他昨晚来过'
        return s[1]
    assert conflict(p,heard,outcome) is None
    # 新台词若只是可选的，仍不能保证店主知道。把只报名字这条路加回来复查。
    alt={(s,False):path for s,path in p.items()}
    alt[(('答应','玩家'),True)]=('答应保密','隐去承诺只报名字')
    assert conflict(alt,lambda x:'他昨晚来过' if x[1] else heard(x[0]),lambda x:outcome(x[0]))
    p=routes(('未托','未锁'),shop)
    for key,project in [('最后的嘱咐',lambda s:s[0]),('现在锁没锁',lambda s:s[1]=='锁着')]:
        gap=conflict(p,project,lambda s:s[1])
        assert gap
        print(key,gap)
    assert conflict(p,lambda s:s[1],lambda s:s[1]) is None
    # 楼下观察不到楼上的单独改口。取消只在锁着时有效。
    assert ('不留','锁着') in p and ('不留','已开') in p
    assert ('留','已开') in p and ('留','未锁') in p
    print('修琴可达组合',len(p))
if __name__=='__main__':main()
