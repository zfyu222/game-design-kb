"""第 40–44 课。只检查给定规则和算例，不预测真人行为。"""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import isclose, sqrt
from statistics import NormalDist, pvariance


def returns(matrix, weights):
    """固定另一方的权重，分别计算本方每个纯策略给行方的净分。"""
    assert min(weights) >= 0 and sum(weights) > 0
    assert all(len(row) == len(weights) for row in matrix)
    return [F(sum(x * y for x, y in zip(row, weights)), sum(weights)) for row in matrix]


def check_balance():
    sword = [[0, 2, -1], [-2, 0, 1], [1, -1, 0]]
    assert returns(sword, [1, 1, 2]) == [0] * 3
    # Game of Malkav，行方最大化、列方最小化同一张表的分数。
    matrix = [
        [0, 3, -2, -3, -4],
        [-3, 0, 5, -2, -3],
        [2, -5, 0, 7, -2],
        [3, 2, -7, 0, 9],
        [4, 3, 2, -9, 0],
        [5, 4, 3, 2, -11],
    ]
    transpose = list(zip(*matrix))
    rows = returns(matrix, [10, 0, 12, 0, 7])
    cols = returns(transpose, [0, 43, 0, 32, 0, 12])
    assert rows[4] == F(64, 29) > F(9, 29) > cols[3] == F(-62, 87)
    print("B25 原解，第五行与第四列", rows[4], cols[3])
    rows = returns(matrix, [0, 201, 224, 219, 154])
    cols = returns(transpose, [0, 359, 114, 255, 0, 70])
    assert rows == [F(x, 399) for x in (-559, 110, 110, 110, -460, 110)]
    assert cols == [F(x, 399) for x in (133, 110, 110, 110, 110)]
    assert max(rows) == min(cols) == F(110, 399)
    print("B25 新解的上界与下界", max(rows), min(cols))


def check_examples():
    draws = list(product(range(5), repeat=3))
    sets = {tuple(sorted(t)) for t in draws}
    assert (len(draws), len(sets)) == (125, 35)
    assert [sum({0, 1}.issubset(t) for t in group) for group in (draws, sets)] == [24, 5]
    seq = "ABCAABACBACDB"
    counts = Counter(zip(seq, seq[1:]))
    assert [counts["B", i] for i in "ABCD"] == [2, 0, 1, 0]
    assert [counts["C", i] for i in "ABCD"] == [1, 1, 0, 1]
    assert [3 + 1 + 3, 4, 4 - 1 + 3] == [7, 4, 6]
    assert pvariance(range(2, 13)) == 10
    assert isclose(sqrt(10), 3.16, abs_tol=0.005)
    assert isclose(NormalDist().cdf(-2 / 3), 0.2525, abs_tol=0.00005)
    dice = Counter(map(sum, product(range(1, 7), repeat=4)))
    assert [dice[n] for n in (13, 14, 15)] == [140, 146, 140]
    assert sum(dice.values()) == 1296
    for stop, expected in [(3, [5, 4]), (4, [5, 5])]:
        assert [sum(a <= t <= b for t in range(-3, stop + 1))
                for a, b in [(-2, 2), (0, 4)]] == expected
    print("P4、P26、B24、B31 与公共算例通过，四骰和 13–15 为 426/1296")


if __name__ == "__main__":
    check_balance()
    check_examples()
