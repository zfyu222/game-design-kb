"""离线复算 Hydrogen 八题盲评分数、硬错误、胜平负和查阅统计。不调用任何模型。"""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
RUNS = HERE / 'runs'
DESIGN = HERE.parents[2]
CORE_FILE = DESIGN / 'common' / 'core.md'
TASKS_FILE = HERE / 'tasks.tsv'
MODES = ['closed', 'kb_auto', 'kb_forced']
CODES = list('ABC')
REF_RE = re.compile(r'　((?:common|research/wiki/cases)/[^\n#]+?\.md)(?:#.*)?$', re.M)


def digest_text(text: str) -> str:
    return sha256(text.encode('utf-8')).hexdigest()


def verify_and_report(scores_name='scores.tsv', key_name='key.json', runs_dir=RUNS):
    tasks = [line.split('\t') for line in TASKS_FILE.read_text(encoding='utf-8-sig').splitlines()]
    mapping = json.loads((HERE / key_name).read_text(encoding='utf-8'))
    rows = (HERE / scores_name).read_text(encoding='utf-8-sig').splitlines()
    assert len(tasks) == len(rows) == 8
    core_sha = digest_text(CORE_FILE.read_text(encoding='utf-8-sig'))

    totals = Counter()
    hard_errors = Counter()
    queried = Counter()
    skipped = Counter()
    opened = Counter()
    auto_vs_closed = Counter()
    forced_vs_closed = Counter()
    forced_vs_auto = Counter()
    chars_sum = Counter()
    secs_sum = Counter()

    print('=== gemini-4-hydrogen (medium) ===')
    print('题名\tclosed\tkb_auto\tkb_forced\t硬错(cl/au/fo)\t查询/开页(kb_auto | kb_forced)')

    for i, line in enumerate(rows, 1):
        parts = line.split('\t')
        assert len(parts) == 5, f'行 {i} 列数错误: {len(parts)}'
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
            g = info['method']
            rec = json.loads((runs_dir / f'hydrogen_{i}_{g}.json').read_text(encoding='utf-8'))
            assert rec['draft_sha256'] == info['draft_sha256']
            assert rec['model'] == 'gemini-4-hydrogen'
            assert rec['effort'] == 'medium'

            sc = bits.count('1')
            row_scores[g] = sc
            row_hard[g] = hard
            totals[g] += sc
            hard_errors[g] += hard
            chars_sum[g] += rec['draft_chars']
            secs_sum[g] += rec['total_seconds']

            if g == 'closed':
                assert 'core_sha256' not in rec and 'query' not in rec
            else:
                assert rec['core_sha256'] == core_sha
                q = rec.get('query', '')
                if g == 'kb_forced':
                    assert q and not q.startswith('跳过'), f'kb_forced 违规跳过: {name}'
                if q and not q.startswith('跳过'):
                    queried[g] += 1
                    assert 'summary' in rec
                    refs = REF_RE.findall(rec['summary'])
                    if refs:
                        pos = rec['choice']
                        assert pos.isdigit() and 0 <= int(pos) <= len(refs)
                        expected_read = refs[int(pos) - 1] if int(pos) > 0 else None
                        assert rec.get('read') == expected_read
                    if 'read' in rec:
                        opened[g] += 1
                        target = (DESIGN / rec['read']).resolve()
                        assert target.is_relative_to(DESIGN.resolve()) and target.is_file()
                        assert rec['read_chars'] <= 6500
                        row_info[g] = rec['read']
                    else:
                        row_info[g] = '查未开'
                else:
                    skipped[g] += 1
                    row_info[g] = '跳过'

        def cmp(a, b, counter):
            d = a - b
            counter['胜' if d > 0 else '负' if d < 0 else '平'] += 1

        cmp(row_scores['kb_auto'], row_scores['closed'], auto_vs_closed)
        cmp(row_scores['kb_forced'], row_scores['closed'], forced_vs_closed)
        cmp(row_scores['kb_forced'], row_scores['kb_auto'], forced_vs_auto)

        print(
            f"{name}\t{row_scores['closed']}\t{row_scores['kb_auto']}\t{row_scores['kb_forced']}\t"
            f"{row_hard['closed']}/{row_hard['kb_auto']}/{row_hard['kb_forced']}\t"
            f"{row_info['kb_auto']} | {row_info['kb_forced']}"
        )

    print(f"总分(满分32): closed={totals['closed']} kb_auto={totals['kb_auto']} kb_forced={totals['kb_forced']}")
    print(f"硬错误篇数: closed={hard_errors['closed']} kb_auto={hard_errors['kb_auto']} kb_forced={hard_errors['kb_forced']}")
    print(
        f"查询/跳过/开页: kb_auto={queried['kb_auto']}/{skipped['kb_auto']}/{opened['kb_auto']}  "
        f"kb_forced={queried['kb_forced']}/{skipped['kb_forced']}/{opened['kb_forced']}"
    )
    print(
        f"对比 kb_auto vs closed: {dict(auto_vs_closed)} | "
        f"kb_forced vs closed: {dict(forced_vs_closed)} | "
        f"kb_forced vs kb_auto: {dict(forced_vs_auto)}"
    )
    print(f"均字数: closed={chars_sum['closed'] / 8:.0f} kb_auto={chars_sum['kb_auto'] / 8:.0f} kb_forced={chars_sum['kb_forced'] / 8:.0f}")
    print(f"总耗时(s): closed={secs_sum['closed']:.1f} kb_auto={secs_sum['kb_auto']:.1f} kb_forced={secs_sum['kb_forced']:.1f}")


if __name__ == '__main__':
    verify_and_report()
