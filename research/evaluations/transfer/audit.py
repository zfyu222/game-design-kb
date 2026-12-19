"""核对输入、阅读量、匿名稿、评分分歧和两轮配对。审核文章含义仍须读原稿。"""
import sys
sys.dont_write_bytecode=True
import re, json
from pathlib import Path
from prep import D, P, load, save, sha, read, GROUPS, TAGS, group, base, build
sys.path.insert(0,str(D/"research"))
from route import suggest

RISK={"camp":[1,2,3,4,6],"wheel":[1,3,4,6]}


def parts(t):
    a=read(P/(t+".txt"))
    headings=list(re.finditer(r"(?m)^(营地|转盘)[ \t]*$",a))
    titles=["营地","转盘"][::(-1 if group(t)[0] else 1)]
    assert [m[1] for m in headings]==titles,t
    i=headings[1].start()
    result=[a[:i].strip(),a[i:].strip()]
    return result[::-1] if group(t)[0] else result


def capture(folder):
    records={}
    dispatch={}
    for t in TAGS:
        n,k=group(t)
        prompt=read(folder/(t+".md"))
        assert sha(prompt)==load(("new" if k==2 else "old")+"_inputs")[t]
        assert prompt==build(folder,t)
        log=folder/t/"log.jsonl"
        req=[json.loads(s) for s in read(log).splitlines()] if log.exists() else []
        assert len(req)<=3 and (k or not req)
        if t in "".join(GROUPS["Flash"]):
            row=json.loads(read(folder/(t+".out")))["result"]
            dispatch[t]={key:row[key] for key in ("taskId","dispatchId","agent","model","effort","state")}
        records[t]={"sha":sha(read(P/(t+".txt"))),"input":len(prompt),"lookup":req}
    save("records",records)
    save("dispatch",dispatch)


def check():
    assert base()==load("input")
    records=load("records")
    assert set(records)==set(TAGS)
    for version in ("old","new"):
        hashes=load(version+"_inputs")
        assert set(hashes)=={t for t in TAGS if (group(t)[1]==2)==(version=="new")}
        assert all(re.fullmatch("[0-9a-f]{64}",v) for v in hashes.values())
        for t in hashes:
            if group(t)[1]==0:
                assert sha(build(P,t))==hashes[t]
    dispatch=load("dispatch")
    assert set(dispatch)==set("".join(GROUPS["Flash"]))
    for r in dispatch.values():
        assert r["agent"]=="codebuddy" and r["model"]=="deepseek-v4.1-flash" and r["effort"]=="max"
    for key in ("old","new"):
        m=load(key)
        assert sha(m["core"])==m["index"]["core.md"]
        assert m["initial"].startswith(m["core"]+"\n\n"+m["role"])
        print(key,"常驻",len(m["core"]),"初始知识",len(m["initial"]))
    current=suggest("评审",read(P/"camp.md")+"\n"+read(P/"wheel.md"))
    print("当前工具是否复现当时的推荐",load("new")["initial"].endswith(current) and bool(current))
    for t in TAGS:
        r=records[t]
        assert sha(read(P/(t+".txt")))==r["sha"]
        lengths=[len("".join(x.split())) for x in parts(t)]
        print(t,"篇幅",lengths,"过长" if max(lengths)>450 else "合规","输入",r["input"],
              "另查",len(r["lookup"]),sum(len(v) for _,v in r["lookup"]))
    print("主动查询总次数",sum(len(x["lookup"]) for x in records.values()))


def results(source):
    return load("editor") if source=="editor" else (load("first")|load("second"))


def report(rows):
    assert set(rows)==set(TAGS)
    for model,groups in GROUPS.items():
        cols=[]
        for tags in zip(*groups):
            totals=[0,0]
            risk=hard=0
            for t in tags:
                for j,key in enumerate(("camp","wheel")):
                    bits=rows[t][key]
                    assert re.fullmatch("[01]{8}",bits)
                    totals[j]+=bits.count("1")
                    risk+=sum(int(bits[i-1]) for i in RISK[key])
                assert set(rows[t]["violate"])<=set(RISK)
                hard+=len(rows[t]["violate"])
            cols.append((sum(totals),risk,hard))
            print(model,"".join(tags),"两题",totals,"合计、主风险、违规",cols[-1])
        print("达标",all(cols[2][0]>a and cols[2][1]>=b and cols[2][2]<=c for a,b,c in cols[:2]))


if __name__=="__main__":
    if "--capture" in sys.argv:
        capture(Path(sys.argv[-1]))
    check()
    if "--inputs" not in sys.argv:
        from reader import render
        assert render()==read(P/"compare.html"),"对照页与原稿或评分不一致，请重建并复查"
        a,b=results("editor"),results("review")
        for rows in (a,b):
            report(rows)
        print("不同判定",[(t,key,i+1) for t in TAGS for key in RISK
                        for i,(x,y) in enumerate(zip(a[t][key],b[t][key])) if x!=y])
