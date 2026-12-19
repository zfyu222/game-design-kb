"""复核输入、答卷、改动与评审计数。内容是否正确由人工逐行判断。"""
import json
from pack import TAGS, GROUPS, checks, read
from review import patches, signatures, ORDER, BAD, GOOD, ROWS
from publish import page
from oracle import verify


def load(key):
    return json.loads(read(key+".json"))


def main():
    assert checks()==load("inputs") and signatures()==load("originals")
    assert page()==read("read.html")
    assert len(BAD)==9 and len(GOOD)==6 and set(load("examples"))==set(ROWS)
    assert set(load("dispatch"))=={"N","B","R","right"}
    for name,item in load("dispatch").items():
        assert item["model"]=="deepseek-v4.1-flash" and item["effort"]=="max"
    verify()
    print("编号 选中错行 修好 误删 新错 最长 总非空白字符")
    for key in ("editor","second","final"):
        rows=load(key)
        assert set(rows)==set(TAGS)
        print(key)
        for t in TAGS:
            changes=patches(t)
            missed,lost,introduced=[set(rows[t][s]) for s in ("miss","lost","new")]
            assert missed<=set(BAD) and lost<=set(GOOD) and introduced<=set(ROWS)
            assert set(BAD)-missed<=changes.keys() and lost|introduced<=changes.keys()
            lengths=[a[2] for a in changes.values()]
            assert max(lengths,default=0)<=120
            print(t,len(set(BAD)&changes.keys()),len(BAD)-len(missed),len(lost),len(introduced),
                  max(lengths,default=0),len("".join(read(t+".txt").split())))
    a,b=load("editor"),load("second")
    for field in ("miss","lost","new"):
        print("分歧",field,[t+" "+row for t in TAGS for row in sorted(set(a[t][field])^set(b[t][field]))])
    for key,groups in (("left",ORDER),("right",ORDER[::-1])):
        votes=load(key)
        assert len(votes)==2
        for v,g in zip(votes,groups):
            assert v["pick"] and set(v["pick"])<=set(g) and v["why"] and v["risk"]
        print(key,[v["pick"] for v in votes])


if __name__=="__main__":
    main()
