"""从等可能的基本结果复算文中小题。纯标准库，Python 3.9+。"""
from collections import Counter
from fractions import Fraction as F
from itertools import permutations, product
from math import comb


def check(actual, expected, label):
    if actual != expected:
        raise ValueError(f"{label}: {actual!r} != {expected!r}")


def portion(events):
    events = list(events)
    return F(sum(events), len(events))


def recordings():
    # 换人时按第一次的失手筛选，乙丙丁仍然等可能。
    tracks = "ABCD"
    replay = lambda n: [c * n for c in tracks]
    fresh = lambda n: list(product(tracks, repeat=n))
    remaining = lambda n: list(permutations(tracks, n))
    modes = (replay, fresh, remaining)
    handoff = [portion(b in "AB" for a, b in draw(2) if a != "A") for draw in modes]
    check(handoff, [F(1, 3), F(1, 2), F(5, 9)], "学徒失手后换人")
    check(portion(a == "A" or b in "AB" for a, b in replay(2)), F(1, 2), "修原窗")
    check(portion(b in "AB" for a, b in remaining(2) if a == "B"), F(1, 3), "已知乙被取走")

    def by_deadline(draw, n):
        outcomes = draw(n)
        return tuple(portion(any(c in skills for c in seq) for seq in outcomes)
                     for skills in ("A", "AB"))

    one = (F(1, 4), F(1, 2))
    results = [[by_deadline(mode, n) for n in range(1, 5)] for mode in modes]
    check(results, [
        [one] * 4,
        [one, (F(7, 16), F(3, 4)), (F(37, 64), F(7, 8)), (F(175, 256), F(15, 16))],
        [one, (F(1, 2), F(5, 6)), (F(3, 4), 1), (1, 1)]
    ], "四段录音")
    check([b - a for a, b in results[1]], [F(1, 4), F(5, 16), F(19, 64), F(65, 256)], "专长差距")
    # 初选门号固定为0。主持人仅有一半机会给初选错误的人换门。
    for selective in (False, True):
        offered = [(prize, not selective or prize == 0 or coin)
                   for prize, coin in product(range(3), (False, True))]
        win = portion(prize != 0 and offer for prize, offer in offered)
        conditional = portion(prize != 0 for prize, offer in offered if offer)
        check((win, conditional), (F(1, 3), F(1, 2)) if selective else (F(2, 3), F(2, 3)),
              "是否出现换门提示")
    counts = [comb(11, i) * 36 ** (11 - i) for i in range(12)]
    check(F(sum(i * x for i, x in enumerate(counts)), sum(counts)), F(11, 37), "一包平均张数")
    check(round(100 * F(sum(counts[1:]), sum(counts)), 2), F(1301, 50), "至少一张的百分比")
    print("录音与换人", *handoff, "｜ 独立重抽的差距", *(b - a for a, b in results[1]))


def thresholds():
    six = [d + 4 for d in range(1, 7)]
    two = [sum(ds) for ds in product([1, 2], repeat=5)]
    for rolls, expected in [(six, [3, 4, 1, 2, 0, 1]), (two, [16, 26, 1, 6, 0, 1])]:
        check(portion(rolls), F(15, 2), "均值")
        counts = [sum(total + delta >= threshold for total in rolls)
                  for threshold in (8, 10, 11) for delta in (0, 1)]
        check(counts, expected, "逐项加一")
    paths = list(product((0, 1, 1, 1, 1), repeat=5))
    check(sum(all(p) for p in paths), 1024, "连续五次成功")
    check(sum(any(p) for p in paths), 3124, "五次至少一成")
    check(portion(all(p[:3]) for p in paths), F(64, 125), "赶车")
    # 致谢、同伴、学习目标分开记。不能从最后一栏倒推出前面的输入。
    notes = [sum(x) for x in product((0, 1), repeat=4)]
    check([sum(n + help_ >= 3 for n in notes) for help_ in (0, 1)], [5, 11], "入拍")
    frames = list(product(range(4), repeat=3))
    for aim, focus in [(2, 3), (3, 2), (4, 2), (4, 3)]:
        check(portion(a < aim and f < focus for a, f, _ in frames), F(aim * focus, 16), "成片")
    check(portion(a < 2 and min(f, g) < 2 for a, f, g in frames), F(3, 8), "失手后补拍")
    check(portion(a < 2 and f < 2 for a, f, g in frames), F(1, 4), "保住晨雾或锁焦")
    # 选定以后才知道材质时，先对两种材料求均值，再择优。
    print_skill, dye, upgrade, focus = (8, 6), (5, 4), (6, 5), (5, 9)
    for skill, expectation in [(dye, F(7, 10)), (upgrade, F(7, 10)), (focus, F(17, 20))]:
        known = sum(max(x, y) for x, y in zip(print_skill, skill))
        blind = max(sum(print_skill), sum(skill))
        check((F(known, 20), F(blind, 20)), (expectation, F(7, 10)), "扇面先后")
    print("掷骰、赶车、入拍、摄影和扇面通过")


