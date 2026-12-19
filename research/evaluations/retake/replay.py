"""用封存材料中的真实查询对照当前入口，不修改作者日志。"""
from study import load,logs,lookup_request

def topics(text):
    return [line.split('（')[0] for line in text.splitlines() if '） common/' in line]

if __name__=='__main__':
    old=load('archive')['returns']
    for t in 'DS':
        for r in logs(t):
            args=r['args']
            if args[0]=='route':
                print(t,args[-1],topics(old[r['sha']]),'→',topics(lookup_request(t,args)))
