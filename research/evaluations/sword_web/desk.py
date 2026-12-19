"""沿用项目只读入口，将实际取到的内容在请求时留档。"""
import sys,json
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
from openbook import desk as base
from openbook.desk import read,ROOT,D,goal,sha
get=base.lookup_request
def request(t,args):
    if t not in ('R','T'): raise ValueError('未开放资料')
    v=get('D',args)
    with (P/(t+'.returns.jsonl')).open('a',encoding='utf8') as f:
        f.write(json.dumps([args,v],ensure_ascii=False)+'\n')
    return v
if __name__=='__main__':
    base.P,base.OUT,base.TAGS,base.lookup_request=P,P.relative_to(ROOT).as_posix(),'KRMT',request
    base.main()
