"""用标准库核对每题原文与模型输入，复算第一、前三、放弃和耗时。"""
import json
import math
from statistics import median
from trial import HERE, content_hash, describe, desk, inputs, questions, select
from pool import loaded
from probe import rank
from report import cases

METHODS = ('original', 'expanded', 'intro', 'all')


def evaluate(data):
    docs, original = loaded()
    assert content_hash(docs) == data['corpus']
    desc = describe(docs)
    old = {k: (m, e) for k, q, w, m, v, r, e in cases()}
    rows = data['rows']
    assert len(rows) == len(list(questions())) == 88
    for k, q, want in questions():
        row = rows[k]
        assert row['query'] == q
        methods = {'入口': row['base']}
        if k in old:
            m, e = old[k]
            assert m['入口'] == row['base'] and row['original'] == original[k]['docs']
            methods['BGE'] = m['本地']
            if '独立AI' in m:
                methods['Hydrogen'] = m['独立AI']
        else:
            assert row['base'] == [f.partition('#')[0] for _, f, _, _ in desk.locate_by_course(q, 3, '设计')]
        for name in METHODS:
            files, texts = inputs(docs, desc, row, name)
            if name == 'intro' and k in old:
                assert files == e['coverage'] and content_hash(texts) == e['digest']
            s = row['scores'][name]
            values = s['values']
            assert s['digest'] == content_hash([q, files, texts])
            assert len(set(files)) == len(files) == len(values) == (142 if name == 'all' else 12)
            assert all(math.isfinite(x) and 0 <= x <= 1 for x in values)
            refs = sorted(range(len(files)), key=lambda i: -values[i])
            methods[name] = [files[i] for i in refs[:3]]
            methods[name + '≥0.5'] = methods[name] if max(values) >= .5 else []
            if name in ('original', 'expanded'):
                methods[name + '候选'] = files
            if name == 'expanded':
                keep = next(iter(row['base']), None)
                for label, floor in [('保留', None), ('保留≥0.5', .5)]:
                    methods[label] = [files[i] for i in select(files, values, keep, floor)]
        yield k, want, methods


def report(data):
    result = list(evaluate(data))
    for group in ('AB', 'A', 'B', 'E', 'C', 'D', 'XY', 'Z'):
        part = [(k, w, m) for k, w, m in result if k[0] in group]
        print(group, len(part))
        for name in part[0][2]:
            hits = {k: rank(w, m[name]) for k, w, m in part}
            empty = [k for k, w, m in part if not m[name]]
            if not part[0][1]:
                print(name, '放弃', len(empty))
                continue
            gain = [k for k, w, m in part if hits[k] and not rank(w, m['入口'])]
            loss = [k for k, w, m in part if not hits[k] and rank(w, m['入口'])]
            print(name, sum(i == 1 for i in hits.values()), sum(bool(i) for i in hits.values()),
                  '空', len(empty), '增', ','.join(gain), '减', ','.join(loss))
    for name in METHODS:
        print(name, '中位毫秒', median(r['scores'][name]['ms'] for r in data['rows'].values()))


def archive():
    return json.loads(desk.read(HERE / 'results.json'))


if __name__ == '__main__':
    report(archive())
