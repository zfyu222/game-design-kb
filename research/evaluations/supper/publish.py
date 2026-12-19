"""按原文重新生成离线盲选页。"""
import sys
sys.dont_write_bytecode = True
from audit import HERE, TAGS, GROUPS, read, judge
import json

rows = []
for k in TAGS:
    title, body = read(k+".txt").split("\n",1)
    rows.append(dict(tag=k,title=title.strip("# 《》"),body=body.strip(),
                     extra=read(k+"2.txt"),group=next(g for g in GROUPS if k in GROUPS[g]),
                     votes=[i for i in [1,2] if k in judge("first",i)["picks"]]))
s = read("reader.template").replace("/*DATA*/",json.dumps(rows,ensure_ascii=False).replace("</","<\\/"))
(HERE/"reader.html").write_text(s+"\n",encoding="utf8")


def explore(graph, key="start", path=()):
    assert key not in path, (path,key)
    phase,title,body,*options = graph[key]
    assert title and body and phase in (0,1,2)
    assert (phase==2) == (not options)
    if not options:
        yield path+(key,)
    for text,dest in options:
        assert text and graph[dest][0] >= phase
        yield from explore(graph,dest,path+(key,))


for source in HERE.glob("game-*.json"):
    graph = json.loads(read(source.name))
    paths = list(explore(graph))
    assert set(graph) == {k for path in paths for k in path}
    mornings = {next(k for k in path if graph[k][0]==1) for path in paths}
    assert len(mornings) == 2, mornings
    print(source.name,len(paths),"条完整走法",len(set(p[-1] for p in paths)),"个结尾",sorted(mornings))
    s = read("story.template").replace("/*STORIES*/",json.dumps(graph,ensure_ascii=False).replace("</","<\\/"))
    (HERE/(source.stem+".html")).write_text(s+"\n",encoding="utf8")
