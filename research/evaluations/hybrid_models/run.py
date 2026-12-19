"""用 DeepSeek Flash (codebuddy) 与 Hydrogen (agy) 复测八道制作委托的闭卷/旧入口/新默认对照。
仅显式运行时启动在线模型；每步在空临时目录执行且核验零工具调用。"""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
COMMON = RESEARCH.parent / 'common'
TASKS_FILE = HERE.parent / 'hybrid' / 'tasks.tsv'

MODELS = {
    'flash': dict(cli='codebuddy', model='deepseek-v4.1-flash', effort='max'),
    'hydrogen': dict(cli='agy', model='gemini-4-hydrogen', effort='medium'),
}
MODES = ['closed', 'classic', 'hybrid']
DESK_LOCK = threading.Lock()


def digest_text(text: str) -> str:
    return sha256(text.encode('utf-8')).hexdigest()


def search_desk(query: str, task: str, method: str) -> str:
    cmd = [sys.executable, '-B', '-X', 'utf8', str(RESEARCH / 'desk.py'), 'ask',
           '--task', task, '-n', '3']
    if method == 'classic':
        cmd.append('--classic')
    with DESK_LOCK:
        p = subprocess.run(cmd + ['--', query], capture_output=True, encoding='utf-8', check=True, timeout=180)
    if p.stderr.strip():
        raise RuntimeError(f'desk.py stderr ({method}): {p.stderr.strip()}')
    return p.stdout.strip()


def call_cli(spec: dict, prompt: str, attempts: int = 3) -> dict:
    errors = []
    for attempt in range(attempts):
        t0 = time.perf_counter()
        try:
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
                if spec['cli'] == 'codebuddy':
                    cb_cmd = shutil.which('codebuddy.cmd')
                    if not cb_cmd:
                        raise RuntimeError('Missing codebuddy.cmd')
                    main = Path(cb_cmd).parent / 'node_modules/@tencent-ai/codebuddy-code/bin/codebuddy'
                    cmd = [
                        shutil.which('node'), str(main),
                        '--tools', '',
                        '--no-session-persistence',
                        '--model', spec['model'],
                        '--effort', spec['effort'],
                        '--output-format', 'stream-json',
                        '-p', prompt,
                    ]
                    timeout = 240
                else:
                    agy = shutil.which('agy')
                    if not agy:
                        raise RuntimeError('Missing agy')
                    cmd = [
                        agy,
                        '-p', prompt,
                        '--disable-slash-commands',
                        '--print-timeout', '180s',
                        '--model', spec['model'],
                        '--effort', spec['effort'],
                        '--output-format', 'stream-json',
                    ]
                    timeout = 210

                proc = subprocess.run(
                    cmd, cwd=tmp, stdin=subprocess.DEVNULL,
                    capture_output=True, timeout=timeout,
                )
                elapsed = round(time.perf_counter() - t0, 2)
                if proc.returncode != 0:
                    err_msg = proc.stderr.decode('utf-8', errors='replace')[-300:]
                    raise RuntimeError(f"exit {proc.returncode}: {err_msg}")

                lines = [json.loads(x) for x in proc.stdout.decode('utf-8-sig').splitlines() if x.strip()]
                if not lines:
                    raise RuntimeError('empty stream-json')

                if spec['cli'] == 'codebuddy':
                    if lines[0].get('model') != spec['model']:
                        raise RuntimeError(f"unexpected model {lines[0].get('model')}")
                    for ev in lines:
                        if ev.get('type') == 'assistant':
                            for item in ev.get('message', {}).get('content', []):
                                if isinstance(item, dict) and item.get('type') == 'tool_use':
                                    raise RuntimeError(f"forbidden tool_use: {item.get('name')}")
                    last = lines[-1]
                    if last.get('type') != 'result' or last.get('is_error'):
                        raise RuntimeError(f"bad result: {last.get('type')}")
                    text = (last.get('result') or '').strip()
                    usage = {k: v for k, v in last.get('usage', {}).items()
                             if isinstance(v, int) and 'thinking' not in k and 'reasoning' not in k}
                else:
                    if lines[0].get('init', {}).get('model') != spec['model']:
                        raise RuntimeError(f"unexpected model {lines[0].get('init', {}).get('model')}")
                    for ev in lines:
                        if ev.get('step_update', {}).get('step_type') == 'tool':
                            raise RuntimeError('forbidden tool call in agy')
                    last = lines[-1].get('result', {})
                    if last.get('status') != 'SUCCESS':
                        raise RuntimeError(f"agy status: {last.get('status')}")
                    text = (last.get('response') or '').strip()
                    usage = {k: v for k, v in last.get('usage', {}).items()
                             if isinstance(v, int) and 'thinking' not in k and 'reasoning' not in k}

                if not text:
                    raise RuntimeError('empty response text')
                return dict(text=text, seconds=elapsed, usage=usage, errors=errors)
        except Exception as exc:
            errors.append(f"try{attempt+1}:{type(exc).__name__}:{str(exc)[:160]}")
            if attempt + 1 < attempts:
                time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"CLI failed after {attempts} attempts: {errors}")


