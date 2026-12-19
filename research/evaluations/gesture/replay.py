"""逐条对比实际推荐与当前推荐，按专题列出。"""
from study import load,logs,lookup_request
def topics(text):
    return [line.split('（')[0] for line in text.splitlines() if '） common/' in line]
if __name__=='__main__':
    saved=load('archive')['returns']
    for t in 'QADS':
        for row in logs(t):
            a=row['args']
            if a[0]=='route':
                print(t,a[-1][:20],topics(saved[row['sha']]),'→',topics(lookup_request('D',a)))
