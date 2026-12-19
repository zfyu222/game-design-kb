"""采集只保存答卷和工具访问摘要。没有临时目录时仅核查存档。"""
from run_trial import HERE, SEATS, config, digest, Path, re, sys, json
from hashlib import sha256
from random import SystemRandom

TITLES=['药铺','夜渡','茶棚','山寨']
def text(name):
    return (HERE/name).read_text(encoding='utf8')
def read(name):
    return json.loads(text(name))
def save(name,s):
    path=HERE/name
    if path.exists():
        assert path.read_bytes()==s.encode(),name
    else:
        path.write_bytes(s.encode())
def store(name,obj):
    save(name,json.dumps(obj,ensure_ascii=False,indent=1))

def split(body):
    heads=list(re.finditer(r'(?m)^[#* \t]*(药铺|夜渡|茶棚|山寨)[* \t：:]*\r?$',body))
    assert len(heads)==4,[m[1] for m in heads]
    pos=[m.start() for m in heads]+[len(body)]
    return {m[1]:body[pos[i]:pos[i+1]].strip() for i,m in enumerate(heads)}

def counts(body,rev):
    raw=split(body)
    assert list(raw)==(TITLES[::-1] if rev else TITLES)
    return {topic:len(''.join(s.split())) for topic,s in raw.items()}

def parse(lines,meta):
    calls=[]
    if meta['model'].startswith('deepseek'):
        assert lines[0]['model']==meta['model']
        result=lines[-1]
        assert result['type']=='result' and not result.get('is_error')
        pending={}
        for event in lines:
            for block in event.get('message',{}).get('content',[]) if event.get('type') in ('user','assistant') else []:
                if not isinstance(block,dict):continue
                if block['type']=='tool_use':pending[block['id']]=(block['name'],block['input'])
                if block['type']=='tool_result':
                    name,args=pending.pop(block['tool_use_id'])
                    calls.append((name,args,not block.get('is_error')))
        assert not pending
        return result['result'],calls,result
    assert lines[0]['init']['model']==meta['model']
    result=lines[-1]['result']
    assert result['status']=='SUCCESS'
    for line in lines:
        step=line.get('step_update',{})
        if step.get('step_type')=='tool' and step.get('state') not in ('ACTIVE','PENDING'):
            t=step['tool_info']
            ok=step['state']=='DONE' and 'Command was terminated' not in str(t.get('output',''))
            calls.append((t['name'],t['parameters'],ok))
    return result['response'],calls,result

def snapshot(root):
    return {p.relative_to(root).as_posix():digest(p) for p in sorted(root.rglob('*')) if p.is_file()}

def collect(tmp,k):
    room=tmp/k
    meta=json.loads((tmp/(k+'.meta')).read_text())
    assert meta['code']==0 and meta['prompt']==digest(tmp/(k+'.prompt'))
    lines=[json.loads(s) for s in (tmp/(k+'.jsonl')).read_text(encoding='utf8').splitlines() if s.strip()]
    body,calls,result=parse(lines,meta)
    meta['tools']=[]
    for name,args,ok in calls:
        row={'name':name,'ok':ok}
        path=args.get('file_path',args.get('Path',''))
        if name in ('Read','read_file') and path and ok:
            p=(room/path).resolve()
            row['path']=p.relative_to(room).as_posix()
            row['sha256']=digest(p)
            for key in ('offset','limit','StartLine','EndLine'):
                if key in args:row[key]=args[key]
        meta['tools'].append(row)
    meta['usage']={k:v for k,v in result.get('usage',{}).items() if isinstance(v,int) and 'thinking' not in k}
    meta['lengths']=counts(body,meta['reverse'])
    save(k+'.txt',body)
    meta['response']=digest(HERE/(k+'.txt'))
    store(k+'.json',meta)

def freeze(tmp):
    old,new=snapshot(tmp/'A'),snapshot(tmp/'B')
    diff={k:v for k,v in new.items() if old.get(k)!=v}
    assert set(diff)=={'AGENTS.md','knowledge_base/design/research/wiki/index.md'}|{
        'knowledge_base/design/research/wiki/cases/'+s+'.md' for s in ['jobs','stock','guard','message']}
    for k in SEATS:
        assert snapshot(tmp/k)==(new if config(k)[2] else old),k
    assert not any('evaluations/' in name for name in new)
    store('manifest.json',dict(base=old,extra=diff,inputs={p:digest(HERE/p) for p in ['tasks.txt','protocol.md']}))

def pack():
    idx=[[k,t] for k in SEATS for t in TITLES]
    if not (HERE/'key.json').exists():
        SystemRandom().shuffle(idx)
        store('key.json',idx)
    key=read('key.json')
    assert sorted(idx)==sorted(key)
    return [(i,split(text(k+'.txt'))[t]) for i,(k,t) in enumerate(key,1)]

def check():
    snap=read('manifest.json')
    assert all(digest(HERE/p)==h for p,h in snap['inputs'].items())
    prompts={}
    timeouts=read('timeouts.json')
    for k in SEATS:
        meta=read(k+'.json')
        flash,rev,extra=config(k)
        assert (meta['model'],meta['effort'])==(('deepseek-v4.1-flash','max') if flash else ('gemini-4-hydrogen','medium'))
        assert (meta['reverse'],meta['extra'])==(rev,extra)
        assert meta['prompt']==prompts.setdefault(rev,meta['prompt'])
        assert meta['response']==digest(HERE/(k+'.txt')) and meta['lengths']==counts(text(k+'.txt'),rev)
        files=snap['base']|(snap['extra'] if extra else {})
        if k in timeouts:
            attempt=timeouts[k]
            assert attempt['model']==meta['model'] and not attempt['result']
            assert attempt['prompt']==meta['prompt'] and attempt['timeout_seconds']==meta['prior_timeout_seconds']
            assert all(path in files for path in attempt['reads'])
        else:assert 'prior_timeout_seconds' not in meta
        hits=[t for t in meta['tools'] if 'sha256' in t]
        assert all(t['sha256']==files[t['path']] for t in hits)
        wiki=[Path(t['path']).stem for t in hits if '/wiki/' in t['path']]
        print(k,meta['seconds'],len(hits),wiki,[(t,n) for t,n in meta['lengths'].items() if n>420])
    print('匿名段数',len(pack()))

if __name__=='__main__':
    if len(sys.argv)>1:
        tmp=Path(sys.argv[1]).resolve()
        for k in sys.argv[2] if len(sys.argv)>2 else SEATS:collect(tmp,k)
        if len(sys.argv)>2:sys.exit(0)
        freeze(tmp)
    check()
