"""保留每次请求的返回内容。封存及查阅范围沿用 openbook。"""
import json
import sys
from pathlib import Path
P = Path(__file__).resolve().parent
sys.path.insert(0, str(P.parent))
from openbook import desk as base

get = base.lookup_request

def request(tag, args):
    if tag not in 'BPND':
        raise ValueError('未开放资料')
    value = get('D', args)
    with (P / (tag + '.returns.jsonl')).open('a', encoding='utf8') as out:
        print(json.dumps([args, value], ensure_ascii=False), file=out)
    return value

if __name__ == '__main__':
    base.P, base.OUT = P, P.relative_to(base.ROOT).as_posix()
    base.TAGS, base.lookup_request = 'HBPWND', request
    base.main()
