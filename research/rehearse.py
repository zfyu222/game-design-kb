"""按交互稿重走鼠标和键盘两条路。只读 JSON，不执行稿内代码。"""
import argparse,json
from collections import deque
from pathlib import Path

def load(path):
    def unique(items):
        d={}
        for k,v in items:
            if k in d: raise ValueError("重复名称 "+k)
            d[k]=v
        return d
    return json.loads(Path(path).read_text(encoding='utf-8-sig'),object_pairs_hook=unique)

def compile_table(data):
    if not isinstance(data,dict) or not data:
        raise ValueError("需要非空地点表")
    edges={}
    for node,row in data.items():
        if not isinstance(row,list) or not row or not all(isinstance(v,str) and v.strip() for v in row):
            raise ValueError(node+" 缺可见正文或按钮格式有误")
        buttons=edges[node]={}
        for raw in row[1:]:
            fields=[x.strip() for x in raw.split('|')]
            if len(fields)!=4 or not all(fields):
                raise ValueError(node+" 按钮应为 动作|按键|文字|去处")
            action,key,text,dest=fields
            if dest not in data: raise ValueError(node+" 指向未写的 "+dest)
            if action in buttons: raise ValueError(node+" 动作名重复 "+action)
            buttons[action]=(key.upper(),text,dest)
    return edges

def inspect(table,plan):
    e=compile_table(table)
    start=plan['start']
    if start not in e: raise ValueError("缺少起点 "+start)
    reserved={k.upper():v for k,v in plan.get('reserved',{}).items()}
    def fire(n,a,keyboard):
        if a not in e[n]: return '',n
        key,_,dest=e[n][a]
        if not keyboard: return a,dest
        used=reserved.get(key)
        if used not in e[n]:
            used=next(b for b,x in e[n].items() if x[0]==key)
        return used,e[n][used][2]

    errors=[]
    for n,actions in plan.get("forbid",{}).items():
        if n not in e or not isinstance(actions,list): raise ValueError("检查禁用动作的地点或列表有误 "+n)
        for a in actions:
            if a in e[n]:
                errors.append(f"{n} 不应出现 {a}「{e[n][a][1]}」")
    for keyboard in [False,True]:
        mode="键" if keyboard else "点"
        paths={start:[]}
        q=deque([start])
        while q:
            node=q.popleft()
            for action,(key,text,dest) in e[node].items():
                result,actual=fire(node,action,keyboard)
                trace=paths[node]+[f"{node} {mode}{key if keyboard else ''}「{text}」"]
                if (result,actual)!=(action,dest):
                    errors.append(" → ".join(trace)+f" 实际触发 {result} 到 {actual}，预期 {action} 到 {dest}")
                if actual not in paths:
                    paths[actual]=trace
                    q.append(actual)
        for missing in sorted(set(e)-set(paths)):
            errors.append(mode+" 从 "+start+" 到不了 "+missing)
        for name,steps in plan.get("cases",{}).items():
            if not isinstance(steps,list) or not steps: raise ValueError(name+" 没有验收步骤")
            n=start
            for i,step in enumerate(steps,1):
                if not isinstance(step,list) or len(step) not in (2,3): raise ValueError(name+" 每步需要动作、地点，可加可见短语")
                action,target=step[:2]
                result,actual=fire(n,action,keyboard)
                if (result,actual)!=(action,target):
                    errors.append(f"{mode} {name} 第{i}步 {n} 想做 {action} 到 {target}，实际 "+(result+" 到 "+actual if result else "没有这个按钮"))
                    break
                n=actual
                if len(step)==3 and step[2] not in table[n][0]:
                    errors.append(f"{mode} {name} 第{i}步 {n} 没看到「{step[2]}」，实际为「{table[n][0]}」")
                    break
    return errors

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("table")
    p.add_argument("plan")
    args=p.parse_args()
    try: errors=inspect(load(args.table),load(args.plan))
    except (ValueError,KeyError,TypeError,OSError,AttributeError) as exc: p.error(str(exc))
    print("\n".join(errors) or "通过。仅核对表中可达性、两种输入和指定经过。")
    raise SystemExit(int(bool(errors)))