def run_one(model_key: str, task_idx: int, name: str, task_type: str, brief: str, mode: str, out_dir: Path):
    dest = out_dir / f'{model_key}_{task_idx}_{mode}.json'
    if dest.exists():
        return f'skip {dest.name}'

    spec = MODELS[model_key]
    rec = dict(
        model_key=model_key,
        model=spec['model'],
        effort=spec['effort'],
        task_index=task_idx,
        task_name=name,
        task_type=task_type,
        method=mode,
        steps=[],
    )

    summary_raw = ''
    opened_text = ''

    if mode != 'closed':
        q_prompt = (
            '你是为制作组交稿的游戏策划。用通俗中文，按委托给出可落地的决定。禁止使用任何工具、读文件或查外部。\n\n'
            f'【委托】\n{brief}\n\n'
            '可以用 desk.py ask 查公共策划库。由你决定查什么，只输出一句查询词，若已有把握无需查阅只输出“跳过”。暂不交稿，不要解释或加多余前后缀。'
        )
        r1 = call_cli(spec, q_prompt)
        q = r1['text'].splitlines()[0].strip().strip('"\'“”`')
        rec['query'] = q
        rec['steps'].append(dict(step='query', seconds=r1['seconds'], usage=r1['usage'], errors=r1['errors']))

        if q and not q.startswith('跳过'):
            summary_raw = search_desk(q, task_type, mode)
            rec['summary'] = summary_raw
            refs = re.findall(r'　common/([^\n#]+?\.md)(?:#.*)?$', summary_raw, re.M)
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
                    f'可以打开其中一篇原文。只输出单个数字选项号（1到{len(refs)}），资料无关或已足够请只输出0。不要输出任何其他字符或解释。'
                )
                choice = ''
                for retry in range(2):
                    r2 = call_cli(spec, c_prompt if retry == 0 else c_prompt + '\n请严格只输出一个阿拉伯数字：0、1、2或3。')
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
                    raise ValueError(f'无效选号 ({model_key} {name} {mode}): {r2["text"]!r}')
                rec['choice'] = choice
                n = int(choice)
                if 1 <= n <= len(refs):
                    base = COMMON.resolve()
                    path = (base / refs[n - 1]).resolve()
                    assert path.is_relative_to(base) and path.is_file()
                    full_text = path.read_text(encoding='utf-8-sig')
                    opened_text = full_text[:4000]
                    rec['read'] = refs[n - 1]
                    rec['read_chars'] = len(opened_text)
                    rec['read_sha256'] = digest_text(full_text)

    draft_parts = [
        '你是为制作组交稿的游戏策划。用通俗中文，按委托给出可落地的决定。禁止使用任何工具、读文件或查外部。',
        f'【委托】\n{brief}',
    ]
    if summary_raw:
        draft_parts.append(f'【检索摘要】\n{summary_raw}')
    if opened_text:
        draft_parts.append(f'【打开的参考资料】\n{opened_text}')
    draft_parts.append('现在交稿。只给制作组一份简洁的正文，尽量在300字内。不提资料或检索过程。')
    d_prompt = '\n\n'.join(draft_parts)

    r3 = call_cli(spec, d_prompt)
    rec['draft'] = r3['text']
    rec['draft_chars'] = len(''.join(r3['text'].split()))
    rec['draft_sha256'] = digest_text(r3['text'])
    rec['steps'].append(dict(step='draft', seconds=r3['seconds'], usage=r3['usage'], errors=r3['errors']))
    rec['total_seconds'] = round(sum(s['seconds'] for s in rec['steps']), 2)

    dest.write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding='utf-8')
    return f'done {model_key} #{task_idx} {name} {mode} ({rec["total_seconds"]}s, read={rec.get("read", "-")})'


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ('smoke', 'run'):
        sys.exit('用法: python run.py smoke | python run.py run [flash|hydrogen|all]')
    out_dir = HERE / 'runs'
    out_dir.mkdir(exist_ok=True)
    tasks = [line.split('\t') for line in TASKS_FILE.read_text(encoding='utf-8-sig').splitlines()]
    assert len(tasks) == 8

    if sys.argv[1] == 'smoke':
        jobs = [('flash', 1, *tasks[0], 'hybrid'), ('hydrogen', 1, *tasks[0], 'hybrid')]
    else:
        target = sys.argv[2] if len(sys.argv) > 2 else 'all'
        selected_models = list(MODELS) if target == 'all' else [target]
        jobs = [
            (m, i, name, ttype, brief, mode)
            for m in selected_models
            for i, (name, ttype, brief) in enumerate(tasks, 1)
            for mode in MODES
        ]

    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = [pool.submit(run_one, *job, out_dir) for job in jobs]
        for f in futures:
            print(f.result(), flush=True)


if __name__ == '__main__':
    main()
