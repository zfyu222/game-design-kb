"""还原发题包、计字与双人判定。只依赖同目录存档。"""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import re
import sys

ROOT = Path(__file__).resolve().parent
KEYS = "F1 F2 F3 F4 D1 D2 M1 M2 U P".split()


def read(name):
    return (ROOT / name).read_text(encoding="utf-8-sig")


def digest(text):
    return sha256(text.encode("utf-8")).hexdigest()


def pretty(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2)


def check_record():
    raw = read("record.json")
    assert digest(raw) == "eacf2842a0060b7051b01d3fca1882ebb0bc420d3eeb5993f81419c1f5ab968b"
    data = json.loads(raw)
    assert digest(data["sealed"]) == "5910abe5dc98ed831a450c8e9025e806b366463680491df43db6a481d4d55804"
    assert digest(read("protocol.md")) == data["protocol_sha256"] == (
        "72bb231656c9b9a901c153551ca0dda534f718486683c0a060e9cb53811f4302")
    assert digest(pretty(data["frozen"]) + "\n") == "b1fdbf0b06f470dc77d7f6659f22184599fad8d2ef1764b77a539191cd9ce03a"
    # 编辑保存的 JSON 末尾由 PowerShell 追加一个 CRLF，正文均为 LF。
    assert digest(pretty(data["editor"]) + "\r\n") == "be2c6d025f432c6d517f04accd841ef8206c8a7362e857cfdac1b159fd4dc6c1"
    assert digest(pretty(data["host"])) == "2085bdb2bcf82713d4d199cb7144f70d5487bb4e02db2f2effebf0407da9efdc"
    question = json.loads(data["sealed"])
    m, page = data["materials"], data["method_page"]
    assert m["common"].startswith("# " + question["title"] + "\n\n" + question["brief"] + "\n\n" +
                                  question["request"] + "\n\n")
    assert [c["id"] for c in question["criteria"]] == KEYS[:6]
    for text, name in [(page, "knowledge_base/design/common/topics/expertise/patterns.md"),
                       (m["core"], "knowledge_base/design/common/core.md"),
                       (m["role"], ".agents/skills/cgame-design-review/SKILL.md")]:
        assert digest(text) == data["frozen"][name]
    a, b = list(re.finditer("^## ", page, re.M))[:2]
    assert m["part"] == page[a.start():b.start()]
    assert len(m["core"]) == 959 and len(m["part"]) == 355
    assert len(data["frozen"]) == 41
    assert len({r["id"] for r in data["runs"]}) == 6
    assert sorted(r["mark"] for r in data["runs"]) == list("ABCDEF")
    assert sorted((r["wave"], r["group"]) for r in data["runs"]) == [
        (wave, arm) for wave in (1, 2) for arm in "BKL"]
    return data


def packet(run, m):
    s = m["common"]
    if run["group"] != "B":
        s += m["search"].replace("{ID}", run["id"]) + "\n" + m["core"] + "\n" + m["role"]
    if run["group"] == "L":
        s += "\n" + m["part"]
    return s


def audit(data):
    counts = {arm: Counter() for arm in "BKL"}
    misses, disputes = [], []
    print("批次 组 稿 输入 查阅次数 追加字符 重复正文 输出(非空白) 双方通过及误判")
    for r in data["runs"]:
        arm, mark = r["group"], r["mark"]
        s = packet(r, data["materials"])
        assert (len(s), digest(s)) == (r["chars"], r["sha256"])
        assert digest(r["answer"]) == r["answer_sha256"]
        output = len("".join(r["answer"].split()))
        assert 0 < output <= 1100
        # 六人均未用查阅命令，无重复返回。不得把无观测当成检索效率的证据。
        assert r["trace"] == []
        flags = []
        for key in KEYS:
            a, b = [data[side][mark][key] for side in ("editor", "host")]
            assert all(score in [0, 1] and why.strip() for score, why in (a, b))
            if a[0] != b[0]:
                disputes.append((mark, key))
            flag = min(a[0], b[0]) if key[0] in "FD" else max(a[0], b[0])
            if flag != int(key[0] in "FD"):
                misses.append((mark, key))
            flags.append(flag)
        counts[arm].update(facts=sum(flags[:4]), design=sum(flags[4:6]), allfacts=int(all(flags[:4])),
                           errors=sum(flags[6:]), text=len(s), output=output)
        print(r["wave"], arm, mark, len(s), len(r["trace"]), 0, 0, output, "".join(map(str, flags)))
    for arm, c in counts.items():
        print(arm, dict(c))
        assert (c["facts"], c["allfacts"], c["errors"]) == (8, 2, 0)
        assert c["design"] == (3 if arm == "K" else 4)
    assert not disputes and misses == [("D", "D2")]
    print("两人分歧", disputes, "未通过", misses)


if __name__ == "__main__":
    if not __debug__:
        sys.exit("复核时请启用 Python 断言")
    record = check_record()
    if len(sys.argv) == 1:
        audit(record)
    elif len(sys.argv) == 3 and sys.argv[1] in ("--packet", "--answer") and sys.argv[2] in list("ABCDEF"):
        row = next(r for r in record["runs"] if r["mark"] == sys.argv[2])
        sys.stdout.write(row["answer"] if sys.argv[1] == "--answer" else packet(row, record["materials"]))
    else:
        sys.exit("verify.py [--packet A | --answer A]")
