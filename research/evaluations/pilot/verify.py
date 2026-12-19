"""在本目录或仓库根目录运行。Python 3.9+，不需安装依赖。"""
from pathlib import Path
from itertools import product
from hashlib import sha256
import json
import re
import sys

ROOT = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT.parents[1]))
from check_cases import audit


def read(name):
    return (ROOT / name).read_text(encoding="utf-8-sig")


def digest(text):
    return sha256(text.encode("utf8")).hexdigest()


def borrow(code, bug=0):
    who, said, delivery, heard, order = code
    promised = said == "Y" or (bug, said) in [(1, "Q"), (2, "R")]
    late = delivery != "T" or bug == 5
    if (bug, delivery) in [(3, "D"), (4, "N")]:
        late = False
    informed = set(who)
    if (heard == "1" and bug != 7) or bug == 6:
        informed = set("LZ")
    if bug == 8 and heard == "1":
        informed.remove(who)
    willing = set("LZ")
    if promised and late:
        willing -= informed
    if bug == 13:
        willing.add("Z")
    if bug == 14:
        willing.add("L")
    if bug == 15 and order == "X":
        willing = set("LZ")
    tue, wed = willing.copy(), willing.copy()
    if order != "X":
        if bug == 10 or (bug == 16 and order in willing):
            tue = set("LZ")
        elif bug == 11:
            tue.add("Z" if order == "L" else "L")
        elif bug != 9:
            tue.add(order)
        if bug == 12:
            wed.add(order)
    return "".join(str(int(p in day)) for day in [tue, wed] for p in "LZ")


def original(c):
    a, p, d, b, ticket = c
    out = ""
    for day, who in product([2, 3], "LZ"):
        forced = day == 2 and ticket == who
        broken = (who == a or b == "1") and p == "Y" and d in "DN"
        out += "1" if forced or not broken else "0"
    return out


def garage(data, card):
    question = read("garage.md")
    assert digest(question) == data["spec"]
    brief = question.split("## 题目\n\n")[1].split("\n\n## 留给")[0]
    notes = {"B": "", "S": "\n\n" + card, "L": "\n\n" + data["excerpt"]}
    all_bugs = set(range(1, 17))
    cases = {}
    for c in product("LZ", "QRY", "TDN", "01", "LZX"):
        code = "".join(c)
        assert borrow(code) == original(code)
        cases[code] = {i for i in all_bugs if borrow(code, i) != original(code)}
    assert len(cases) == 108
    assert set.union(*cases.values()) == all_bugs
    assert sum(16 in v for v in cases.values()) == 4
    for row in data["runs"]:
        msg = brief + notes[row["arm"]]
        assert digest(msg) == row["input"]
        passed, missed, bad = set(), set(all_bugs), []
        lines = row["text"].strip().splitlines()
        for line in lines:
            cols = line.split()
            if len(cols) != 2 or cols[0] not in cases or cols[0] in passed or original(cols[0]) != cols[1]:
                bad.append(line)
                continue
            passed.add(cols[0])
            missed -= cases[cols[0]]
        assert len(lines) == len(passed) == 6 and missed == {16}
        actions = [line.split()[0] for line in lines]
        checks = {i: (lambda code, b=i: borrow(code, b)) for i in all_bugs}
        result = audit(cases, original, checks, actions)
        assert result["hits"] == cases and result["missing"] == missed
        old, new, answer, gained = result["swaps"][0]
        updated = [new if s == old else s for s in actions]
        assert len(updated) == 6 and set.union(*(cases[s] for s in updated)) == all_bugs
        print("同预算替换", old, "→", new, answer, "补上", sorted(gained))
        print(row["arm"], row["round"], "输入", len(msg), "有效", len(passed),
              "错误行", bad, "检出", 16-len(missed), "漏", sorted(missed))
    # 给测试人员一份便于复核的参考解。每次选能多查出最多种错误的存档。
    left = set(all_bugs)
    while left:
        pick = max(cases, key=lambda s: len(cases[s] & left))
        assert cases[pick] & left
        print(pick, original(pick), "新检出", sorted(cases[pick] & left))
        left -= cases[pick]


def first(data):
    spec = read("protocol.md")
    assert digest(spec) == data["protocol"]
    brief, tail = spec.split("## 共同题面\n\n")[1].split("\n\n## 短版\n\n")
    card = tail.split("\n\n## 判据")[0]
    packs = {"B": brief, "K": brief + "\n\n" + data["core"] + "\n" + data["role"],
             "S": brief + "\n\n" + card}
    assert set(data["answers"]) == set("ABCDEF")
    for key, row in data["answers"].items():
        msg = packs[row["arm"]]
        assert digest(msg) == row["input"]
        assert digest(row["answer"]) == row["digest"]
        texts = re.split(r"(?m)^\s*[123]\s*$", row["answer"])[1:]
        assert len(texts) == 3 and all(0 < len("".join(t.split())) <= 300 for t in texts)
        a, b = [judgment[key]["bits"] for judgment in data["judges"]]
        assert all(re.fullmatch("[01]{12}", bits) for bits in [a, b])
        yes = [int(x == y == "1") for x, y in zip(a, b)]
        valid = sum(yes[3::4])
        print(key, row["arm"], row["round"], len(msg), a, b, "规则", sum(yes)-valid, "验证", valid)
    return card


def earlier_case():
    # 复用旧题自己的判定和两种既有误写，保持当时的答案和分数不变。
    sys.path.insert(0, str(ROOT.parent / "relationships"))
    from replay import ROWS, decide, expanded, looser, stricter
    wrong = {"误拒": stricter, "误放": looser}
    check = audit(expanded(), decide, wrong, ROWS)
    assert not check["detected"] and check["swaps"]
    old, new, outcome, added = check["swaps"][0]
    assert new == (1, "unpaid", 1, "early", 0, 0)
    assert added == set(wrong) and outcome == "10"
    print("旧题八条全漏，候选", new, outcome, "能同时揭出两种误写")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("请打开 Python 断言")
    raw = read("record.json")
    assert digest(raw) == "77e8b116b39cdd62445a0f512cc19e7d61bad9adffa37100575ed4c4368158de"
    data = json.loads(raw)
    garage(data["garage"], first(data))
    earlier_case()
