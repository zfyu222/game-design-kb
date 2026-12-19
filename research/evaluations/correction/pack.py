"""生成匿名委托。仅负责材料与输入指纹。"""
from pathlib import Path
import hashlib
import json
import sys

ROOT=Path(__file__).resolve().parent
GROUPS={"Codex":"HCS","DeepSeek":"NBR"}
TAGS="".join(GROUPS.values())
CARDS=["","general.md","knowledge.md"]


def read(name):
    return (ROOT/name).read_text(encoding="utf-8-sig").strip()


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def packet(tag):
    i=next(g.index(tag) for g in GROUPS.values() if tag in g)
    guide=("这是材料封闭的匿名审稿。以下是完整任务，不读项目、目录、技能或其他文件，不联网、调用其他模型或用工具算题。"
           "只在写完后使用文件写入工具把纯文本替换清单写入 "
           f"knowledge_base/design/research/evaluations/correction/{tag}.txt。只写该文件，不署名，不添加说明。")
    return "\n\n".join([guide,read("brief.md")]+([read(CARDS[i])] if i else [])+[read("facts.md"),read("draft.md")])


def checks():
    assert [len("".join(read(c).split())) for c in CARDS[1:]]==[275,275]
    return {t:digest(packet(t)) for t in TAGS}|{"protocol":digest(read("protocol.md"))}


if __name__=="__main__":
    if "--freeze" in sys.argv:
        folder=Path(sys.argv[-1])
        folder.mkdir(exist_ok=False)
        with (ROOT/"inputs.json").open("x",encoding="utf8") as file:
            json.dump(checks(),file,indent=2)
        for t in TAGS:
            (folder/(t+".md")).write_text(packet(t),encoding="utf8")
    assert checks()==json.loads(read("inputs.json"))
    print("六份委托与判据一致，两段提醒各 275 个非空白字符。")
