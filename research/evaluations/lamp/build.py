import sys,json
sys.dont_write_bytecode=True
from walk import P,load
def render():
    tables={label:load(key) for label,key in [('试玩稿','release'),('旧表 · 找问题','old'),('稿 G · 终稿','G2'),('稿 R · 终稿','R2'),('稿 P · 终稿','P2'),('稿 L · 终稿','L2')]}
    return (P/'page.template').read_text(encoding='utf8').replace('/*TABLES*/',json.dumps(tables,ensure_ascii=False).replace('</','<\\/'))
if __name__=='__main__':
    (P/'play.html').write_text(render(),encoding='utf8')
