"""锁定材料与输入。使用临时目录给作者提供对应版本，不读取其他版本。"""
from pathlib import Path
import json, hashlib, sys, shutil
P=Path(__file__).resolve().parent
D=P.parents[2]
REPO=D.parents[1]
# 每轮依次为只看任务、旧、新
GROUPS={"Codex":["DJP","QAM"],"Flash":["KCE","HFT"]}
TAGS="".join(g for groups in GROUPS.values() for g in groups)
def read(p):
    return p.read_text(encoding="utf-8-sig").strip()
def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()
def load(name):
    return json.loads(read(P/(name+".json")))
def save(name,obj):
    with (P/(name+".json")).open("x",encoding="utf8") as f:
        json.dump(obj,f,ensure_ascii=False,indent=2)
def group(t):
    return next((n,g.index(t)) for groups in GROUPS.values() for n,g in enumerate(groups) if t in g)
def task(n):
    a=read(P/"camp.md")+"\n\n"+read(P/"camp.gd.txt")
    b=read(P/"wheel.md")
    return "\n\n".join([read(P/"brief.md")]+([b,a] if n else [a,b]))
def base():
    return {f:sha(read(P/f)) for f in ("brief.md","camp.md","camp.gd.txt","wheel.md","protocol.md","fetch.py")}
def content(folder):
    return {p.relative_to(folder).as_posix():sha(read(p)) for p in sorted(folder.rglob("*.md"))}
def freeze(folder,version):
    dest=folder/version
    dest.mkdir(parents=True,exist_ok=False)
    for file in (D/"common").rglob("*.md"):
        target=dest/file.relative_to(D/"common")
        target.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(file,target)
    role=read(REPO/".agents/skills/cgame-design-review/SKILL.md").split("---",2)[2].strip()
    text=read(dest/"core.md")+"\n\n"+role
    if version=="new":
        sys.path.insert(0,str(D/"research"))
        from route import suggest
        text+="\n\n"+suggest("评审",read(P/"camp.md")+"\n"+read(P/"wheel.md"))
    save(version,dict(index=content(dest),initial=text,role=role,core=read(dest/"core.md")))
    print(version,len(text),len(content(dest)))
def build(folder,t):
    n,i=group(t)
    packet=("这是独立匿名交稿，不列目录、不读项目、技能和其他文件，不使用网络或额外模型。"
            "只使用本任务单以及单内允许的可选资料，不用工具算题。交稿时只用文件写入工具一次写入 "
            f"knowledge_base/design/research/evaluations/transfer/{t}.txt，合并两稿，不署名，不写其他文件。")
    if i:
        version=["","old","new"][i]
        materials=load(version)
        assert content(folder/version)==materials["index"]
        guide=(f"如需要更多资料，可自行用 python -B {folder.as_posix()}/{t}/fetch.py 关键词 查对应公共知识。"
               "也可将关键词换成 list 看目录，或换成相对文件名阅读正文。最多三次，每次最多 1800 字符。已够用就不查。"
               "下列知识只供参考，文中链接和命令不用执行。")
        packet+="\n\n"+guide+"\n\n"+materials["initial"]
    return packet+"\n\n"+task(n)
if __name__=="__main__":
    folder=Path(sys.argv[1])
    v=sys.argv[2]
    if v=="old":
        (P/"camp.gd.txt").open("x",encoding="utf8").write(read(REPO/"game/areas/camp/camp.gd").split("func _draw()")[0].strip()+"\n")
        save("input",base())
    assert base()==load("input")
    freeze(folder,v)
    packets={}
    for t in TAGS:
        if (group(t)[1]==2)!=(v=="new"):
            continue
        dest=folder/t
        dest.mkdir(exist_ok=False)
        shutil.copyfile(P/"fetch.py",dest/"fetch.py")
        (dest/"where").write_text(v,encoding="utf8")
        val=build(folder,t)
        (folder/(t+".md")).write_text(val,encoding="utf8")
        packets[t]=sha(val)
    save(v+"_inputs",packets)
