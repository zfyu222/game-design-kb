"""生成完全匿名的盲评包，隐藏模型名、分组与检索记录。"""
import json
from pathlib import Path
import random
import re

HERE = Path(__file__).resolve().parent
RUNS = HERE / 'runs'
TASKS_FILE = HERE.parent / 'hybrid' / 'tasks.tsv'
PLAN_FILE = HERE.parent / 'hybrid' / 'plan.md'

SLOTS = [
    ('flash', 'closed'),
    ('flash', 'classic'),
    ('flash', 'hybrid'),
    ('hydrogen', 'closed'),
    ('hydrogen', 'classic'),
    ('hydrogen', 'hybrid'),
]
CODES = list('ABCDEF')


def load_rubric():
    rubric = {}
    for line in PLAN_FILE.read_text(encoding='utf-8-sig').splitlines():
        if line.startswith('| ') and not line.startswith('| 题') and not line.startswith('| ---'):
            cells = [c.strip() for c in line.strip('|').split('|')]
            if len(cells) == 5:
                rubric[cells[0]] = cells[1:]
    assert len(rubric) == 8
    return rubric


def main():
    key_path = HERE / 'key.json'
    packet_path = HERE / 'blind_packet.md'
    assert not key_path.exists(), 'key.json 已存在，避免覆盖既有随机映射'

    tasks = [line.split('\t') for line in TASKS_FILE.read_text(encoding='utf-8-sig').splitlines()]
    rubric = load_rubric()
    rng = random.SystemRandom()

    mapping = {}
    lines = ['# 盲评原稿包（48 份）\n', '仅含题面、四项检查点与匿名正文。请先完成打分再核对 key.json。\n']

    for i, (name, task_type, brief) in enumerate(tasks, 1):
        order = SLOTS.copy()
        rng.shuffle(order)
        mapping[str(i)] = {'task_name': name, 'items': {}}
        pts = rubric[name]
        lines.append(f'## {i}. {name}（{task_type}）\n')
        lines.append(f'**题面**：{brief}\n')
        lines.append('**检查点**：' + ' ｜ '.join(f'{idx}. {p}' for idx, p in enumerate(pts, 1)) + '\n')

        for code, (model_key, mode) in zip(CODES, order):
            rec = json.loads((RUNS / f'{model_key}_{i}_{mode}.json').read_text(encoding='utf-8'))
            assert rec['draft'].strip()
            mapping[str(i)]['items'][code] = dict(
                model_key=model_key,
                method=mode,
                draft_sha256=rec['draft_sha256'],
            )
            lines.append(f'### 题{i}-{code}\n')
            lines.append(rec['draft'].strip() + '\n')

    key_path.write_text(json.dumps(mapping, ensure_ascii=False, indent=2), encoding='utf-8')
    packet_path.write_text('\n'.join(lines), encoding='utf-8')
    print(f'已生成盲评包：{len(tasks)} 题 × 6 稿 = 48 份。')


if __name__ == '__main__':
    main()
