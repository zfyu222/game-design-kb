"""对照题的独立复算。只实现题面和明示的候选规则，不给答卷自动评分。"""
from collections import defaultdict
from itertools import permutations, product


def require(passed, message):
    if not passed:
        raise ValueError(message)


def gate(seal, order, trade="none"):
    """逐站展开保名与除名。交易仅改变指定的一笔费用。"""
    require(trade in ("none", "court", "third", "either", "gap"), trade)

    def visit(i, wax, names, history, paid):
        if i == 3:
            exit_fee = 0 if "A" in names else 2
            can_cut = trade in ("court", "either") and not paid and exit_fee > 0
            if trade == "gap":
                can_cut = history == "++-" and exit_fee - wax == 1
            for cut in range(1 + int(can_cut)):
                cost = exit_fee - cut
                win = len(names) >= 2 and wax >= cost
                yield history, names, wax, cost, paid or bool(cut), win
            return
        who = order[i]
        refund = int(who == "B" and "A" not in order[:i])
        yield from visit(i + 1, wax + refund, names, history + "-", paid)
        full = (3 if who == "A" else 1) + int(i == 2)
        can_cut = trade in ("third", "either") and i == 2
        if trade == "gap":
            later = 0 if "A" in names + who else 2
            can_cut = i == 2 and len(names) == 1 and full + later - wax == 1
        for cut in range(1 + int(can_cut)):
            cost = full - cut
            if wax >= cost:
                yield from visit(i + 1, wax - cost, names + who, history + "+", paid or bool(cut))

    return list(visit(0, 4 - seal, "", "", False))


def test_gate():
    print("Q1　未封存，按前两站历史合并。封存，列仍有胜路的顺序")
    for mode, expected, sequence in (("none", 9, set()), ("court", 13, {"BCA", "CBA"}),
                                     ("third", 18, {"BAC", "BCA", "CBA"}),
                                     ("either", 18, {"BAC", "BCA", "CBA"}),
                                     ("gap", 18, {"BAC", "BCA", "CBA"})):
        before = defaultdict(set)
        sealed = set()
        wins = set()
        for path in permutations("ABC"):
            p = "".join(path)
            for history, names, wax, fee, paid, win in gate(False, p, mode):
                if "+" in history[:2]:
                    before[(p, history[:2])].add(win)
                if history == "++-":
                    require(win, (mode, p, names, wax))
            for history, names, wax, fee, paid, win in gate(True, p, mode):
                if win:
                    require(paid and ((mode in ("third", "either", "gap") and set(names) == {"A", "C"}
                                      and p.index("B") < p.index("A")) or
                                     (mode in ("court", "either", "gap") and set(names) == {"B", "C"})),
                            (mode, p, history))
                    sealed.add(p)
                    wins.add(p + history)
        missed = [p + h for (p, h), outcomes in before.items() if True not in outcomes]
        count = len(before) - len(missed)
        print(mode, count, "/", len(before), "无解", " ".join(missed) or "无",
              "封存", sorted(wins))
        ac = {"BAC-++", "BCA-++", "CBA+-+"}
        bc = {"BCA++-", "CBA++-"}
        require(wins == {"none": set(), "court": bc, "third": ac,
                         "either": ac | bc, "gap": ac | bc}[mode], wins)
        require(len(before) == 18 and count == expected and sealed == sequence, mode)
    # 同一种人物次序，封存决定是否要签约。键依次为办事顺序、封存与否。
    for path, sealed, payment in (("BAC", False, {False}), ("BAC", True, {True}),
                                  ("ABC", False, {True}), ("ABC", True, set())):
        ways = {pay for _, names, _, _, pay, win in gate(sealed, path, "gap")
                if win and set(names) == {"A", "C"}}
        require(ways == payment, (path, sealed, ways))
    require(3 + 1 - (4 - 1) == 1, "封存后前两站保 A 与另一人差一格，减免尚未开放")


def progress(path, fee, first, force):
    heat, output, upgraded = 3, 0, False
    checkpoint = None
    for turn, action in enumerate(path, 1):
        offer = not upgraded and turn >= first and heat >= fee
        if action == "U":
            if not offer:
                return None
            heat -= fee
            upgraded = True
        elif offer and force:
            return None
        elif action == "C":
            heat = min(6, heat + 3 + upgraded)
        elif action == "R":
            if heat < 2:
                return None
            heat -= 2
            output += 2 + upgraded
        else:
            raise ValueError(action)
        if turn == 4:
            if output < 4:
                return None
            checkpoint = heat, output, upgraded
    return checkpoint, (heat, output, upgraded)


def run_kiln(fee=4, first=5, force=False):
    by_start = defaultdict(list)
    for actions in product("CRU", repeat=10):
        result = progress(actions, fee, first, force)
        if result:
            checkpoint, end = result
            by_start[checkpoint].append((end, "".join(actions)))
    return by_start


