import json
from pack import read, ROOT, GROUPS, TAGS
from review import patches, ROWS, BAD


def data():
    facts=read("facts.md").split("## ")[1:]
    draft={s[:2]:s[3:] for s in read("draft.md").splitlines() if s[:2] in ROWS}
    assert list(draft)==ROWS
    return dict(facts=facts,draft=draft,bad=BAD,notes=json.loads(read("examples.json")),
                groups=GROUPS,edits={t:patches(t) for t in TAGS})


def page():
    return read("reader.template").replace("/*DATA*/",json.dumps(data(),ensure_ascii=False).replace("</","<\\/"))


if __name__=="__main__":
    (ROOT/"read.html").write_text(page()+"\n",encoding="utf8")
