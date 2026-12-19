"""只换查询文字，用同一排序器回看前三，不提交给写稿模型。"""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'semantic/local'))
from query import Search, lookup, server


def run(root):
    engine = Search(root/'bge-zh-small', reuse=True)
    results = {}
    with server(root/'qwen-local') as score:
        for i, line in enumerate((HERE/'tasks.tsv').read_text(encoding='utf8').splitlines(),1):
            name, task, brief = line.split('\t')
            records = json.loads((HERE/f'numbered/{i}.json').read_text(encoding='utf8'))
            q = next(r['query'] for r in records.values() if r['method']=='hybrid')
            results[name] = {key:[f for f,_,_ in lookup(engine,score,s,task)]
                             for key,s in [('agent',q),('full',brief)]}
    with Path(sys.argv[2]).open('x', encoding='utf8') as out:
        json.dump(results, out, ensure_ascii=False, indent=1)


if __name__=='__main__':
    run(Path(sys.argv[1]))
