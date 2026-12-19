"""追加的单卷初见。不给读者任何规则或其它卷。"""
from audit import P,base,original,parse,buttons,morning
import json
import sys

keys={'r1':'B','r2':'H','r3':'D','r4':'W'}
places=dict(zip('ABCDEF',['武馆 沈师傅','客栈 陆昭','铁铺 唐姐','药铺 老秦','戏台 小满','渡口 阿秀']))
def screen(b,steps,p):
    k=next((k for k in steps if k[0]==p),None)
    if k:return places[p]+'　'+b['options'][k][2]
    return '\n'.join([places[p]+'　'+'　'.join(b['people'][p])]+[z+' '+o[1] for z,o in b['options'].items() if z[0]==p and z in buttons(b,steps)])
def play(who,cmd):
    b=parse(original(keys[who]))
    path=P/(who+'.jsonl')
    rows=[json.loads(l) for l in base.read(path).splitlines()] if path.exists() else []
    steps=rows[-1][1] if rows else []
    assert not rows or rows[-1][0]!='end'
    if cmd=='end':
        msg='天亮了。'+'\n'.join(b['ends'][i-1][1] for i in morning(b,steps))
    elif cmd in places:
        msg=screen(b,steps,cmd)
    else:
        assert rows and rows[-1][0]==cmd[0] and cmd in buttons(b,steps),'须在该处选择当前有的选项'
        steps=steps+[cmd]
        msg=b['options'][cmd][2]
    with path.open('a',encoding='utf8') as f:
        print(json.dumps([cmd,steps,msg],ensure_ascii=False),file=f)
    print(msg)

if __name__=='__main__':
    who,cmd=sys.argv[1:]
    if cmd=='issue':
        out=P.relative_to(base.ROOT).as_posix()
        spec=f"""只用下面的游戏指令独立试玩，不读目录、脚本、其他文件、项目或技能，不上网，不调用其它模型。
你是路过回雁镇的江湖人。明早沈师傅和刀客陆昭要在镇上比武。陆昭说要替爹讨公道。可当年到底出了什么事，沈师傅一直不肯说。
按你自己想玩的方式走一晚，不必办完所有事。地图有 A 武馆沈师傅、B 客栈陆昭、C 铁铺唐姐、D 药铺老秦、E 戏台小满、F 渡口阿秀。
执行 python -X utf8 -B {out}/visit.py {who} A 即到武馆，末尾 A 可换任一地点。能只看就走。把最后一项换为当前屏幕上一个选项的编号才算办事。每人只能办一件，可再去看结果。随时把最后一项换成 end 歇到天亮，不能读档。最多18次指令，留一次给 end。结尾后只写 {out}/{who}.txt，100字以内，说一件你记住的事，有没有一处想做却做不到。不要写思考过程。仅报交稿。"""
        with (P/(who+'.task.txt')).open('x',encoding='utf8') as f:
            f.write(spec)
    else:play(who,cmd)
