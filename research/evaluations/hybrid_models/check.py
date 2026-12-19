"""离线复算双模型八题盲评分数、硬错误、胜平负和查阅统计。不调用任何模型。"""
from collections import Counter
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
RUNS = HERE / 'runs'
COMMON = HERE.parents[2] / 'common'
TASKS_FILE = HERE.parent / 'hybrid' / 'tasks.tsv'
MODELS = ['flash', 'hydrogen']
GROUPS = ['closed', 'classic', 'hybrid']
CODES = list('ABCDEF')


def verify_and_report(scores_name='scores.tsv', key_name='key.json', runs_dir=RUNS):
    tasks = [line.split('\t') for line in TASKS_FILE.read_text(encoding='utf-8-sig').splitlines()]
    mapping = json.loads((HERE / key_name).read_text(encoding='utf-8'))
    rows = (HERE / scores_name).read_text(encoding='utf-8-sig').splitlines()
    assert len(tasks) == len(rows) == 8

    for model_key in MODELS:
        totals = Counter()
        hard_errors = Counter()
        queried = Counter()
        skipped = Counter()
        opened = Counter()
        vs_classic = Counter()
        vs_closed = Counter()
        classic_vs_closed = Counter()
        chars_sum = Counter()
        secs_sum = Counter()

        print(f'\n=== {model_key} ===')
        print('题名\tclosed\tclassic\thybrid\t硬错(cl/ca/hy)\t查询/开页(classic | hybrid)')

        for i, line in enumerate(rows, 1):
            parts = line.split('\t')
            assert len(parts) == 8, f'行 {i} 列数错误: {len(parts)}'
            name, *cells, note = parts
            assert name == tasks[i - 1][0] and note.strip()
            tmap = mapping[str(i)]['items']
            assert sorted(tmap) == CODES

            row_scores = {}
            row_hard = {}
            row_info = {}

            for code, cell in zip(CODES, cells):
                m = re.fullmatch(r'([01]{4}):([01])', cell)
                assert m, f'格式错误 {name} {code}: {cell}'
                bits, hard = m[1], int(m[2])
                info = tmap[code]
                rec = json.loads((runs_dir / f'{info["model_key"]}_{i}_{info["method"]}.json').read_text(encoding='utf-8'))
                assert rec['draft_sha256'] == info['draft_sha256']
                if info['model_key'] != model_key:
                    continue

                g = info['method']
                sc = bits.count('1')
                row_scores[g] = sc
                row_hard[g] = hard
                totals[g] += sc
                hard_errors[g] += hard
                chars_sum[g] += rec['draft_chars']
                secs_sum[g] += rec['total_seconds']

                if g != 'closed':
                    q = rec.get('query', '')
                    if q and not q.startswith('跳过'):
                        queried[g] += 1
                        assert 'summary' in rec
                        refs = re.findall(r'　common/([^\n#]+?\.md)(?:#.*)?$', rec['summary'], re.M)
                        if refs:
                            pos = rec['choice']
                            assert re.fullmatch(f'[0-{len(refs)}]', pos)
                            expected_read = refs[int(pos) - 1] if pos != '0' else None
                            assert rec.get('read') == expected_read
                        if 'read' in rec:
                            opened[g] += 1
                            assert (COMMON / rec['read']).is_file()
                            row_info[g] = rec['read']
                        else:
                            row_info[g] = '查未开'
                    else:
                        skipped[g] += 1
                        row_info[g] = '跳过'

            def cmp(a, b, counter):
                d = a - b
                counter['胜' if d > 0 else '负' if d < 0 else '平'] += 1

            cmp(row_scores['hybrid'], row_scores['classic'], vs_classic)
            cmp(row_scores['hybrid'], row_scores['closed'], vs_closed)
            cmp(row_scores['classic'], row_scores['closed'], classic_vs_closed)

            print(
                f"{name}\t{row_scores['closed']}\t{row_scores['classic']}\t{row_scores['hybrid']}\t"
                f"{row_hard['closed']}/{row_hard['classic']}/{row_hard['hybrid']}\t"
                f"{row_info['classic']} | {row_info['hybrid']}"
            )

        print(f"总分(满分32): closed={totals['closed']} classic={totals['classic']} hybrid={totals['hybrid']}")
        print(f"硬错误篇数: closed={hard_errors['closed']} classic={hard_errors['classic']} hybrid={hard_errors['hybrid']}")
        print(f"查询/跳过/开页: classic={queried['classic']}/{skipped['classic']}/{opened['classic']}  "
              f"hybrid={queried['hybrid']}/{skipped['hybrid']}/{opened['hybrid']}")
        print(f"对比 hybrid vs classic: {dict(vs_classic)} | hybrid vs closed: {dict(vs_closed)} | classic vs closed: {dict(classic_vs_closed)}")
        print(f"均字数: closed={chars_sum['closed']/8:.0f} classic={chars_sum['classic']/8:.0f} hybrid={chars_sum['hybrid']/8:.0f}")
        print(f"总耗时(s): closed={secs_sum['closed']:.1f} classic={secs_sum['classic']:.1f} hybrid={secs_sum['hybrid']:.1f}")


if __name__ == '__main__':
    verify_and_report()
