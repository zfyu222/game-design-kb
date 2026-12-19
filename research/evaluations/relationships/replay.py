"""把已发的 8 段经过复为布尔条件。另查能骗过这 8 段的两种误写。"""
from itertools import product
from verify import check, restore


# 留雷许可、代管副梨是否卖出及退款情况、可直交、排练情况、仍有摊、今日红绸。
# 本题的卖梨都指交接中同一桩旧事。别的刻音师另立委托不在范围内。
ROWS = [
    (1, "none", 0, "ready", 1, 1),
    (1, "refunded", 0, "ready", 1, 1),
    (1, "refunded", 1, "ready", 1, 1),
    (1, "refunded", 1, "early", 1, 1),
    (0, "refunded", 1, "quiet", 1, 0),
    (1, "refunded", 1, "quiet", 1, 0),
    (0, "refunded", 1, "quiet", 0, 0),
    (0, "none", 1, "quiet", 1, 0),
]


def decide(row):
    allowed, sale, direct, rehearsal, stalls, flag = row
    cut = allowed and (sale == "none" or direct)
    play = rehearsal != "early" and (flag or not stalls)
    return f"{int(cut)}{int(play)}"


def stricter(row):
    # 误以为旧款未退时连直交也不行。
    cut, play = decide(row)
    return ("0" if row[1] == "unpaid" else cut) + play


def looser(row):
    # 误以为市集收空可以抵消昨天的抢响。
    cut, play = decide(row)
    return cut + (play if row[4] else "1")


def expanded():
    # 只组合约定中可独立改变的条件。收市后红绸是否仍在不影响决定，合并。
    for a, b, c, d, (e, f) in product((0, 1), ("none", "refunded", "unpaid"),
                                       (0, 1), ("ready", "early", "quiet"),
                                       ((1, 1), (1, 0), (0, 0))):
        yield a, b, c, d, e, f


def replay():
    tests = restore()["question"]["tests"]
    check(len(tests) == len(ROWS), "题数")
    for test, row in zip(tests, ROWS):
        check(decide(row) == stricter(row) == looser(row) == test["key"], test["id"])
        print(test["id"], row, test["key"])
    rows = list(expanded())
    check(len(set(rows)) == 108 and set(ROWS).issubset(rows), "组合")
    print("题内两位角色各自遇到的条件", len({r[:3] for r in ROWS}), "/ 12，",
          len({r[3:] for r in ROWS}), "/ 9")
    for hypothesis, sample in [
        (stricter, (1, "unpaid", 1, "ready", 1, 1)),
        (looser, (1, "refunded", 1, "early", 0, 0)),
    ]:
        differences = [x for x in rows if decide(x) != hypothesis(x)]
        check(sample in differences, sample)
        print(hypothesis.__name__, "分歧", len(differences), "/ 108，例", sample,
              "应为", decide(sample), "误写", hypothesis(sample))
    # 改两个事实也能同时揪出两种错误，只改一项更利于定位。
    both = [x for x in rows if stricter(x) != decide(x) != looser(x)]
    check(both == [(1, "unpaid", 1, "early", 0, 0)], both)


if __name__ == "__main__":
    replay()
