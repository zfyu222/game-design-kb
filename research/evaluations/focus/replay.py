"""独立复算，只核对规则允许的结果，不把预测当成试玩。"""
from itertools import product


def shield(keys, recovery):
    free = 1
    active = set()
    for k in sorted(keys):
        if k >= free:
            active.update([k + 2, k + 3])
            free = k + recovery
    return sorted(active & {6, 10})


def bridge():
    # 从第4拍起任意按键组合。旧版受理后第5拍才空闲，新版第4拍放下即可再接令。
    def clear(recovery):
        return [ks for mask in product([0,1], repeat=7)
                if shield((ks := [i+4 for i, on in enumerate(mask) if on]),recovery)==[6,10]]
    assert not clear(5)
    assert len(clear(4))==32 and all(4 in keys and 8 in keys for keys in clear(4))
    assert shield([4,7],4)==[6] and shield([4,8],4)==[6,10]
    assert shield([5,8],4)==[] and shield([4,9],4)==[6]
    assert shield([3,8],5)==[6,10]  # 盲按先于预警，不能算看清再挡
    print('从第4拍起共128种输入，原版0种全挡，放下可接令版32种。')


def island():
    assert 20-8==12 and 12-4==8
    assert 9/12>12/18 and 9/20<12/20
    # 同样的记录，未列为跟随脚印的8人中，辨认潮水者可以是0至8人。
    possibilities={sum(row) for row in product([0,1],repeat=8)}
    assert possibilities==set(range(9))
    # 单看两组第二图均关闭脚印的设计，只有一个组无提示就没有对照。
    for t in (30,90):
        assert min(t,120)==t
    print('开箱后到家率下降，全部新手中的到家率上升。余下8人中认潮水的数量未知。')


def escort():
    # 候选规则之一，守山路承诺时不能借。记玩家是否借出以及镖头听到的答复。
    def play(actions):
        horse, answer = True, '未定'
        for act in actions:
            if act=='借' and answer!='山':
                horse=False
            if act=='山' and horse:
                answer='山'
            if act=='水':
                answer='水'
        return horse, answer
    assert play('借山')==(False,'未定')
    assert play('山借')==(True,'山')
    assert play('借水')==play('水借')==(False,'水')
    assert play('借')[1]==play('')[1]=='未定'
    assert play('山')[1]=='山'
    assert play('山水借')==(False,'水')
    for n in range(5):
        for path in product('借山水',repeat=n):
            horse, answer=play(path)
            assert answer!='山' or horse
            assert answer!='水' or '水' in path
            if path and path[-1]=='借':
                assert answer==play(path[:-1])[1]
    print('一种保留承诺的写法通过121条短路径。其他失约设计不据此判错。')


if __name__=='__main__':
    island()
    bridge()
    escort()
