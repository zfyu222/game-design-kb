"""仅导出玩家能看到的文字，重复稿只评一次。"""
from walk import load,P
import json
def shown():
    blind={}
    mapping={}
    for tag in ['P2','G1','L1','R2','G2','P1','R1','L2','release']:
        v=load(tag)
        text={n:[v[n][0]]+[x.split('|')[2] for x in v[n][1:]] for n in sorted(v)}
        key=next((k for k,val in blind.items() if val==text),None)
        if not key:
            key='稿'+str(len(blind)+1)
            blind[key]=text
        mapping[tag]=key
    return blind,mapping
if __name__=='__main__':
    pages,mapping=shown()
    (P/'pages.json').write_text(json.dumps(pages,ensure_ascii=False,indent=2),encoding='utf8')
    print(mapping)
