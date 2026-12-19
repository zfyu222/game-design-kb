"""生成两份顺序相反的盲读材料。标签只用于同一模型内的选择。"""
from pathlib import Path
import re
import sys
from pack import read, ROOT, manifest
import json

TOPICS = ["戏院","拼车","相册"]
ORDER = ["RPJ","KTF"]


def parts(t):
    text = read(t+".txt")
    headings=list(re.finditer(r"(?m)(?:\A|(?<=\n\n))(戏院|拼车|相册)(?=：|[ \t]*$)",text))
    assert [m[1] for m in headings]==TOPICS, t
    cuts = [h.start() for h in headings]+[len(text)]
    return [text[a:b].strip() for a,b in zip(cuts,cuts[1:])]


def collection(backwards=False):
    order = [s[::-1] for s in ORDER[::-1]] if backwards else ORDER
    return "\n\n".join(["每组三份稿，每题只在本组里选。各稿的英文字母是匿名编号。",read("brief.md"),read("cases.md")]+
                      ["同组 "+" ".join(group)+"\n\n"+"\n\n".join("原稿 "+t+"\n"+read(t+".txt") for t in group) for group in order])


def request(name,backwards):
    return (f"请做独立匿名选稿，所有内容都在下方。不看项目、不列目录、不读其他资料或技能、不调用其他模型。每组三份，每题选你最愿意拿去排活的一稿，可并列。给一个具体理由和一个最可能让你改选的反例。不要猜作者，只按给的委托和场景选。只用文件写入工具将结果保存到 knowledge_base/design/research/evaluations/diagnosis/{name}.json。"
            '只写 JSON 数组，共六条，形如 [{"topic":"戏院","pick":"X","why":"理由","against":"反例"}]，pick 为所选稿件的单字母，并列就紧挨着写。每组按戏院、拼车、相册的顺序，先评先出现的一组。不要改其他文件。\n\n'+collection(backwards))


if __name__=="__main__":
    assert manifest()==json.loads(read("inputs.json"))
    for t in "".join(ORDER):
        print(t,[len("".join(s.split())) for s in parts(t)])
    for name,backwards in [("north",False),("south",True)]:
        (Path(sys.argv[1])/(name+".md")).write_text(request(name,backwards),encoding="utf8")
