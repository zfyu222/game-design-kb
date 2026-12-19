"""沿用实际项目只读命令。先封制作提案，再交正文。"""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
from openbook import desk as base
from openbook.desk import ROOT,D,goal,sha,read,files
OUT=P.relative_to(ROOT).as_posix()
TAGS='HJQDFGAS'
original=base.lookup_request
def lookup_request(t,args):
    if t not in 'QADS':
        raise ValueError("无资料权限")
    return original('D',args)
def pitch(t):
    return read(P/(t+'.pitch.txt'))
def signed(t):
    assert sha(pitch(t))==read(P/(t+'.pitch.sha'))
if __name__=='__main__':
    t,cmd=sys.argv[1:3]
    assert t in tuple(TAGS)
    if cmd=='pitch':
        assert not (P/(t+'.txt')).exists()
        with (P/(t+'.pitch.sha')).open('x',encoding='utf8') as f:
            f.write(sha(pitch(t))+'\n')
        print('制作提案已封存，不再修改。按任务单继续写正文。')
    else:
        if cmd=='done':signed(t)
        base.P,base.OUT,base.TAGS,base.lookup_request=P,OUT,TAGS,lookup_request
        base.main()
