"""生成匿名答题包，不启动任何模型。"""
import hashlib
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent
# 每对先基础、后节选。第二轮颠倒题序。
PAIRS = {"flash":["GA","CH"], "local":["BE","FD"]}


def read(name):
    return (ROOT/name).read_text(encoding="utf-8-sig").strip()


def packet(tag):
    rnd, use = next((i,pair.index(tag)) for rounds in PAIRS.values()
                    for i,pair in enumerate(rounds) if tag in pair)
    names = ["brief.md"]+([ "card.md" ] if use else [])
    names += ["stamp.md","grid.md"] if rnd else ["grid.md","stamp.md"]
    return "\n\n".join(read(f) for f in names)


def fingerprint(s):
    return hashlib.sha256(s.encode()).hexdigest()


def check():
    return {k:fingerprint(packet(k)) for k in "ABCDEFGH"} | {"protocol":fingerprint(read("protocol.md"))}


if __name__=="__main__":
    if "--freeze" in sys.argv:
        with (ROOT/"inputs.json").open("x",encoding="utf8") as f:
            json.dump(check(),f,indent=2)
    assert json.loads(read("inputs.json")) == check()
    if "--out" in sys.argv:
        dest=Path(sys.argv[sys.argv.index("--out")+1])
        for tag in "ABCDEFGH":
            text = packet(tag)
            (dest/f"{tag}.txt").write_text(text,encoding="utf8")
            guide = ("独立匿名答题，所有材料已经写在下面。禁止读取项目、查目录、使用其他文件、技能、网络或调用额外模型，不使用工具解题。"
                     "答题后只允许用文件写入工具将两份答案按题目先后合并为一个纯文本文件，"
                     f"保存为 knowledge_base/design/research/evaluations/systems/{tag}.txt。"
                     "不写别的文件。按调度要求报告交付即可，不在答案里写模型名。")
            (dest/f"{tag}.md").write_text(guide+"\n\n"+text,encoding="utf8")
        print("已生成八份答题包，附加字符数",len(packet("A"))-len(packet("G")))
