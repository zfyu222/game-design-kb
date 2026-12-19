"""仅使用 Gemini 4 Hydrogen (agy CLI) 在新八题上检验通俗改写后公共知识库的效果。
仅显式运行时启动在线模型；每步在空临时目录执行且核验零内置工具调用。"""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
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
DESIGN = RESEARCH.parent
COMMON = DESIGN / 'common'
CORE_FILE = COMMON / 'core.md'
TASKS_FILE = HERE / 'tasks.tsv'

SPEC = dict(cli='agy', model='gemini-4-hydrogen', effort='medium')
MODES = ['closed', 'kb_auto', 'kb_forced']
DESK_LOCK = threading.Lock()
REF_RE = re.compile(r'　((?:common|research/wiki/cases)/[^\n#]+?\.md)(?:#.*)?$', re.M)
NUM_PREFIX_RE = re.compile(r'^.*　(?=(?:common|research/wiki/cases)/)', re.M)


def digest_text(text: str) -> str:
    return sha256(text.encode('utf-8')).hexdigest()


def search_desk(query: str, task: str) -> str:
    cmd = [
        sys.executable, '-B', '-X', 'utf8',
        str(RESEARCH / 'desk.py'), 'ask',
        '--task', task, '-n', '3', '--cases', '--', query,
    ]
    with DESK_LOCK:
        p = subprocess.run(cmd, capture_output=True, encoding='utf-8', check=True, timeout=180)
    if p.stderr.strip():
        raise RuntimeError(f'desk.py stderr: {p.stderr.strip()}')
    return p.stdout.strip()


def call_agy(prompt: str, attempts: int = 3) -> dict:
    agy = shutil.which('agy')
    if not agy:
        raise RuntimeError('Missing agy')
    errors = []
    for attempt in range(attempts):
        t0 = time.perf_counter()
        try:
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
                cmd = [
                    agy,
                    '-p', prompt,
                    '--disable-slash-commands',
                    '--print-timeout', '180s',
                    '--model', SPEC['model'],
                    '--effort', SPEC['effort'],
                    '--output-format', 'stream-json',
                ]
                proc = subprocess.run(
                    cmd, cwd=tmp, stdin=subprocess.DEVNULL,
                    capture_output=True, timeout=210,
                )
                elapsed = round(time.perf_counter() - t0, 2)
                if proc.returncode != 0:
                    err_msg = proc.stderr.decode('utf-8', errors='replace')[-300:]
                    raise RuntimeError(f'exit {proc.returncode}: {err_msg}')

                lines = [json.loads(x) for x in proc.stdout.decode('utf-8-sig').splitlines() if x.strip()]
                if not lines:
                    raise RuntimeError('empty stream-json')
                if lines[0].get('init', {}).get('model') != SPEC['model']:
                    raise RuntimeError(f"unexpected model {lines[0].get('init', {}).get('model')}")
                for ev in lines:
                    if ev.get('step_update', {}).get('step_type') == 'tool':
                        raise RuntimeError('forbidden tool call in agy')
                last = lines[-1].get('result', {})
                if last.get('status') != 'SUCCESS':
                    raise RuntimeError(f"agy status: {last.get('status')}")
                text = (last.get('response') or '').strip()
                usage = {
                    k: v for k, v in last.get('usage', {}).items()
                    if isinstance(v, int) and 'thinking' not in k and 'reasoning' not in k
                }
                if not text:
                    raise RuntimeError('empty response text')
                return dict(text=text, seconds=elapsed, usage=usage, errors=errors)
        except Exception as exc:
            errors.append(f'try{attempt + 1}:{type(exc).__name__}:{str(exc)[:160]}')
            if attempt + 1 < attempts:
                time.sleep(2 * (attempt + 1))
    raise RuntimeError(f'agy failed after {attempts} attempts: {errors}')


