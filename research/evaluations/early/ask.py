"""只返回最高匹配的一段。记录收到的查询与实际返回。"""
import json,sys
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parents[1]))
from route import suggest
if __name__=="__main__":
    tag,query=sys.argv[1:]
    assert tag in "BYVN"
    answer=suggest("设计",query,1) or "未命中。"
    with (P/(tag+".query.json")).open("x",encoding="utf8") as f:
        json.dump(dict(query=query,answer=answer),f,ensure_ascii=False,indent=2)
    print(answer)
