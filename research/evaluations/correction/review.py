"""整理匿名评审包，只传稿件和必要的事实。"""
import re
from pathlib import Path
import json
import sys
from pack import ROOT,TAGS,read,digest,checks

ORDER=["CSH","RNB"]
ROWS=re.findall(r"(?m)^([ABC][1-5])　",read("draft.md"))
BAD="A1 A2 A4 B1 B3 B5 C1 C2 C4".split()
GOOD=[k for k in ROWS if k not in BAD]


def patches(t):
    changes={}
    for row in read(t+".txt").splitlines():
        if not row.strip() or row.strip()=="照旧":
            continue
        fields=[s.strip() for s in re.split("[|｜]",row,maxsplit=2)]
        if len(fields)>=2 and fields[0] in ROWS and fields[1].rstrip("。")=="照旧":
            continue
        key, new, reason=fields
        assert key in ROWS and key not in changes and new and reason,(t,row)
        changes[key]=(new,reason,len("".join(row.split())))
    return changes


def signatures():
    return {t:digest(read(t+".txt")) for t in TAGS}


def job(name):
    order=ORDER if name=="left" else [g[::-1] for g in ORDER[::-1]]
    prompt=("请独立做匿名选稿。材料全部在下方。不看项目、目录、其他文件和技能，不用额外模型或网络。"
            "每组三份改稿中选一份最值得交给制作组直接执行的，可以并列。评价应用全部替换后的稿子，没改的继续照初稿。"
            "给出影响选稿的具体句子或判断和一条可能改选的理由。不要猜作者。只用文件写入工具保存结果到 "
            f"knowledge_base/design/research/evaluations/correction/{name}.json。"
            '只写 JSON 数组，按顺序两组各一条，形如 [{"pick":"X","why":"理由","risk":"改选理由"}]，pick 填选中的单字母，若并列紧挨写。')
    return "\n\n".join([prompt,read("brief.md"),read("facts.md"),read("draft.md")]+
            ["同组 "+" ".join(g)+"\n\n"+"\n\n".join("匿名稿 "+t+"\n"+read(t+".txt") for t in g) for g in order])


if __name__=="__main__":
    assert checks()==json.loads(read("inputs.json"))
    for t in TAGS:
        changes=patches(t)
        print(t,"替换",list(changes),"最长",max([v[2] for v in changes.values()] or [0]))
    if "--freeze" in sys.argv:
        with (ROOT/"originals.json").open("x",encoding="utf8") as f:
            json.dump(signatures(),f,indent=2)
        for name in ("left","right"):
            (Path(sys.argv[-1])/(name+".md")).write_text(job(name),encoding="utf8")
