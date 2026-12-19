"""把成稿与评分制成一页对照，离线可读。"""
import sys
sys.dont_write_bytecode=True
import json
from audit import P, GROUPS, TAGS, parts, read, results

def render():
    data=dict(groups=GROUPS,primary=results("editor"),second=results("review"),
              facts=[read(P/"camp.md"),read(P/"wheel.md")],
              drafts={tag:parts(tag) for tag in TAGS})
    return read(P/"page.template").replace("/*DATA*/",json.dumps(data,ensure_ascii=False).replace("</","<\\/"))


if __name__=="__main__":
    (P/"compare.html").write_text(render()+"\n",encoding="utf8")
