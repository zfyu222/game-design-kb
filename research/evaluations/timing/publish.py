"""把封存的十二篇稿子装入离线盲读页，另存后可直接发给同事。"""
import json
import sys
sys.dont_write_bytecode = True
from audit import KEY, HERE, read, STAGES, TAGS, PAIRS, main

main()
bundle = {}
for topic,order in KEY.items():
    texts = {}
    for tag in TAGS:
        title,body = read(f"{topic}-{tag}.txt").split("\n",1)
        texts[tag] = [title.strip("# 《》"),body.strip(),STAGES[order.index(tag)]]
    judges = [json.loads(read(f"judge{i}.json"))[topic]["order"] for i in (1,2)]
    bundle[topic] = dict(texts=texts, pairs=[order[a]+order[b] for a,b in PAIRS], judges=judges)
data = json.dumps(bundle,ensure_ascii=False).replace("</","<\\/")
(HERE/"read.html").write_text(read("read.template").replace("/*BUNDLE*/",data)+"\n",encoding="utf-8")
