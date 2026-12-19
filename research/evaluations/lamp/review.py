"""先收稿再展示指定的一次复查材料。"""
import sys,json,hashlib
sys.dont_write_bytecode=True
from walk import P,preview
def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()
def pack(t,data):
    info='只看一次自己写的表，复查后直接交终稿。不要运行其它命令测试。'
    if t in 'RP':
        try:
            info+='\n额外提供四段按稿操作时屏幕上看到的内容。\n'+preview(json.loads(data))
        except (ValueError,TypeError,AttributeError,KeyError) as exc:
            info+='\n读表失败 '+str(exc)
    return info
if __name__=='__main__':
    t=sys.argv[1]
    assert t in tuple('GRPL')
    data=(P/(t+'1.json')).read_text(encoding='utf-8-sig').strip()
    info=pack(t,data)
    with (P/(t+'.log.json')).open('x',encoding='utf8') as f:
        json.dump(dict(sha=digest(data),info=info),f,ensure_ascii=False,indent=2)
    print(data+'\n'+info)
