"""把原稿内嵌到本地盲选页，无需联网。"""
import json
from readers import parts, TOPICS
from pack import GROUPS, ROOT, read


def render():
    cases = read("cases.md").split("\n\n")
    assert [s.splitlines()[0] for s in cases]==TOPICS
    data = {"cases":cases,"groups":GROUPS,
            "originals":{tag:parts(tag) for group in GROUPS.values() for tag in group}}
    return read("reader.template").replace("/*DATA*/",json.dumps(data,ensure_ascii=False).replace("</","<\\/"))


if __name__=="__main__":
    (ROOT/"read.html").write_text(render()+"\n",encoding="utf8")
