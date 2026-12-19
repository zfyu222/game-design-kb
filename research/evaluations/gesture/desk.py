"""复用已封存的读档工具。旧版以两份改前副本和原有目录提供相同命令。"""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
from openbook import desk as base
from openbook.desk import ROOT,D,TAGS,goal,sha,read,files
OUT=P.relative_to(ROOT).as_posix()
original=base.lookup_request
def previous(full=True):
    docs=files(True)
    docs.pop('knowledge_base/design/research/relationships/gesture.md')
    docs['.agents/skills/cgame-design/SKILL.md']=P/'skill.before'
    docs['knowledge_base/design/common/topics/relationships/patterns.md']=P/'patterns.before'
    return docs
def lookup_request(t,args):
    if t not in 'QA':
        return original(t,args)
    base.files=previous
    try:
        return original('D',args)
    finally:
        base.files=files
if __name__=='__main__':
    base.P,base.OUT,base.lookup_request=P,OUT,lookup_request
    base.main()
