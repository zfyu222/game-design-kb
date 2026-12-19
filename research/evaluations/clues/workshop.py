"""生成单文件。客栈和渡口菜单分别取原有动作与匿名作者稿。"""
from gate import P, parts, base
import json

data = {}
for key,tag in [('甲','A'),('乙','J')]:
    data[key] = [base.read(P/(tag+'.task.txt')).split('\n\n',1)[1],['掀开告示，看看底下画的是什么','把整张告示贴平','替燕青剪掉辫子','先放下手里的活，叫两人当面对账','等雨停，不再插手'],'']
for key,tag in [('丙','P'),('丁','H'),('戊','B')]:
    intro,menu,tail=parts(tag)
    data[key]=[intro,menu.splitlines(),tail]
page=base.read(P/'workshop.src')
(P/'try.html').write_text(page.replace('SAMPLES',json.dumps(data,ensure_ascii=False).replace('<',r'\u003c')),encoding='utf8')
