"""定向诊断（不并入主自主查库成绩）：针对主测中跳过查库且失分的题目，去掉“跳过”选项，
比较 classic 与 hybrid 能否召回目标页，以及强模型读到后能否修掉原错。"""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run as base_run

TARGETS = [
    ('flash', 1),     # 夜渡：主测跳过，未排除夜间渡船
    ('flash', 6),     # 带路：主测跳过，classic/hybrid 均缺墙表硬错
    ('hydrogen', 3),  # 夜袭：主测跳过，三组均第9帧首按/第11帧命中
    ('hydrogen', 6),  # 带路：主测跳过，三组均缺墙表硬错
]


def run_forced(model_key: str, task_idx: int, name: str, task_type: str, brief: str, mode: str, out_dir: Path):
    dest = out_dir / f'{model_key}_{task_idx}_{mode}.json'
    if dest.exists():
        return f'skip {dest.name}'

    spec = base_run.MODELS[model_key]
    rec = dict(
        diagnostic='forced_query',
        model_key=model_key,
        model=spec['model'],
        effort=spec['effort'],
        task_index=task_idx,
        task_name=name,
        task_type=task_type,
        method=mode,
        steps=[],
    )

    q_prompt = (
        '你是为制作组交稿的游戏策划。用通俗中文，按委托给出可落地的决定。禁止使用任何工具、读文件或查外部。\n\n'
        f'【委托】\n{brief}\n\n'
        '请先用 desk.py ask 查一次公共策划库（本步必须查询，不可跳过）。尽量保留委托中决定成败的关键条件，只输出一句查询词。暂不交稿，不要解释或加多余前后缀。'
    )
    r1 = base_run.call_cli(spec, q_prompt)
    q = r1['text'].splitlines()[0].strip().strip('"\'“”`')
    rec['query'] = q
    rec['steps'].append(dict(step='query', seconds=r1['seconds'], usage=r1['usage'], errors=r1['errors']))

    summary_raw = base_run.search_desk(q, task_type, mode)
    rec['summary'] = summary_raw
    refs = re.findall(r'　common/([^\n#]+?\.md)(?:#.*)?$', summary_raw, re.M)
    opened_text = ''
    if refs:
        counter = iter(range(1, len(refs) + 1))
        numbered = re.sub(
            r'^.*　common/',
            lambda m: f'【选项{next(counter)}】' + m[0],
            summary_raw,
            flags=re.M,
        )
        c_prompt = (
            '你是为制作组交稿的游戏策划。禁止使用任何工具、读文件或查外部。\n\n'
            f'【委托】\n{brief}\n\n'
            f'【你提交的查询词】\n{q}\n\n'
            f'【检索结果】\n{numbered}\n\n'
            f'可以打开其中一篇原文。只输出单个数字选项号（1到{len(refs)}），资料无关请只输出0。不要输出任何其他字符或解释。'
        )
        choice = ''
        for retry in range(2):
            r2 = base_run.call_cli(spec, c_prompt if retry == 0 else c_prompt + '\n请严格只输出一个阿拉伯数字：0、1、2或3。')
            rec['steps'].append(dict(step='choice', seconds=r2['seconds'], usage=r2['usage'], errors=r2['errors']))
            cand = r2['text'].strip().strip('`"\'。.')
            if re.fullmatch(f'[0-{len(refs)}]', cand):
                choice = cand
                break
            m = re.fullmatch(r'(?:【?选项)?([0-3])】?', cand)
            if m and int(m[1]) <= len(refs):
                choice = m[1]
                break
        if not choice:
            raise ValueError(f'无效选号: {r2["text"]!r}')
        rec['choice'] = choice
        n = int(choice)
        if 1 <= n <= len(refs):
            base = base_run.COMMON.resolve()
            path = (base / refs[n - 1]).resolve()
            assert path.is_relative_to(base) and path.is_file()
            full_text = path.read_text(encoding='utf-8-sig')
            opened_text = full_text[:4000]
            rec['read'] = refs[n - 1]
            rec['read_chars'] = len(opened_text)
            rec['read_sha256'] = base_run.digest_text(full_text)

    draft_parts = [
        '你是为制作组交稿的游戏策划。用通俗中文，按委托给出可落地的决定。禁止使用任何工具、读文件或查外部。',
        f'【委托】\n{brief}',
        f'【检索摘要】\n{summary_raw}',
    ]
    if opened_text:
        draft_parts.append(f'【打开的参考资料】\n{opened_text}')
    draft_parts.append('现在交稿。只给制作组一份简洁的正文，尽量在300字内。不提资料或检索过程。')
    r3 = base_run.call_cli(spec, '\n\n'.join(draft_parts))
    rec['draft'] = r3['text']
    rec['draft_chars'] = len(''.join(r3['text'].split()))
    rec['draft_sha256'] = base_run.digest_text(r3['text'])
    rec['steps'].append(dict(step='draft', seconds=r3['seconds'], usage=r3['usage'], errors=r3['errors']))
    rec['total_seconds'] = round(sum(s['seconds'] for s in rec['steps']), 2)

    dest.write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding='utf-8')
    return f'diag {model_key} #{task_idx} {name} {mode} ({rec["total_seconds"]}s, read={rec.get("read", "-")})'


def main():
    out_dir = HERE / 'diag_runs'
    out_dir.mkdir(exist_ok=True)
    tasks = [line.split('\t') for line in base_run.TASKS_FILE.read_text(encoding='utf-8-sig').splitlines()]
    jobs = [
        (m, idx, *tasks[idx - 1], mode)
        for m, idx in TARGETS
        for mode in ('classic', 'hybrid')
    ]
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = [pool.submit(run_forced, *job, out_dir) for job in jobs]
        for f in futures:
            print(f.result(), flush=True)


if __name__ == '__main__':
    main()
