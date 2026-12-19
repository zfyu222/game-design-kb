"""desk.py ask 的本地工作进程。仅从标准输入读取请求。"""
import json
from pathlib import Path
import sys

from trial import Search, inputs, select
from service import server


def lookup(engine, scorer, query, task):
    row = engine.prepare(query, task)
    files, texts = inputs(engine.index.docs, engine.desc, row, 'expanded')
    scores = scorer(query, texts)
    first = next(iter(row['base']), None)
    return [(files[i], *texts[i].split('\n', 1)) for i in select(files, scores, first)]


if __name__ == '__main__':
    root = Path(sys.argv[1])
    query, task = json.load(sys.stdin)
    engine = Search(root / 'bge-zh-small', reuse=True)
    with server(root / 'qwen-local') as scorer:
        print(json.dumps(lookup(engine, scorer, query, task), ensure_ascii=False))
