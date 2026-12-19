"""本目录运行。默认只做本地核对。采集模式传 collect 和临时目录。"""
from trial import config, HERE, seats, digest, Path, sys, json
import re,random
TITLES=['镖局','修琴','渡船']
TAGS='ABCDEFGHIJKL'
def text(name):
    return (HERE/name).read_text(encoding='utf8')
def save(name,value):
    data=value.encode('utf8')
    path=HERE/name
    if path.exists():assert path.read_bytes()==data,name
    else:path.write_bytes(data)
def store(name,obj):
    save(name,json.dumps(obj,ensure_ascii=False,indent=2))
def read(name):
    return json.loads(text(name))
def prior():
    import score
    counts={}
    for direction in ['north','south']:
        rows={}
        for pack in score.PANELS:
            rows.update(score.marks(pack,direction,json.loads(score.read(pack+'.key.json'))))
        assert len(rows)==48
        for (_,title),(bits,_) in rows.items():
            hits=counts.setdefault(title,[0]*5)
            for i,b in enumerate(bits):hits[i]+=int(b=='0')
    for title,hits in counts.items():print(title,hits,sum(hits))
    print('上轮合计失分',sum(map(sum,counts.values())))
def parts(body):
    heads=list(re.finditer(r'(?m)^[#* \t]*(镖局|修琴|渡船)[* \t：:]*\r?$',body))
    assert len(heads)==3, [h[1] for h in heads]
    pos=[h.start() for h in heads]+[len(body)]
    return {h[1]:body[pos[i]:pos[i+1]].strip() for i,h in enumerate(heads)}
def lengths(k,body):
    a=parts(body)
    assert list(a)==(TITLES[::-1] if config(k)[1] else TITLES)
    return {t:len(''.join(s.split())) for t,s in a.items()}
def collect(tmp,k):
    info=json.loads((tmp/(k+'.meta')).read_text())
    assert info['code']==0,k
    stream=[json.loads(s) for s in (tmp/(k+'.jsonl')).read_text(encoding='utf8').splitlines() if s.strip()]
    log=[]
    if config(k)[0]=='F':
        assert stream[0]['model']==info['model']
        last=stream[-1]
        assert last['type']=='result' and not last.get('is_error')
        body=last['result']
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
        assert stream[0]['init']['model']==info['model']
        last=stream[-1]['result']
        assert last['status']=='SUCCESS'
        body=last['response']
        for item in stream:
            step=item.get('step_update',{})
            if step.get('step_type')=='tool' and step.get('state') not in ('ACTIVE','PENDING'):
                t=step['tool_info']
                output=str(t.get('output',''))
                ok=step['state']=='DONE' and 'Command was terminated' not in output
                if t['name']=='run_command':ok=ok and 'Command exited with code 0' in output
                log.append((t['name'],t['parameters'],ok,output))
    info['tools']=[]
    for name,args,ok,out in log:
        row={'tool':name,'ok':ok}
        path=args.get('file_path',args.get('Path',''))
        if path:
            target=(tmp/k/path).resolve()
            row['path']=target.relative_to(tmp/k).as_posix()
            if target.is_file() and ok:
                row['sha256']=digest(target)
                if name=='read_file':
                    lines=target.read_text(encoding='utf-8-sig').splitlines()
                    out='\n'.join(lines[args.get('StartLine',1)-1:args.get('EndLine',len(lines))])
            for key in ('offset','limit','StartLine','EndLine'):
                if key in args:row[key]=args[key]
        row['example']='教练悄悄换了首发' in out and '名单已经贴出' in out and ok
        info['tools'].append(row)
    info['prompt']=digest(tmp/(k+'.prompt'))
    info['lengths']=lengths(k,body)
    save(k+'.txt',body)
    info['response']=digest(HERE/(k+'.txt'))
    store(k+'.json',info)
def pack():
    idx=[[k,t] for t in TITLES for k in TAGS]
    if not (HERE/'key.json').exists():
        random.SystemRandom().shuffle(idx)
        store('key.json',idx)
    key=read('key.json')
    assert sorted(key)==sorted(idx)
    return [(i,parts(text(k+'.txt'))[t]) for i,(k,t) in enumerate(key,1)]
if __name__=='__main__':
    prior()
    if sys.argv[1:2]==['collect']:
        tmp=Path(sys.argv[2]).resolve()
        for k in sys.argv[3] if len(sys.argv)>3 else TAGS: collect(tmp,k)
    if all((HERE/(k+'.json')).exists() for k in TAGS):
        for group in seats:
            prompts=set()
            for k in group:
                r=read(k+'.json')
                assert r['condition']==config(k)[2] and r['reverse']==config(k)[1]
                assert digest(HERE/(k+'.txt'))==r['response'] and lengths(k,text(k+'.txt'))==r['lengths']
                if r['condition']!='c':prompts.add(r['prompt'])
                else:assert not r['tools']
                print(k,len(r['tools']),sum(t['example'] for t in r['tools']),max(r['lengths'].values()))
            assert len(prompts)==1
        print('匿名稿数量',len(pack()))
