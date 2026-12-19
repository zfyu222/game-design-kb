"""按公共教材正文的用词找候选出处。无依赖，查询时读本地文件。"""
from collections import Counter
from functools import lru_cache
from math import log
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1] / "common"


def words(text):
    keys=set()
    for token in re.findall(r"[a-z][a-z0-9_]+|[一-龥]+", text.lower()):
        if token.isascii():
            keys.add(token)
        else:
            for size in (2,3):
                keys.update(token[i:i+size] for i in range(len(token)-size+1))
    return keys


@lru_cache(maxsize=1)
def corpus():
    docs=[]
    counts=Counter()
    for path in sorted(ROOT.rglob("*.md")):
        # 排除导航、章表、术语和教程入口。链接文字也可能直接点出另一课的题目。
        if path.name in {"README.md","glossary.md","learn.md","guide.md"}:
            continue
        paragraphs=[]
        vocabulary=set()
        for raw in path.read_text(encoding="utf-8-sig").splitlines():
            line=re.sub(r"\[([^\]]*)\]\([^)]+\)|`[^`]*`"," ",raw).replace("**","").strip(" |#-*")
            if not line:
                continue
            tokens=words(line)
            if tokens:
                paragraphs.append((tokens,line))
                vocabulary.update(tokens)
        if paragraphs:
            counts.update(vocabulary)
            docs.append((path.relative_to(ROOT).as_posix(),vocabulary,paragraphs))
    return docs, counts


def search(text, limit=3):
    """整篇相似度与最相关的一行一起比较，至少要有两个不同的匹配片段。"""
    query=words(text)
    docs,counts=corpus()
    weights={k:log((len(docs)+1)/(counts[k]+1)) for k in query if counts[k]}
    def score(matches):
        return sum(weights[w] for w in sorted(matches))
    ranked=[]
    for ref,vocab,lines in docs:
        hits=query & vocab
        if len(hits)<2:
            continue
        value,excerpt=max(((score(hits & keys),line) for keys,line in lines),key=lambda r:r[0])
        rank=value+score(hits)*0.5
        matches=sorted(hits,key=lambda k:(-weights[k],-len(k),k))
        focus=next((excerpt.index(k) for k in matches if k in excerpt),0)
        pos=max(0,focus-45)
        snippet=("…" if pos else "")+excerpt[pos:pos+145]+("…" if pos+145<len(excerpt) else "")
        ranked.append((rank,ref,snippet))
    ranked.sort(key=lambda row:-row[0])
    return [(ref,snippet) for _,ref,snippet in ranked[:limit]]
