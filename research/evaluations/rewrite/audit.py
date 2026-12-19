"""核对封存输入、答卷和匿名评审。直接用 python audit.py 复算。"""
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
GROUPS = {"仅需求":"CF","普通提醒":"EB","策划提醒":"AD"}
TAGS = "ABCDEF"
TASKS = ("table","stage")


def read(f):
    return (HERE/f).read_text(encoding="utf-8-sig").strip()


def hashes(paths):
    return {f:hashlib.sha256(read(f).encode()).hexdigest() for f in paths}


def freeze(name, data):
    path = HERE/name
    if "--freeze" in sys.argv and not path.exists():
        with path.open("x", encoding="utf8") as out:
            json.dump(data,out,indent=2)
    assert data == json.loads(read(name)), name


def main():
    materials = ["brief.md","stage.md","../supper/B.txt","protocol.md","method.md","general.md"]
    assert len(read("general.md")) == len(read("method.md")) == 215
    freeze("inputs.json", hashes(materials))
    if "--inputs" in sys.argv:
        return
    files = [f"{tag}-{task}.txt" for tag in TAGS for task in TASKS]
    freeze("drafts.json", hashes(files))
    if "--freeze" in sys.argv:
        return
    judges = [json.loads(read(f"judge{i}.json")) for i in (1,2)]
    for task in TASKS:
        print(task)
        for judge in judges:
            result = judge[task]
            assert set(result["works"]) == set(TAGS)
            assert result["first"] in list(TAGS)+["原稿"] and result["second"] != result["first"]
            print("首选和候补",result["first"],result["second"])
        for label, tags in GROUPS.items():
            totals = [0]*4
            for tag in tags:
                size = len("".join(read(f"{tag}-{task}.txt").split()))
                pair = [j[task]["works"][tag]["score"] for j in judges]
                assert all(len(s)==4 and set(s)<=set("01") for s in pair)
                totals = [v+int(a==b=="1") for v,a,b in zip(totals,*pair)]
                print(tag, size, "超长" if size>450 else "合规", *pair)
            print(label, "两人都给过的稿数",totals)
        delta = [(k,i+1) for k in TAGS for i,(a,b) in enumerate(zip(*(j[task]["works"][k]["score"] for j in judges))) if a!=b]
        print("分歧",delta)


if __name__ == "__main__":
    main()
