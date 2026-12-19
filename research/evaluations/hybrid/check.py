"""离线重算盲审分数、按题得失和查阅记录。"""
from collections import Counter
from pathlib import Path
import json
import re

HERE = Path(__file__).resolve().parent
GROUPS = ['closed','classic','hybrid']


def report(folder, scores):
    rows = (HERE/scores).read_text(encoding='utf8').splitlines()
    tasks = (HERE/'tasks.tsv').read_text(encoding='utf8').splitlines()
    assert len(tasks) == len(rows) == 8
    totals, opened, queried = Counter(), Counter(), Counter()
    changes = Counter()
    print(folder, *GROUPS)
    for i, line in enumerate(rows, 1):
        name, *cells, note = line.split('\t')
        assert len(cells)==3 and tasks[i-1].startswith(name+'\t') and note
        data = json.loads((HERE/folder/f'{i}.json').read_text(encoding='utf8'))
        assert sorted(data)==list('ABC') and sorted(r['method'] for r in data.values())==sorted(GROUPS)
        scores = {}
        for code, bits in zip('ABC',cells):
            rec = data[code]
            assert re.fullmatch('[01]{4}',bits) and rec['draft'] and rec['stop']=='stop'
            group = rec['method']
            scores[group] = bits.count('1')
            totals[group] += scores[group]
            if 'summary' in rec:
                assert group != 'closed'
                queried[group] += 1
                refs = re.findall(r'　common/([^\n#]+?\.md)(?:#.*)?$',rec['summary'], re.M)
                if folder=='numbered' and refs:
                    pos = rec['choice']
                    assert re.fullmatch(f'[0-{len(refs)}]',pos)
                    assert rec.get('read')==(refs[int(pos)-1] if pos!='0' else None)
            if 'read' in rec:
                opened[group] += 1
                assert (HERE.parents[2]/'common'/rec['read']).is_file()
        diff = scores['hybrid'] - scores['classic']
        changes['胜' if diff>0 else '负' if diff<0 else '平'] += 1
        print(name,*[scores[g] for g in GROUPS])
    print('总分',totals,'查找',queried,'打开',opened,'对比',changes)


if __name__=='__main__':
    report('drafts','scores.tsv')
    report('numbered','numbered.tsv')
