"""生成匿名作者任务，写到独立的临时目录。"""
from pathlib import Path
import sys, json, tempfile, hashlib
P=Path(__file__).resolve().parent
D=P.parents[2]
REPO=D.parents[1]
TAGS="BYVN"
EXTRA="开工时先选一件做错就得返工的事。只有拿不准时，才围绕它查一段，看能否改变取舍。写完盖住原需求，换一个动机不同的人只照正文操作。把会误做的第一步改清楚，再写出看到哪种实际行为会使你撤回哪条建议。不要交工作过程。"

def read(p):
    return p.read_text(encoding="utf-8-sig").strip()

def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()

def spec(t):
    core=read(D/"common/core.md")
    skill=read(REPO/".agents/skills/cgame-design/SKILL.md").split("---",2)[2].strip()
    script=read(P.parent/"transfer/camp.gd.txt")
    assert read(REPO/"game/areas/camp/camp.gd").startswith(script)
    dest=P.relative_to(REPO).as_posix()
    prompt=f"""独立匿名写稿。只使用任务单所附材料，禁止列目录、读其他文件、上网、调用模型。下附技能里提到的阅读与命令均由本单替代。可选查一次知识，只允许从仓库根目录运行 python -B {dest}/ask.py {t} "要查的问题" 。最终只用写文件工具将不超过500个非空白字符的中文改稿写入 {dest}/{t}.txt ，不署名，不写其他文件。完成后仅报交稿。"""
    return "\n\n".join(filter(None,[prompt,core,skill,read(P/"brief.md"),script,EXTRA if t in "YV" else ""]))

if __name__=="__main__":
    folder=Path(tempfile.mkdtemp(prefix="camp-early-"))
    print(folder)
    meta={n:sha(read(P/n)) for n in ("brief.md","protocol.md","prepare.py","ask.py")}
    for t in TAGS:
        v=spec(t)
        (folder/(t+".txt")).write_text(v,encoding="utf8")
        meta[t]=sha(v)
    with (P/"sealed.json").open("x",encoding="utf8") as f:
        json.dump(meta,f,indent=2)
