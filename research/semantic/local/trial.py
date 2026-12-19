"""独立本机试查与复测。旧题的候选不从评分结果中取。"""
import argparse
from hashlib import sha256
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile
from time import perf_counter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'rerank'))
from pool import Index, PREFIX, content_hash, desk, order, samples, save, snippets
from extend import describe
from probe import HASHES
from service import server


def questions():
    yield from samples()
    courses = {c['n']: set(c['pages']) for c in desk.data()[0]}
    for i, line in enumerate(desk.read(HERE / 'fresh.tsv').splitlines(), 1):
        n, q = line.split('\t')
        yield ('Z' if n == '-' else 'E') + f'{i:02}', q, courses[n] if n != '-' else set()


def vectors(encoder, texts, path):
    """只缓存公共材料。验证输入和矩阵，拒绝截断或改写的文件。"""
    import numpy as np
    key = bytes.fromhex(content_hash(['bge-cls-v1', HASHES, texts]))
    size = len(texts) * 512 * 4
    if path.exists() and path.stat().st_size == size + 64:
        blob = path.read_bytes()
        if blob[:32] == key and sha256(blob[64:]).digest() == blob[32:64]:
            return np.frombuffer(blob, dtype='<f4', offset=64).reshape(len(texts), 512)
    matrix = encoder.encode(texts)
    raw = matrix.astype('<f4', copy=False).tobytes()
    with NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp.write(key + sha256(raw).digest() + raw)
    Path(tmp.name).replace(path)
    return matrix


class Search:
    def __init__(self, cache, reuse=False):
        def encode_pages(encoder, texts):
            return vectors(encoder, texts, cache / 'public-passages.bin')

        self.index = Index(cache, encode_pages if reuse else None)
        self.desc = describe(self.index.docs)
        self.files = list(self.desc)
        titles = list(self.desc.values())
        self.vecs = (vectors(self.index.encoder, titles, cache / 'public-heads.bin')
                     if reuse else self.index.encoder.encode(titles))

    def prepare(self, q, task='设计'):
        index = self.index
        row = index.retrieve(q, task)
        vec = index.encoder.encode([PREFIX + q])[0]
        sem = order(index.docs, index.matrix @ vec)
        scores = self.vecs @ vec
        heads = [self.files[i] for i in sorted(range(len(scores)), key=lambda i: -scores[i])[:3]]
        # 术语有时直接指向研究记录。只编码公共页，库外首项由 desk.ask 另行保留。
        public = [f for f in row['base'] if f in sem]
        files = list(dict.fromkeys(public + list(sem)[:3] + heads + row['rrf']))[:12]
        best = dict(zip(row['rrf'], row['docs']))
        ids = [best.get(f, sem[f]) for f in files]
        return dict(base=row['base'], original=row['docs'], expanded=ids)


def inputs(docs, desc, row, method):
    if method == 'all':
        return list(desc), list(desc.values())
    ids = row['original' if method == 'original' else 'expanded']
    files = [docs[j][0] for j in ids]
    texts = snippets(docs, dict(docs=ids))
    if method == 'intro':
        texts = [desc[f][:80] + '\n' + s for f, s in zip(files, texts)]
    return files, texts


def elapsed(start):
    return round((perf_counter() - start) * 1000, 2)


def select(files, values, keep=None, minimum=None):
    if minimum is not None and max(values) < minimum:
        return []
    top = sorted(range(len(values)), key=lambda i: -values[i])[:3]
    if keep in files and files.index(keep) not in top:
        top[-1] = files.index(keep)
    return top


def run(root, dest, query, method, protect, minimum):
    t = perf_counter()
    with server(root / 'qwen-local') as score:
        ready = elapsed(t)
        print('模型启动毫秒', ready, flush=True)
        t = perf_counter()
        if query and method == 'all':
            from pool import materials
            docs = list(materials())
            desc = describe(docs)
            engine = None
        else:
            engine = Search(root / 'bge-zh-small', reuse=bool(query))
            docs, desc = engine.index.docs, engine.desc
        result = dict(corpus=content_hash(docs), server_ms=ready, index_ms=elapsed(t), rows={})
        print('资料准备毫秒', result['index_ms'], flush=True)
        for k, q, _ in ([(str(i), s, None) for i, s in enumerate(query, 1)] if query else questions()):
            t = perf_counter()
            row = engine.prepare(q) if engine else {}
            row.update(query=q, prepare_ms=elapsed(t), scores={})
            for name in ([method] if query else ('original', 'expanded', 'intro', 'all')):
                files, texts = inputs(docs, desc, row, name)
                t = perf_counter()
                values = score(q, texts)
                row['scores'][name] = dict(ms=elapsed(t), values=[round(v, 8) for v in values],
                                           digest=content_hash([q, files, texts]))
                if query:
                    print(q, '重排毫秒', row['scores'][name]['ms'])
                    keep = row['base'][0] if protect and row['base'] else None
                    picks = select(files, values, keep, minimum)
                    if not picks:
                        print('最高分未达到门槛，请检查原入口或改写问题。')
                    for i in picks:
                        print(f'{values[i]:.4f}', 'common/' + files[i], texts[i][:180])
            result['rows'][k] = row
            if not query:
                print(k, [v['ms'] for v in row['scores'].values()], flush=True)
        if not query:
            save(dest, result)


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('root', type=Path)
    group = cli.add_mutually_exclusive_group(required=True)
    group.add_argument('--save', type=Path)
    group.add_argument('--query', nargs='+')
    cli.add_argument('--method', choices=['original', 'expanded', 'intro', 'all'], default='all')
    cli.add_argument('--protect', action='store_true', help='前三给术语和课程入口的首项留位，限十二页模式')
    cli.add_argument('--min-score', type=float, help='最高分不足则整题放弃')
    args = cli.parse_args()
    if args.protect and (args.save or args.method == 'all'):
        cli.error('--protect 只用于十二页试查')
    if args.min_score is not None and (args.save or not 0 <= args.min_score <= 1):
        cli.error('--min-score 只用于试查，数值应在 0 到 1 之间')
    run(args.root, args.save, args.query, args.method, args.protect, args.min_score)
