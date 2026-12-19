"""把同一份要求配给六个匿名作者。只生成文件。"""
from pathlib import Path
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parent
GROUPS = {"Codex":"JRP", "Flash":"TFK"}
CARDS = ("", "ordinary.md", "knowledge.md")


def read(name):
    return (ROOT/name).read_text(encoding="utf-8-sig").strip()


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def packet(tag):
    prompt = ("独立匿名交稿。不得列目录或查阅其他文件、项目、技能和网络，不使用工具解题，不调用其他模型。"
              "只允许在答完后使用文件写入工具，合并三段原稿写到 "
              f"knowledge_base/design/research/evaluations/diagnosis/{tag}.txt"
              "，不改其他文件。每段标题独占一行，只写题名。不要署名，不解释过程。")
    i = next(g.index(tag) for g in GROUPS.values() if tag in g)
    return "\n\n".join([prompt,read("brief.md")]+([read(CARDS[i])] if i else [])+[read("cases.md")])


def manifest():
    assert [len("".join(read(c).split())) for c in CARDS[1:]] == [320,320]
    return {t:sha(packet(t)) for g in GROUPS.values() for t in g} | {"protocol":sha(read("protocol.md"))}


if __name__ == "__main__":
    if "--freeze" in sys.argv:
        dest=Path(sys.argv[-1])
        dest.mkdir(exist_ok=False)
        with (ROOT/"inputs.json").open("x", encoding="utf8") as f:
            json.dump(manifest(), f, indent=2)
        for group in GROUPS.values():
            for tag in group:
                (dest/(tag+".md")).write_text(packet(tag),encoding="utf8")
    assert manifest()==json.loads(read("inputs.json"))
    print("输入与判据一致，两段提醒各 320 个非空白字符。")
