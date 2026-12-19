"""用现在的入口重放当时的四句提问，不更新历史日志。"""
from desk import *
sys.path.insert(0,str(D/'research'))
from route import recommend
def replay():
    n=0
    for tag in 'RT':
        for line in read(P/(tag+'.returns.jsonl')).splitlines():
            args,answer=json.loads(line)
            if args[0]!='route':continue
            n+=1
            now=[k for k,*_ in recommend(args[1],args[2])]
            print(tag,args[2],answer.split('（')[0],'->',','.join(now))
            if '彼此影响' in args[2]:assert 'order_checks' in now
            if '不想让' in args[2] or '互相看不见' in args[2]:assert 'character_info' in now
    assert n==4
if __name__=='__main__':replay()
