"""在本目录运行，重算判分和盲选，校验输入、原稿及盲选页。"""
import json
import re
from collections import Counter
from pack import read, ROOT, GROUPS, manifest, sha
from readers import parts, TOPICS, ORDER
from repeat import fingerprints
from publish import render


def load(name):
    return json.loads(read(name+".json"))


def main():
    assert manifest()==load("inputs")
    assert fingerprints()==load("repeats")
    assert render()==read("read.html")
    assert {k for k in load("dispatch")}==set("TFKMVLW")|{"south"}
    assert all(row["model"]=="deepseek-v4.1-flash" and row["agent"]=="codebuddy"
               for row in load("dispatch").values())
    tags="".join(GROUPS.values())
    orig=load("originals")
    assert {t:sha(read(t+".txt")) for t in tags+"MVLW"}==orig
    ed,other,final=load("editor"),load("second"),load("final")
    delta=[]
    for t in tags:
        first,second,last=ed[t],other[t]["bits"],final[t]
        assert all(len(arr)==3 and all(re.fullmatch("[01]{4}",s) for s in arr)
                   for arr in (first,second,last))
        for j,(a,b,c) in enumerate(zip("".join(first),"".join(second),"".join(last))):
            assert c in (a,b)
            if a!=b:
                delta.append(t+TOPICS[j//4]+str(j%4+1))
        points=[s.count("1") for s in last]
        lengths=[len("".join(s.split())) for s in parts(t)]
        assert max(lengths)<=300
        print(t,"篇幅",lengths,"得分",points,"前两题",sum(points[:2]),"总分",sum(points))
    print("初评不同",delta)
    counts=Counter()
    for reviewer,order in (("north",ORDER),("south",ORDER[::-1])):
        picks=load(reviewer)
        assert len(picks)==6
        for i,row in enumerate(picks):
            ts=row["pick"]
            assert row["topic"]==TOPICS[i%3] and ts and set(ts)<=set(order[i//3])
            assert row["why"] and row["against"]
            for t in ts:
                index=next(g.index(t) for g in GROUPS.values() if t in g)
                counts[("题面","普通","节选")[index]]+=1/len(ts)
        print(reviewer,[row["pick"] for row in picks])
    print("两位评审的选择",dict(counts))


if __name__=="__main__":
    main()
