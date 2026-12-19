"""复算第 50–60 课的纸面例子，并核对本轮依据与原书章表。"""
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent


def duel(hp, first, second):
    remaining = [hp, hp]
    turn = 0
    while min(remaining) > 0:
        remaining[1 - turn] -= (first, second)[turn]
        if remaining[1 - turn] <= 0:
            return turn
        turn = 1 - turn


def delivery(cook, ride, ready=0):
    pending = sent = 0
    for _ in range(3):
        pending += 3
        made = min(cook, pending)
        pending -= made
        ready += made
        moved = min(ride, ready)
        ready -= moved
        sent += moved
    return pending, ready, sent


def numbers():
    # 0 为先手，1 为后手。
    assert [duel(12, a, b) for a, b in [(3, 3), (3, 4), (4, 3)]] == [0, 1, 0]
    assert [duel(hp, 3, 4) for hp in (13, 9)] == [1, 0]
    # 七人用一个空座模拟轮空。每对恰好交手一次。
    for n in (7, 8):
        seats = list(range(8))
        games = []
        for _ in range(7):
            pairs = [tuple(sorted((seats[i], seats[-1-i]))) for i in range(4)]
            active = [(a, b) for a, b in pairs if b < n]
            assert len(active) == n // 2
            games.extend(active)
            seats = [seats[0], seats[-1], *seats[1:-1]]
        assert sorted(games) == list(combinations(range(n), 2))
        assert len(games) * 10 // (n // 2) == 70
    assert len(games) * 10 == 280
    stake = max(1, 10 - 100 // 20)
    assert stake * (2 * Fraction(4, 5) - 1) == 3
    assert Fraction(8, 2 + 8) == Fraction(4, 5)
    for x, y in product(range(11), repeat=2):
        if x + y == 0:
            continue
        p = Fraction(y, x + y)
        assert p * x - (1 - p) * y == 0

    assert delivery(2, 3) == delivery(2, 4) == (3, 0, 6)
    assert delivery(4, 3) == (0, 0, 9)
    assert delivery(2, 3, 6) == (3, 3, 9)
    assert delivery(2, 4, 6) == (3, 0, 12)
    dice = Counter(map(sum, product(range(1, 7), repeat=2)))
    assert dice[6] == 5 and dice[7] == 6 and sum(dice.values()) == 36
    assert [v for v in dice if dice[v] == max(dice.values())] == [7]
    assert sum(count for value, count in dice.items() if value >= 7) == 21
    assert sum(count for value, count in dice.items() if value <= 7) == 21
    assert 2 * dice[6] == 10 > dice[7] > dice[6]

    # 船也可以空驶或只带一人。把不满载的情况一起算。
    trips = [(0, 0), (1, 0), (2, 0), (0, 1)]
    scores = {(a + b, c + d): a + b + 5 * (c + d)
              for (a, c), (b, d) in product(trips, repeat=2)}
    assert [scores[k] for k in [(4, 0), (2, 1), (0, 2)]] == [4, 7, 10]
    assert [k for k, v in scores.items() if v >= 8] == [(0, 2)]
    total = 6 + 3 + 2
    assert total == 11 and total - 2 == 9 < 10 < total
    # 以分为单位，分别使用两处列出的金额。
    assert 4480 - 1400 - 672 - 360 - 538 == 1510
    assert 3200 - 500 - 480 - 256 - 384 == 1580
    assert 4480 * (100 - 15 - 8 - 12) == (1512 + 1400) * 100


def references():
    index = (HERE / "README.md").read_text(encoding="utf8")
    visited = set()
    for note in HERE.glob("*.md"):
        if note.name == "README.md":
            continue
        sections = re.findall(r"^## ([a-z]\d+)\n\n(.+)$", note.read_text(encoding="utf8"), re.M)
        assert sections, note
        for label, source in sections:
            book, number = re.search(r"\(\.\./chapters/([a-z_]+\.md)\) 第 (\d+) 章", source).groups()
            assert label[1:] == number and (book, number) not in visited, label
            visited.add((book, number))
            ledger = (HERE.parent / "chapters" / book).read_text(encoding="utf8")
            row, = [s for s in ledger.splitlines() if s.startswith("| " + number + " |")]
            fields = row.split("|")
            assert source.startswith(fields[2].strip() + " · ") and source.endswith(fields[4].strip()), label
            target = note.name + "#" + label
            assert "(../practice/" + target + ")" in row
            assert "[" + label.upper() + "](" + target + ")" in index
    assert len(visited) == 51 and len({book for book, _ in visited}) == 10


if __name__ == "__main__":
    numbers()
    references()
    print("已核对对战、赛程、积分、送餐、骰子、救人、工时和成本算例，以及 10 部书的 51 章定位。")
