"""从 CLI 记录抽取原稿、模型、访问与用量，不导出内部推理。"""
from hashlib import sha256
from pathlib import Path
import sys, json, re
HERE=Path(__file__).resolve().parent
TITLES=('送药','钟楼','山庄')
def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def split(text):
    pattern = r'(?m)^[#* \t]*(送药|钟楼|山庄)[* \t：:]*\r?$'
    matches=list(re.finditer(pattern,text))
    assert len(matches)==3 and set(m[1] for m in matches)==set(TITLES), text[:40]
    indices=[m.start() for m in matches]+[len(text)]
    return {m[1]:text[indices[i]:indices[i+1]].strip() for i,m in enumerate(matches)}

def collect(root,seat):
    mode, model, effort, reverse=json.loads((root/'settings.json').read_text(encoding='utf8'))[seat]
    events=[json.loads(x) for x in (root/(seat+'.jsonl')).read_text(encoding='utf8').splitlines() if x.strip()]
    resume=root/(seat+'resume.jsonl')
    if resume.exists():
        more=[json.loads(x) for x in resume.read_text(encoding='utf-8-sig').splitlines() if x.strip()]
        assert events[-1].get('type')!='result'
        assert events[0]['session_id']==more[0]['session_id'] and more[0]['model']==model
        events.extend(more)
    meta=json.loads((root/(seat+'.meta')).read_text())
    assert meta['code']==0
    tools=[]
    if model.startswith('gemini'):
        assert events[0]['init']['model']==model
        final=events[-1]['result']
        assert final['status']=='SUCCESS'
        answer=final['response']
        for ev in events:
            e=ev.get('step_update',{})
            if e.get('step_type')=='tool' and e.get('state') not in ('ACTIVE','PENDING'):
                t=e['tool_info']
                tools.append((t['name'],t.get('parameters',{}),str(t.get('output',''))))
    else:
        assert events[0]['model']==model
        final=events[-1]
        assert final['type']=='result' and not final.get('is_error')
        answer=final['result']
        requests={}
        for ev in events:
            if ev.get('type') not in ('assistant','user'):continue
            for item in ev['message']['content']:
                if not isinstance(item,dict): continue
                if item['type']=='tool_use':
                    requests[item['id']]=item['name'],item['input']
                elif item['type']=='tool_result':
                    name,args=requests.pop(item['tool_use_id'])
                    tools.append((name,args,str(item.get('content',''))))
        assert not requests
    usage={k:v for k,v in final.get('usage',{}).items() if isinstance(v,int) and 'thinking' not in k}
    log=[]
    for name,args,out in tools:
        file=args.get('Path',args.get('file_path',''))
        item=dict(tool=name)
        if file:
            target=(root/seat/file).resolve()
            item.update(file=target.relative_to(root/seat).as_posix(),size=target.stat().st_size,sha256=digest(target))
            item.update({k:v for k,v in args.items() if k not in ('Path','file_path')})
            if model.startswith('gemini'):item['returned']=out[:60]
            else:item['returned_chars']=len(out)
        else:
            item.update(fields=list(args),output_chars=len(out))
            if name=='Grep':
                item['query']=args['pattern']
            if name=='Bash' and 'Permission to use Bash has been denied' in out:
                item['denied']=True
        log.append(item)
    source=HERE/(seat+'.txt')
    if source.exists():assert source.read_bytes()==answer.encode()
    else:source.write_bytes(answer.encode())
    parts=split(answer)
    counts={k:len(''.join(v.split())) for k,v in parts.items()}
    record=dict(mode=mode,model=model,effort=effort,reverse=reverse,seconds=meta['seconds'],usage=usage,
                tools=log,chars=counts,sha256=digest(source),prompt_hash=digest(root/(seat+'.prompt')))
    if resume.exists():
        record.update(resumed=True,usage_scope='resume response only')
    (HERE/(seat+'.json')).write_bytes(json.dumps(record,ensure_ascii=False,indent=2).encode())
    print(seat,counts,usage,len(log))
if __name__=='__main__':
    for tag in sys.argv[2]:collect(Path(sys.argv[1]),tag)
