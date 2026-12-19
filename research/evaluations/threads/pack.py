"""校验封稿和实际返回，生成只含委托及匿名稿的评审文件。"""
import json
import sys
from desk import base, P

# 每道题单独换号。评审收到的文件不包含作者代号和本表。
groups = [
    ('一', '客栈', 'BPH', '云泉月'),
    ('二', '武馆', 'DWN', '茶梨雪'),
    ('三', '客栈', 'WND', '梅山河'),
    ('四', '武馆', 'PHB', '风竹石'),
]

def draft(t, title):
    s = base.read(P / (t + '.txt'))
    assert base.sha(s) == base.read(P / (t + '.sha')), t
    assert s.startswith('客栈\n') and s.count('\n武馆\n') == 1, t
    return s.split('\n武馆\n')[0].strip() if title == '客栈' else '武馆\n'+s.split('\n武馆\n')[1].strip()

def audit():
    for tag in 'HBPWND':
        if not (P / (tag+'.sha')).exists():
            print(tag,'尚未封存')
            continue
        counts = [len(''.join(draft(tag, title).split())) for title in ('客栈','武馆')]
        print(tag, counts, '超长' if max(counts)>550 else '合限')
        if tag in 'HW':
            assert not (P / (tag+'.jsonl')).exists()
            continue
        log = [json.loads(line) for line in base.read(P / (tag+'.jsonl')).splitlines()]
        sent = [json.loads(line) for line in base.read(P / (tag+'.returns.jsonl')).splitlines()]
        assert len(log)==len(sent)
        for q,(args,value) in zip(log,sent):
            assert q['args']==args and q['length']==len(value) and q['sha']==base.sha(value)
            print(' ',len(value), *args)
        print('合计',len(log),sum(q['length'] for q in log))

def pack(idx):
    name = 'reader'+str(idx)
    lines = ['只使用下列委托和匿名稿独立选稿。禁止查阅其他文件、资料、网络或调用模型。只写 knowledge_base/design/research/evaluations/threads/'+name+'.txt，UTF-8。最后仅报交稿。',base.read(P/'brief.md'),base.goal(),
             '按给出的顺序分组阅读。每篇先单独看，写清从哪儿发现联系、想尝试哪一步、去掉联系少了什么、有没有凭空知道或前后矛盾，缺的不要代补。每组最后分开选最想亲手玩和最好交给制作组的各一篇并简述理由，可以平或都不选。无需考核文稿长度。按组号与代号标明，全文简明，每组约350字。']
    for i, title, tags, aliases in groups[::idx]:
        lines.append('第'+i+'组')
        for t, alias in list(zip(tags,aliases))[::idx]:
            lines.append('【'+alias+'】\n'+draft(t,title))
    with (P / (name+'.task.txt')).open('x', encoding='utf8') as f:
        print(*lines, sep='\n\n', file=f)

if __name__ == '__main__':
    audit()
    if '--pack' in sys.argv:
        if not all((P / (tag+'.sha')).exists() for tag in 'HBPWND'):
            sys.exit('仍有作者未封存，暂不发评审稿。')
        for i in (1,-1):
            pack(i)
