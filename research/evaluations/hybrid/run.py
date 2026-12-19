"""每题独立本机上下文。模型只能提供查找词和页码，不执行模型给出的命令。"""
import json
from pathlib import Path
import random
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
sys.path.insert(0, str(RESEARCH / 'semantic/local'))
from service import session

HASH = '3605803b982cb64aead44f6c1b2ae36e3acdb41d8e46c8a94c6533bc4c67e597'
ROLES = ['closed', 'classic', 'hybrid']


def search(q, task, method):
    cmd = [sys.executable, '-B', '-X', 'utf8', RESEARCH/'desk.py', 'ask',
           '--task', task, '-n', '3']
    if method == 'classic':
        cmd.append('--classic')
    p = subprocess.run(cmd + ['--', q], capture_output=True, encoding='utf8', check=True)
    if p.stderr.strip():
        raise RuntimeError(p.stderr)
    return p.stdout.strip()


def answer(call, task, brief, method, numbered):
    messages = [dict(role='system', content='你是为制作组交稿的游戏策划。用通俗中文，按委托给出可落地的决定。')]
    def ask(prompt, length, grammar=None):
        messages.append(dict(role='user', content=prompt))
        options = dict(messages=messages, temperature=0, seed=37, max_tokens=length)
        if grammar:
            options['grammar'] = grammar
        reply = call('/v1/chat/completions', options)['choices'][0]
        text = reply['message']['content'].strip()
        messages.append(dict(role='assistant', content=text))
        return text, reply['finish_reason']

    log = dict(method=method)
    if method != 'closed':
        q, _ = ask(brief + '\n可以用 desk.py ask 查公共策划库。由你决定查什么，只输出一句查询词，若已有把握无需查阅只输出“跳过”。暂不交稿。', 96)
        log['query'] = q
        if q and not q.startswith('跳过'):
            result = search(q, task, method)
            log['summary'] = result
            refs = re.findall(r'　common/([^\n#]+?\.md)(?:#.*)?$', result, re.M)
            if refs:
                if numbered:
                    counter = iter(range(1, len(refs)+1))
                    result = re.sub(r'^.*　common/', lambda m: f'【选项{next(counter)}】'+m[0],
                                    result, flags=re.M)
                    choice, _ = ask(result + '\n可以打开一篇原文。只输出选项号，资料无关或足够请输出0。',
                                    8, f'root ::= [0-{len(refs)}]')
                    if not re.fullmatch(f'[0-{len(refs)}]', choice):
                        raise ValueError('无效选项')
                else:
                    choice, _ = ask(result + '\n可按展示顺序打开一篇原文。只输出序号，已有足够信息请输出0。', 8)
                log['choice'] = choice
                pos = re.search('[0-3]', choice)
                n = int(pos[0]) if pos else 0
                if 1 <= n <= len(refs):
                    base = (RESEARCH.parent/'common').resolve()
                    path = (base/refs[n-1]).resolve()
                    assert path.is_relative_to(base)
                    log['read'] = refs[n-1]
                    messages.append(dict(role='user', content=path.read_text(encoding='utf-8-sig')[:4000]))
    log['draft'], log['stop'] = ask(brief + '\n现在交稿。只给制作组一份简洁的正文，尽量在300字内。不提资料或检索过程。', 720)
    return log


def run(folder, out, numbered):
    out.mkdir(exist_ok=False)
    tasks = (HERE/'tasks.tsv').read_text(encoding='utf-8-sig').splitlines()
    with session(folder, 'writer.gguf', HASH, ['-np','1','-c','8192'], timeout=120) as call:
        for i, line in enumerate(tasks, 1):
            name, task, brief = line.split('\t')
            roles = ROLES.copy()
            random.SystemRandom().shuffle(roles)
            logs = {code:answer(call, task, brief, method, numbered) for code,method in zip('ABC',roles)}
            with (out/f'{i}.json').open('x', encoding='utf8') as f:
                json.dump(logs, f, ensure_ascii=False, indent=1)
            print(name, '完成', flush=True)


if __name__ == '__main__':
    run(Path(sys.argv[1]), HERE/sys.argv[2], '--original' not in sys.argv)
