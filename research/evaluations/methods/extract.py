"""提取交稿与访问元数据。不复制原始模型会话。"""
from pathlib import Path
from hashlib import sha256
import json, sys, re
HERE=Path(__file__).resolve().parent
def digest(path):
    return sha256(path.read_bytes()).hexdigest()

def parts(text):
    heads=list(re.finditer(r'(?m)^[#* \t]*(早市|山门|客栈|比剑|擂鼓|鱼铺)[* \t：:]*\r?$',text))
    assert [m[1] for m in heads] in (['早市','山门','客栈'],['比剑','擂鼓','鱼铺']),text[:40]
    offsets=[m.start() for m in heads]+[len(text)]
    return {m[1]:text[offsets[i]:offsets[i+1]].strip() for i,m in enumerate(heads)}

def extract(tmp,k):
    log=[]
    meta=json.loads((tmp/(k+'.meta')).read_text())
    assert meta['code']==0
    stream=[json.loads(line) for line in (tmp/(k+'.jsonl')).read_text(encoding='utf8').splitlines() if line.strip()]
    if meta['model'].startswith('deepseek'):
        assert stream[0]['model']==meta['model']
        last=stream[-1]
        assert last['type']=='result' and not last.get('is_error')
        text=last['result']
        requests={}
        for item in stream:
            if item.get('type') not in ('assistant','user'):continue
            for t in item['message']['content']:
                if not isinstance(t,dict):continue
                if t['type']=='tool_use':requests[t['id']]=(t['name'],t['input'])
                if t['type']=='tool_result':
                    name,args=requests.pop(t['tool_use_id'])
                    log.append((name,args,not t.get('is_error',False),str(t.get('content',''))))
        assert not requests
    else:
        assert stream[0]['init']['model']==meta['model']
        last=stream[-1]['result']
        assert last['status']=='SUCCESS'
        text=last['response']
        for item in stream:
            step=item.get('step_update',{})
            if step.get('step_type')=='tool' and step.get('state') not in ('ACTIVE','PENDING'):
                t=step['tool_info']
                output=str(t.get('output',''))
                ok = step['state']=='DONE' and 'Command was terminated' not in output
                if t['name']=='run_command':
                    ok = ok and 'Command exited with code 0' in output
                log.append((t['name'],t['parameters'],ok,output))
    meta['usage']={k:v for k,v in last.get('usage',{}).items() if 'thinking' not in k and isinstance(v,int)}
    tools=[]
    for name,args,ok,out in log:
        row={'tool':name,'ok':ok}
        path=args.get('file_path',args.get('Path',''))
        if path:
            target=(tmp/k/path).resolve()
            row['path']=target.relative_to(tmp/k).as_posix()
            if target.is_file() and ok:
                row.update(bytes=target.stat().st_size,sha256=digest(target))
            for key in ('offset','limit','StartLine','EndLine'):
                if key in args: row[key]=args[key]
        if name in ('Glob','Grep'):row['pattern']=args.get('pattern','')
        if name=='read_file':row['summary']=out[:65]
        if name=='Read' and ok:
            row['method_text']=all(word in out for word in ('再试它两边','遮住敌人','只看游戏留下'))
        if name=='read_file' and ok and 'bytes' in row:
            body=target.read_text(encoding='utf-8-sig').splitlines()
            excerpt='\n'.join(body[args.get('StartLine',1)-1:args.get('EndLine',len(body))])
            row['method_text']=all(word in excerpt for word in ('再试它两边','遮住敌人','只看游戏留下'))
        tools.append(row)
    meta['tools']=tools
    meta['prompt_hash']=digest(tmp/(k+'.prompt'))
    source=HERE/(k+'.txt')
    if source.exists():assert source.read_bytes()==text.encode()
    else:source.write_bytes(text.encode())
    meta['response_hash']=digest(source)
    meta['chars']={title:len(''.join(s.split())) for title,s in parts(text).items()}
    (HERE/(k+'.json')).write_bytes(json.dumps(meta,ensure_ascii=False,indent=2).encode())
    print(k,meta['seconds'],meta['chars'],meta['usage'].get('input_tokens'),len(tools),sum(r.get('bytes',0) for r in tools))

if __name__=='__main__':
    for tag in sys.argv[2]:extract(Path(sys.argv[1]),tag)