def streaks():
    series = ["".join(seq) for seq in product("01", repeat=10)]
    check([sum(s.startswith("0000") for s in series),
           sum(s.startswith(("0000", "1111")) for s in series),
           sum("0000" in s for s in series),
           sum("0000" in s or "1111" in s for s in series)],
          [64, 128, 251, 476], "固定起点与任意起点")
    observations = []
    for seq in product((0, 1), repeat=3):
        after = [b for a, b in zip(seq, seq[1:]) if a]
        if after:
            observations.append(after)
    equal_sessions = portion(portion(v) for v in observations)
    equal_rolls = portion(b for v in observations for b in v)
    check((len(observations), equal_sessions, equal_rolls), (6, F(5, 12), F(1, 2)), "短序列")
    print("十次内出现四连败 251/1024 ｜ 按局和按机会", equal_sessions, equal_rolls)


def towers():
    # A 空地，B 底层，C 已交，D 再无法交件。穷举每拍独立的有风/无风。
    def trace(winds, blown):
        s = "A"
        for wind in winds:
            if s == "A":
                s = "A" if wind else "B"
            elif s == "B":
                s = blown if wind else "C"
        return s

    def counts(n, blown="A"):
        return Counter(trace(w, blown) for w in product((0, 1), repeat=n))

    for n, row in enumerate([(1, 0, 0), (1, 1, 0), (2, 1, 1), (3, 2, 3), (5, 3, 8)]):
        check(tuple(counts(n)[s] for s in "ABC"), row, f"沙塔第{n}拍")
    check((counts(5)["C"], counts(6)["C"]), (19, 43), "平均六拍仍有人没交")
    check(counts(4, "B")["C"], 11, "保底层")
    check(counts(4, "D"), Counter(A=1, B=1, C=7, D=7), "坏模具")
    for a, b, reset in [(6, 4, True), (4, 2, False)]:
        check((a, b), (1 + F(a + b, 2), 1 + F(a if reset else b, 2)), "平均等待方程")
    print("沙塔四拍内交件", *(F(counts(4, b)["C"], 16) for b in "ABD"))


def shuffles():
    def orders(sizes):
        end = Counter()
        for picks in product(*(range(n) for n in sizes)):
            result = list("ABC")
            for pos, index in zip((2, 1, 0), picks):
                result[pos], result[index] = result[index], result[pos]
            end["".join(result)] += 1
        return end

    even = Counter("".join(p) for p in permutations("ABC"))
    check(orders([3, 2]), even, "从剩余区域取")
    check(orders([3, 3]), even + Counter(["ABC", "ACB", "CAB"]), "两次全取")
    check(orders([3, 3, 3]), Counter({k: 4 for k in even}) + Counter(["ACB", "CAB", "BAC"]), "三次全取")
    check(Counter(i % 3 for i in range(8)), Counter({0: 3, 1: 3, 2: 2}), "取余")
    print("洗牌指令", *(sum(orders(s).values()) for s in ([3, 2], [3, 3], [3, 3, 3])))


