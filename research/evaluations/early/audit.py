"""核对发题时快照、稿件和逐项统计。封存时运行一次 --capture <任务单目录>。"""
import json,re,sys
sys.dont_write_bytecode=True
from prepare import P,TAGS,read,sha,spec,Path

def load(name):
    return json.loads(read(P/(name+".json")))

def capture(folder):
    common=spec("B")
    records={}
    for t in TAGS:
        packet=read(folder/(t+".txt"))
        assert packet==spec(t)
        row={"draft":sha(read(P/(t+".txt")))}
        log=P/(t+".query.json")
        row["lookup"]=sha(read(log)) if log.exists() else None
        if t in "NV":
            result=json.loads(read(folder/(t+".out")))["result"]
            row["receipt"]={k:result[k] for k in ("agent","model","effort","dispatchId","taskId","state")}
        records[t]=row
    # B 是共同任务单，保存其中的技能和摘要，以后可在不依赖现行技能的情况下复原。
    body=common.split("\n\n",1)[1].split("\n\n"+read(P/"brief.md"))[0]
    with (P/"archive.json").open("x",encoding="utf8") as f:
        json.dump(dict(body=body,records=records),f,indent=2,ensure_ascii=False)

def check():
    sealed,archive=load("sealed"),load("archive")
    for file,digest in sealed.items():
        if file not in TAGS:
            assert sha(read(P/file))==digest
    for t in TAGS:
        v=spec(t)
        packet=v.split("\n\n",1)[0]+"\n\n"+archive["body"]+"\n\n"+read(P/"brief.md")+v.split("\n\n"+read(P/"brief.md"),1)[1]
        assert sha(packet)==sealed[t]
        s=read(P/(t+".txt"))
        row=archive["records"][t]
        assert sha(s)==row["draft"]
        log=P/(t+".query.json")
        assert row["lookup"]==(sha(read(log)) if log.exists() else None)
        if t in "NV":
            r=row["receipt"]
            assert (r["agent"],r["model"],r["effort"])==("codebuddy","deepseek-v4.1-flash","max")
        n=len("".join(s.split()))
        assert n<=500
        print(t,"任务单",len(packet),"交稿",n,"另查",int(bool(row["lookup"])))
    a,b=load("editor"),load("blind")
    for source in (a,b):
        assert set(source)==set(TAGS)
        for model,pair in (("Codex","BY"),("Flash","NV")):
            scores=[]
            for t in pair:
                bits=source[t]["bits"]
                assert re.fullmatch("[01]{10}",bits)
                scores.append((bits.count("1"),bits[1:5].count("1"),len(source[t]["violations"])))
            print("主评" if source is a else "独立",model,"总分、关键、违规",scores)
    print("分歧",[(t,i+1) for t in TAGS for i,(x,y) in enumerate(zip(a[t]["bits"],b[t]["bits"])) if x!=y])
if __name__=="__main__":
    if "--capture" in sys.argv:
        capture(Path(sys.argv[-1]))
    check()
