"""回放当时主动提交的查询，只核对检索方向，不重写也不重评旧稿。"""
import sys
sys.dont_write_bytecode=True
from audit import load,logs
from desk import lookup_request

def keys(body):
    return [s.split('（')[0] for s in body.splitlines() if '） common/' in s]

def run():
    original=load('archive')['returns']
    for t in 'DS':
        for r in logs(t):
            args=r['args']
            if args[0]!='route':continue
            before=keys(original[r['sha']])
            after=keys(lookup_request(t,args))
            print(t,args[-1][:15],before,'→',after)

if __name__=='__main__':run()