def costs():
    def album(coins, error, specialist, rule):
        price = int(error and not specialist and rule != "free")
        before = coins - price if rule == "now" else coins
        admitted = before >= 2
        deposit = 2 * admitted
        during = before - deposit
        final = during + deposit - (price if rule == "later" else 0)
        return before, admitted, final

    check([album(*row, "now") for row in [(2, 0, 0), (2, 1, 0), (2, 1, 1), (3, 1, 0)]],
          [(2, True, 2), (1, False, 1), (2, True, 2), (2, True, 2)], "开场押金")
    check([album(2, True, False, rule) for rule in ("later", "free")],
          [(2, True, 1), (2, True, 2)], "延期与免收")
    for rule in ("later", "free", "now"):
        check(album(1, True, False, rule)[1], False, "一枚进不了场")
        check(album(2, True, True, rule), (2, True, 2), "专长免交")
    seen = []
    for own, a, b in [(2, 4, 0), (1, 4, 0), (1, 4, 2)]:
        seen.append((own, max(own, a, b), own + (a + b)//2, own + max(a, b)//2))
    check(seen, [(2, 4, 4, 4), (1, 4, 3, 3), (1, 4, 4, 3)], "四种协助")
    pass_rows = [tuple(x >= 4 for x in col) for col in zip(*seen)]
    check(len(set(pass_rows)), 4, "三次足以区分")
    for n in range(3):
        check(len({row[:n] + row[n+1:] for row in pass_rows}) < 4, True, "删一行就有重合")
    check([(t, t >= 2, t >= 3) for t in range(1, 4)],
          [(1, False, False), (2, True, False), (3, True, True)], "影社放完和兼顾票选")
    print("影展、协助和影社通过")


def whale():
    cards = list(product("LR", ("near", "far")))
    # 每个目标先选择一套看签前能执行的摆法，再看签选择收尾。
    def possible(skill, choice, card, beats, partner):
        side, distance = card
        double = choice == "both"
        up = double or choice == side or (skill == "long" and distance == "near")
        if beats == 1:
            yield up, False, False
            return
        for move in ["moon"] + ([] if up else ["jump"] + (["turn"] if skill == "turn" else [])):
            for help_ in (["moon", "sing"] if partner else ["none"]):
                jump = up or move in ("jump", "turn")
                moon = not double and (move in ("moon", "turn") or help_ == "moon")
                yield jump, moon, help_ == "sing"

    def best(skill, beats, want, partner=False):
        options = ["L", "R"] + (["both"] if skill == "both" else [])
        def works(choice, card):
            return any(all(final[:want]) for final in possible(skill, choice, card, beats, partner))
        return max(sum(works(choice, card) for card in cards) for choice in options)

    table = []
    for skill in ("none", "both", "long", "turn"):
        row = (best(skill, 1, 1), best(skill, 2, 1), best(skill, 2, 2))
        table.append(row)
        check((best(skill, 2, 2, True), best(skill, 2, 3, True)), (4, row[2]), "分工")
    check(table, [(2, 4, 2), (4, 4, 2), (3, 4, 3), (2, 4, 4)], "鲸与月")
    check([(a + c, min(a, c)) for a, _, c in table[1:]], [(6, 2), (6, 3), (6, 2)], "混合场次")
    waves = [(side, side if d == "near" or i == 0 else ("R" if side == "L" else "L"))
             for side, d in cards for i in (0, 1)]
    scores = [sum((l if wave == "L" else r) == side for side, wave in waves)
              for l, r in product("LR", repeat=2)]
    check(scores, [4, 6, 2, 4], "背面提示")
    print("鲸和月亮", table, "｜ 八张签上四种选法", scores)


if __name__ == "__main__":
    for exercise in (recordings, thresholds, streaks, towers, shuffles, costs, whale):
        exercise()
    print("PASS")
