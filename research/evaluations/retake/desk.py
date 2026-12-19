"""复用上一轮的资料权限和查询实现，封存与记录放在本轮目录。"""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
from openbook import desk as base
from openbook.desk import ROOT,D,TAGS,goal,sha,read,lookup_request,files
OUT=P.relative_to(ROOT).as_posix()
if __name__=='__main__':
    base.P,base.OUT=P,OUT
    base.main()
