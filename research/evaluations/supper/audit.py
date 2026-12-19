"""核对原稿、改稿和两次独立意见，不能替代读原文。"""
from pathlib import Path
from hashlib import sha256
import json
import sys

HERE = Path(__file__).resolve().parent
GROUPS = {"仅需求":"BF", "一般提醒":"DC", "设计指引":"AE"}
TAGS = "ABCDEF"


def read(name):
    return (HERE/name).read_text(encoding="utf-8-sig").strip()


def check_originals():
    assert len(read("design.md")) == len(read("general.md")) == 281
    fields = ["protocol.md","brief.md","change.md","general.md","design.md"] + [k+".txt" for k in TAGS]
    return {f:sha256(read(f).encode()).hexdigest() for f in fields}


def judge(stage, number):
    doc = json.loads(read(stage+str(number)+".json"))
    if stage == "first":
        assert len(set(doc["picks"])) == len(doc["picks"]) <= 2
        assert set(doc["picks"]) <= set(TAGS)
    assert set(doc["works"]) == set(TAGS)
    for row in doc["works"].values():
        assert len(row["score"]) == (3 if stage == "first" else 4)
        assert set(row["score"]) <= {"0","1"}
    return doc


def count(tag, suffix):
    return len("".join(read(tag+suffix+".txt").split()))


if __name__ == "__main__":
    if "--freeze" in sys.argv:
        with (HERE/"frozen.json").open("x",encoding="utf8") as f:
            json.dump(check_originals(),f,indent=2)
        sys.exit()
    assert check_originals() == json.loads(read("frozen.json"))
    for stage in ["first","second"]:
        docs = [judge(stage,i) for i in (1,2)]
        if stage=="first":
            print("想玩",*[d["picks"] for d in docs])
        for group, tags in GROUPS.items():
            for tag in tags:
                n = count(tag,"" if stage=="first" else "2")
                print(stage,group,tag,n,"超长" if n>(520 if stage=="first" else 280) else "合规",
                      *[d["works"][tag]["score"] for d in docs])
        for d in docs:
            print("逐项通过",*[sum(int(row["score"][i]) for row in d["works"].values())
                          for i in range(3 if stage=="first" else 4)])
