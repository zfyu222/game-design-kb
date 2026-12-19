"""复核 V1 修订、练习数字及匿名稿。无法用脚本判断学习效果或选稿质量。"""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import lookup
import route

COMMON = HERE.parents[1] / "common"


def read(path):
    return path.read_text(encoding="utf-8-sig")


def terms():
    entries = list(lookup.entries())
    counts = Counter(ref for _, _, ref, _ in entries)
    shared = {k for _, k, ref, _ in entries if counts[ref] > 1}
    sources = {k for _, k, ref, _ in entries if ref.startswith("../research/")}
    quick = lookup.quick_answers()
    assert (sum(v > 1 for v in counts.values()), len(shared), len(sources), len(shared & sources)) == (10, 26, 39, 6)
    assert shared | sources <= quick.keys()
    assert len(set(quick.values())) == len(quick)
    for title, k, ref, hint in entries:
        if k not in shared | sources:
            continue
        line = quick[k]
        assert len(line) <= 60 and line not in hint, k
        for expand in (True, False):
            assert lookup.lookup([k], expand).splitlines()[1] == line, k
        for query in (k, *title.split(" · ")):
            key, _, dest, answer = next(route.recommend("设计", query))
            assert (key, dest, answer) == (k, ref, line), query
    assert quick["input_randomness"] not in lookup.lookup(["input_randomness#先生成和先知道有何不同"], True)
    print("共用定位和研究区共", len(shared | sources), "个短答，路由和查词一致。")


def examples():
    gift = read(COMMON / "topics/trade/model.md")
    for lost in (0, 5):
        total = (8 - lost) + (2 + 5)
        assert f"{total} 枚" in gift
    fight = read(COMMON / "topics/combat/patterns.md")
    assert (2 - 1) * 10 < 2 * 6 < 2 * 10
    assert all(x in fight for x in ("共 20", "只能打 12", "只能打 10"))
    test = read(COMMON / "topics/playtest/patterns.md")
    groups = [[(27, 30), (0, 1), (0, 1)], [(1, 1), (1, 1), (0, 1)]]
    tries = [Fraction(sum(x for x, _ in g), sum(n for _, n in g)) for g in groups]
    players = [Fraction(sum(x > 0 for x, _ in g), len(g)) for g in groups]
    assert tries[0] > tries[1] and players[0] < players[1]
    assert all(str(f) in test for f in tries + players)
    guide = read(COMMON / "guide.md").split("## 自己试一次")[1]
    problems, answers = guide.split("## 做完再对照")
    assert len(re.findall(r"^[1-4]\. ", problems, re.M)) == 4
    assert answers.count("<details>") == answers.count("</details>") == 4
    assert 10 - 9 < 3 <= 10 and "只剩 1 元" in answers
    print("赠礼、换武器、重复尝试及四题结构通过。")


def trial():
    root = HERE / "trial"
    data = json.loads(read(root / "key.json"))
    for name, digest in data["sha256"].items():
        assert sha256((root / name).read_bytes()).hexdigest() == digest, name
    parts = {}
    for seat in ("P", "U"):
        parts[seat] = [s.strip() for s in re.split(r"(?m)(?=^雪地邮差)", read(root / (seat + ".txt")).strip())]
        a, b = parts[seat]
        assert a.startswith("合印坊") and b.startswith("雪地邮差")
        sizes = [len("".join(s.split())) for s in (a, b)]
        assert max(sizes) <= 400
        print(seat, "按题非空白字符", sizes)
    first, second = data["order"]
    assert set(first.values()) == {"U", "P"} and list(first.values()) == list(second.values())[::-1]
    packed = [f"【{label}稿】\n{parts[seat][i]}" for i, row in enumerate(data["order"]) for label, seat in row.items()]
    assert "\n\n".join(packed) + "\n" == read(root / "pack.txt")
    assert all(f"{label}稿" in read(root / "verdict.txt") for label in [*first, *second])
    # 第 n 格先检查，恰在 n 格完成不算收到。
    assert 7 + 2 == 9 and 6 + 2 < 9
    assert 8 + 2 < 11 and 9 + 2 == 11
    print("题面、约定、两份原稿及说明、匿名稿的哈希与分组复原通过。")


if __name__ == "__main__":
    terms()
    examples()
    trial()