def stats(records):
    """最高产量、过关章组合。空集合代表无解，0 代表通关无章。"""
    medals = {int(y >= 13) + 2 * (h >= 3) for (h, y, _), _ in records if y >= 12}
    return max((y for (_, y, _), _ in records), default=None), sorted(medals)


def test_kiln():
    old = [out for v in run_kiln(3, 1, False).values() for out in v]
    best = [stats([t for t in old if cond(t[1])])[0] for cond in
            (lambda s: s.startswith("U"), lambda s: "U" in s[1:], lambda s: "U" not in s)]
    print("Q2　旧版最高产量，首季换、后来换、不换", best)
    require(best == [18, 13, 12], best)
    require({p for (_, y, _), p in old if y == 18} == {"UCRRCRRCRR", "UCRRCRCRRR"}, "最优解")
    require([stats([row for row in old if row[1][0] == c])[0] for c in "CR"] == [13, 13], "首季不换")
    unforced = {0: ((12, 12), (12, 9)), 2: ((12, 10), (10, 10)),
                4: ((12, 10), (13, 10)), 5: ((12, 12), (13, 13))}
    starts = {(0, 6, False): {"CRRR", "RCRR"}, (2, 4, False): {"CCRR"},
              (4, 4, False): {"CRCR", "RCCR"}, (5, 4, False): {"CRRC", "RCRC"}}
    require({k: {"".join(p) for p in product("CR", repeat=4)
                 if progress(p, 4, 5, True) == (k, k)} for k in starts} == starts, "四季可达性")
    print("章组合　0 无章，1 量产，2 储热，3 双章。[] 无法通关")
    for force in (True, False):
        data = run_kiln(force=force)
        require(set(data) == set(starts), list(data))
        summary = {}
        for state in sorted(data):
            v = data[state]
            require({p[:4] for _, p in v} == starts[state], (force, state))
            total = stats(v)
            routes = [stats([r for r in v if r[0][-1] == u]) for u in (False, True)]
            print("强制" if force else "可选", state[:2], "总体", total,
                  "不换", routes[0], "升级", routes[1])
            summary[state[0]] = total
            for i in (0, 1):
                ends = [end for end, _ in v if end[2] == i]
                if not i and force:
                    require(not ends, "强制升级遗漏")
                    continue
                pair = (max(y for _, y, _ in ends), max(y for h, y, _ in ends if h >= 3))
                require(pair == unforced[state[0]][i], (state, i, pair))
        if force:
            require(summary == {0: (12, [0]), 2: (10, []), 4: (13, [1]),
                                5: (13, [1, 3])}, summary)
        else:
            require(summary == {0: (12, [0, 2]), 2: (12, [0]), 4: (13, [0, 1]),
                                5: (13, [0, 1, 2, 3])}, summary)


def test_photo():
    """补时题。共十三条完整排班，逐条记录第二次付款前和结清后两种余额。"""
    paper = {"舞": 3, "花": 2}
    final = defaultdict(set)
    actual = defaultdict(set)
    rows = []
    for first, second in permutations(paper):
        for start_fine, call, next_fine in product([False, True], repeat=3):
            quick = call and first == "舞" and start_fine
            before = 4 - (paper[first] if start_fine else 1) + int(quick)
            cost = paper[second] if next_fine else 1
            if cost > before:
                continue
            stock = before - cost + int(call and not quick)
            shots = {first: start_fine, second: next_fine}
            screen = (shots["舞"], shots["花"], stock, call)
            stars = int(start_fine) + int(next_fine)
            if stars == 1:
                actual[screen].add(start_fine)
                # 首精的四种首场与电话组合都必须存在保摊后续。
                # 舞精叫车还可双精，因此该局选择简拍后是否允许修图是额外自由。
                if not (start_fine and quick):
                    final[screen].add(start_fine)
            rows.append((first, start_fine, call, next_fine, before, stock, stars))
    require(len(rows) == 13, rows)
    posters = [r for r in rows if r[-1] == 2]
    require(posters == [("舞", True, True, True, 2, 0, 2)], posters)
    collisions = sorted(s for s, demands in final.items() if len(demands) > 1)
    require(collisions == [(False, True, 1, False), (False, True, 2, True),
                           (True, False, 0, False)], collisions)
    stricter = {s for s, demands in actual.items() if len(demands) > 1}
    require(stricter == set(collisions) | {(True, False, 1, True)}, stricter)
    print("追加　完整排班", len(rows), "海报", posters, "原字段一定冲突的页面", collisions,
          "两稿实际需区别", len(stricter))
    for fee in range(3):
        can = set()
        for first, start_fine, call, next_fine, before, stock, stars in rows:
            permitted = start_fine and not next_fine and stock >= fee
            max_stars = stars + int(permitted)
            if start_fine and max_stars == 2:
                can.add((first, call))
            if not start_fine:
                require(max_stars < 2, (first, call))
        require(len(can) == [4, 3, 2][fee], (fee, can))
        print("收费", fee, "能保摊的首精条件", sorted(can))


if __name__ == "__main__":
    test_gate()
    test_kiln()
    test_photo()
