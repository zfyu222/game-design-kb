"""生成完全匿名的盲评包，隐藏分组与检索记录。"""
import json
from pathlib import Path
import random

HERE = Path(__file__).resolve().parent
RUNS = HERE / 'runs'
TASKS_FILE = HERE / 'tasks.tsv'
PLAN_FILE = HERE / 'plan.md'

MODES = ['closed', 'kb_auto', 'kb_forced']
CODES = list('ABC')


def load_rubric():
    rubric = {}
    for line in PLAN_FILE.read_text(encoding='utf-8-sig').splitlines():
        if line.startswith('| ') and not line.startswith('| 题') and not line.startswith('| ---'):
            cells = [c.strip() for c in line.strip('|').split('|')]
            if len(cells) == 6:
                rubric[cells[0]] = cells[1:]
    assert len(rubric) == 8, f'期待8道标尺，实际 {len(rubric)}'
    return rubric


def main():
    key_path = HERE / 'key.json'
    packet_path = HERE / 'blind_packet.md'
    assert not key_path.exists(), 'key.json 已存在，避免覆盖既有随机映射'

    tasks = [line.split('\t') for line in TASKS_FILE.read_text(encoding='utf-8-sig').splitlines()]
    rubric = load_rubric()
    rng = random.SystemRandom()

    mapping = {}
    lines = [
        '# 盲评原稿包（24 份）\n',
        '[事前约定](plan.md) · [委托题面](tasks.tsv)\n',
        '仅含题面、四项检查点、硬错误判据与匿名正文。请先完成 `scores.tsv` 打分再核对 `key.json`。\n',
    ]

    for i, (name, task_type, brief) in enumerate(tasks, 1):
        order = MODES.copy()
        rng.shuffle(order)
        mapping[str(i)] = {'task_name': name, 'items': {}}
        pts = rubric[name]
        lines.append(f'## {i}. {name}（{task_type}）\n')
        lines.append(f'**题面**：{brief}\n')
        lines.append('**检查点**：' + ' ｜ '.join(f'{idx}. {p}' for idx, p in enumerate(pts[:4], 1)) + '\n')
        lines.append(f'**硬错误判据**：{pts[4]}\n')

        for code, mode in zip(CODES, order):
            rec = json.loads((RUNS / f'hydrogen_{i}_{mode}.json').read_text(encoding='utf-8'))
            assert rec['draft'].strip()
            mapping[str(i)]['items'][code] = dict(
                method=mode,
                draft_sha256=rec['draft_sha256'],
            )
            lines.append(f'### 题{i}-{code}\n')
            lines.append(rec['draft'].strip() + '\n')

    key_path.write_text(json.dumps(mapping, ensure_ascii=False, indent=2), encoding='utf-8')
    packet_path.write_text('\n'.join(lines), encoding='utf-8')
    print(f'已生成盲评包：{len(tasks)} 题 × 3 稿 = 24 份。')


if __name__ == '__main__':
    main()