def run_one(task_idx: int, name: str, task_type: str, brief: str, mode: str, out_dir: Path) -> str:
    dest = out_dir / f'hydrogen_{task_idx}_{mode}.json'
    if dest.exists():
        return f'skip {dest.name}'

    rec = dict(
        model_key='hydrogen',
        model=SPEC['model'],
        effort=SPEC['effort'],
        task_index=task_idx,
        task_name=name,
        task_type=task_type,
        method=mode,
        steps=[],
    )

    core_text = ''
    summary_raw = ''
    opened_text = ''

    if mode != 'closed':
        core_text = CORE_FILE.read_text(encoding='utf-8-sig')
        rec['core_sha256'] = digest_text(core_text)

        if mode == 'kb_auto':
            q_instr = (
                '你手头有这份【策划常驻摘要】，还可以用 desk.py ask（含 --cases 经验检索）查一次公共策划库。'
                '由你决定要不要查、查什么；若要查，请尽量保留委托中决定成败的关键条件，只输出一句查询词；'
                '若确认已有把握无需查阅，只输出“跳过”。暂不交稿，不要解释或加多余前后缀。'
            )
        else:
            q_instr = (
                '请先用 desk.py ask（含 --cases 经验检索）查一次公共策划库（本步必须查询，不可跳过）。'
                '请尽量保留委托中决定成败的关键条件，只输出一句查询词。暂不交稿，不要解释或加多余前后缀。'
            )

        q_prompt = (
            '你是为制作组交稿的游戏策划。用通俗中文，按委托给出可落地的决定。禁止使用任何工具、读文件或查外部。\n\n'
            f'【策划常驻摘要】\n{core_text}\n\n'
            f'【委托】\n{brief}\n\n'
            f'{q_instr}'
        )
        r1 = call_agy(q_prompt)
        q = r1['text'].splitlines()[0].strip().strip('"\'“”`')
        if mode == 'kb_forced' and (not q or q.startswith('跳过')):
            raise ValueError(f'kb_forced 违规跳过 ({name}): {r1["text"]!r}')
        rec['query'] = q
        rec['steps'].append(dict(step='query', seconds=r1['seconds'], usage=r1['usage'], errors=r1['errors']))

        if q and not q.startswith('跳过'):
            summary_raw = search_desk(q, task_type)
            rec['summary'] = summary_raw
            refs = REF_RE.findall(summary_raw)
            if refs:
                counter = iter(range(1, len(refs) + 1))
                numbered = NUM_PREFIX_RE.sub(lambda m: f'【选项{next(counter)}】' + m[0], summary_raw)
                c_prompt = (
                    '你是为制作组交稿的游戏策划。禁止使用任何工具、读文件或查外部。\n\n'
                    f'【委托】\n{brief}\n\n'
                    f'【你提交的查询词】\n{q}\n\n'
                    f'【检索结果】\n{numbered}\n\n'
                    f'可以打开其中一篇原文。只输出单个数字选项号（1到{len(refs)}），资料无关或已足够请只输出0。不要输出任何其他字符或解释。'
                )
                valid_nums = '、'.join(str(x) for x in range(len(refs) + 1))
                choice = ''
                for retry in range(2):
                    r2 = call_agy(c_prompt if retry == 0 else c_prompt + f'\n请严格只输出一个阿拉伯数字：{valid_nums}。')
                    rec['steps'].append(dict(step='choice', seconds=r2['seconds'], usage=r2['usage'], errors=r2['errors']))
                    cand = r2['text'].strip().strip('`"\'。.')
                    if cand.isdigit() and 0 <= int(cand) <= len(refs):
                        choice = str(int(cand))
                        break
                    m = re.fullmatch(r'(?:【?选项)?(\d+)】?', cand)
                    if m and 0 <= int(m[1]) <= len(refs):
                        choice = str(int(m[1]))
                        break
                if not choice:
                    raise ValueError(f'无效选号 ({name} {mode}): {r2["text"]!r}')
                rec['choice'] = choice
                n = int(choice)
                if 1 <= n <= len(refs):
                    base = DESIGN.resolve()
                    path = (base / refs[n - 1]).resolve()
                    assert path.is_relative_to(base) and path.is_file()
                    full_text = path.read_text(encoding='utf-8-sig')
                    opened_text = full_text[:6500]
                    rec['read'] = refs[n - 1]
                    rec['read_chars'] = len(opened_text)
                    rec['read_sha256'] = digest_text(full_text)

    draft_parts = [
        '你是为制作组交稿的游戏策划。用通俗中文，按委托给出可落地的决定。禁止使用任何工具、读文件或查外部。',
    ]
    if core_text:
        draft_parts.append(f'【策划常驻摘要】\n{core_text}')
    draft_parts.append(f'【委托】\n{brief}')
    if summary_raw:
        draft_parts.append(f'【检索摘要】\n{summary_raw}')
    if opened_text:
        draft_parts.append(f'【打开的参考资料】\n{opened_text}')
    draft_parts.append('现在交稿。只给制作组一份简洁的正文，尽量在500字以内。不提资料或检索过程。')

    r3 = call_agy('\n\n'.join(draft_parts))
    rec['draft'] = r3['text']
    rec['draft_chars'] = len(''.join(r3['text'].split()))
    rec['draft_sha256'] = digest_text(r3['text'])
    rec['steps'].append(dict(step='draft', seconds=r3['seconds'], usage=r3['usage'], errors=r3['errors']))
    rec['total_seconds'] = round(sum(s['seconds'] for s in rec['steps']), 2)

    dest.write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding='utf-8')
    return f'done #{task_idx} {name} {mode} ({rec["total_seconds"]}s, read={rec.get("read", "-")})'


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ('smoke', 'run'):
        sys.exit('用法: python run.py smoke | python run.py run')
    out_dir = HERE / 'runs'
    out_dir.mkdir(exist_ok=True)
    tasks = [line.split('\t') for line in TASKS_FILE.read_text(encoding='utf-8-sig').splitlines()]
    assert len(tasks) == 8 and all(len(row) == 3 for row in tasks)

    if sys.argv[1] == 'smoke':
        print(run_one(1, *tasks[0], 'kb_forced', out_dir), flush=True)
        return

    jobs = [
        (i, name, ttype, brief, mode)
        for i, (name, ttype, brief) in enumerate(tasks, 1)
        for mode in MODES
    ]
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = [pool.submit(run_one, *job, out_dir) for job in jobs]
        for f in futures:
            print(f.result(), flush=True)


if __name__ == '__main__':
    main()
