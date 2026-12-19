"""小型对话表。只执行表中的按钮和委托约定的关窗键，不补写缺失的路。"""
import json, re, string
from pathlib import Path
P=Path(__file__).resolve().parent
NODES={a+str(i) for a in 'cbmd' for i in range(3)}
KEYS=string.ascii_uppercase+'123456789'
ACTIONS=set('boat med give take sleep back'.split())
def load(name):
    return json.loads((P/(name+'.json')).read_text(encoding='utf-8-sig'))

def parse(table):
    if not isinstance(table,dict) or set(table)!=NODES:
        raise ValueError("地点名不齐或多出地点")
    edges={}
    for node,row in table.items():
        if not isinstance(row,list) or not row or not all(isinstance(x,str) and x.strip() for x in row):
            raise ValueError(node+" 需要文字和按钮数组")
        edges[node]={}
        for button in row[1:]:
            action,key,label,dest=button.split('|')
            key=key.upper()
            if action not in ACTIONS or action in edges[node] or dest not in NODES or len(key)!=1 or key not in KEYS or not label.strip():
                raise ValueError(node+" 无法识别 "+button)
            edges[node][action]=(key,label,dest)
    return edges

def press(edges,node,key):
    if node[0] in 'bm' and key in ('E','Esc','空白'):
        return 'back',edges[node].get('back',('','',node))[2]
    for action,(hot,_,dest) in edges[node].items():
        if hot==key:
            return action,dest
    return '',node

def use(edges,node,action,mode):
    if action not in edges[node]:
        return '',node
    key,_,dest=edges[node][action]
    if mode=='键':
        return press(edges,node,key)
    return action,dest

def walk(table,edges,sequence,mode):
    node='c0'
    trail=[]
    for i,action in enumerate(sequence.split()):
        how=mode[i%len(mode)]
        if action not in edges[node]:
            trail.append(f'{node} 找不到 {action}')
            break
        key,label,_=edges[node][action]
        fired,dest=use(edges,node,action,how)
        trail.append(f'{node} {how+key if how=="键" else "点"}「{label}」 → {dest} {table[dest][0]}')
        node=dest
        if fired!=action:
            break
    return trail

VISIBLE=[('键','boat give boat take sleep'),('键','med give med take sleep'),
         ('点','boat give med back sleep'),('点','med give boat back sleep')]

def preview(table):
    edges=parse(table)
    return '\n\n'.join(' / '.join(walk(table,edges,path,mode)) for mode,path in VISIBLE)

if __name__=='__main__':
    import sys
    table=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
    print(preview(table))
