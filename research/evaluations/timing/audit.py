"""在本目录执行 python audit.py，复算同稿偏好和事先约定的事实项。"""
import json
from hashlib import sha256
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
TAGS = "ABCDEF"
STAGES = ("自由原稿","前置原稿","单纯重写","普通复读","后置提醒","前置提醒")
KEY = {"desk":"DBCEAF","bell":"AEFBDC"}
PAIRS = [(4,3),(4,2),(4,0),(5,4),(5,1),(3,0),(2,0)]


def read(f):
    return (HERE/f).read_text(encoding="utf-8-sig").strip()


def save_or_verify(label, files):
    digest = {f:sha256(read(f).encode()).hexdigest() for f in files}
    file = HERE / (label+".json")
    if "--"+label in sys.argv:
        with file.open("x",encoding="utf8") as out:
            json.dump(digest,out,indent=2,ensure_ascii=False)
        print(label,len(digest))
        return True
    assert digest == json.loads(read(file.name)), label
    return False


def ranks(doc):
    assert sorted("".join(doc["order"])) == list(TAGS)
    assert all(group for group in doc["order"])
    assert set(doc["works"]) == set(TAGS)
    for tag in TAGS:
        code = doc["works"][tag]["score"]
        assert len(code)==3 and not set(code)-{"1","0"}
    return {tag:i+1 for i,group in enumerate(doc["order"]) for tag in group}


def main():
    prompts = ["../rewrite/general.md","../rewrite/method.md","brief.md","edit.md","desk.md","bell.md","protocol.md"]
    assert [len(read(f)) for f in prompts[:2]]==[215,215]
    if save_or_verify("inputs",prompts):
        return
    for label, keys in [("originals",slice(0,2)),("edits",slice(2,6))]:
        if save_or_verify(label, [f"{q}-{k}.txt" for q,tags in KEY.items() for k in tags[keys]]):
            return
    for q,tags in KEY.items():
        print(q)
        judges=[json.loads(read(f"judge{i}.json"))[q] for i in (1,2)]
        orders=list(map(ranks,judges))
        for name, tag in zip(STAGES,tags):
            n=len("".join(read(f"{q}-{tag}.txt").split()))
            print(tag,name,n,"超长" if n>440 else "合规","顺位",*[r[tag] for r in orders],
                  "事实",*[j["works"][tag]["score"] for j in judges])
        for x,y in PAIRS:
            print(STAGES[x],"/",STAGES[y],*[("平" if r[tags[x]]==r[tags[y]] else
                "前" if r[tags[x]]<r[tags[y]] else "后") for r in orders])


if __name__=="__main__":
    main()
