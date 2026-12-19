"""在独立目录重建同一环境，只读原稿复核。"""
from capture import *
from run_trial import prepare, subprocess, shutil, time, ThreadPoolExecutor

PAIR={'J':'D','K':'D','L':'G','M':'G'}
def run(pair):
    root,k=pair
    src=PAIR[k]
    extra=k in 'KL'
    rev=src=='G'
    # 借用同版本作者目录的准备函数
    template={('D',False):'C',('D',True):'D',('G',False):'H',('G',True):'G'}[src,extra]
    prompt=prepare(root,template)
    folder=root/template
    assert digest(root/(template+'.prompt'))==read(src+'.json')['prompt']
    target=('经验索引，自己选一篇经验读完' if extra else '公共知识目录，自己选一篇公共条目读完')
    q=prompt.replace('其他资料自己决定查不查、查什么、何时停。','这次复核先打开'+target+'，再自行决定还需看什么。')
    q+='\n\n以下是你上一轮的四份初稿，请逐一复核并重新交付四份完整终稿。正确处保留，发现错误或遗漏就直接修正，不附复核过程。\n\n'+text(src+'.txt')
    (root/(k+'.prompt')).write_bytes(q.encode())
    cmd=[shutil.which('agy'),'-p',q,'--print-timeout','900s','--model','gemini-4-hydrogen',
         '--effort','medium','--output-format','stream-json']
    start=time.monotonic()
    with (root/(k+'.jsonl')).open('xb') as out,(root/(k+'.err')).open('xb') as err:
        subprocess.run(cmd,cwd=folder,stdout=out,stderr=err,stdin=subprocess.DEVNULL,timeout=960,check=True)
    lines=[json.loads(s) for s in (root/(k+'.jsonl')).read_text(encoding='utf8').splitlines() if s.strip()]
    meta=dict(src=src,extra=extra,model='gemini-4-hydrogen',effort='medium',seconds=round(time.monotonic()-start,1),
              original=digest(HERE/(src+'.txt')),prompt=digest(root/(k+'.prompt')))
    body,calls,result=parse(lines,meta)
    meta['files']=[(folder/args['Path']).resolve().relative_to(folder).as_posix()
                   for name,args,ok in calls if name=='read_file' and ok]
    save(k+'.txt',body)
    meta['lengths']=counts(body,rev)
    meta['response']=digest(HERE/(k+'.txt'))
    store(k+'.json',meta)
    print(k,'OK',flush=True)

def mix():
    items=[[k,t] for k in PAIR for t in TITLES]
    if not (HERE/'second.key.json').exists():
        SystemRandom().shuffle(items)
        store('second.key.json',items)
    keys=read('second.key.json')
    assert sorted(items)==sorted(keys)
    return [(i,split(text(k+'.txt'))[t]) for i,(k,t) in enumerate(keys,1)]

if __name__=='__main__':
    if sys.argv[1:2]==['run']:
        with ThreadPoolExecutor(2) as pool:
            list(pool.map(run,[(Path(sys.argv[2]).resolve(),k) for k in PAIR]))
    for k,src in PAIR.items():
        meta=read(k+'.json')
        assert (meta['src'],meta['extra'])==(src,k in 'KL')
        assert (meta['model'],meta['effort'])==('gemini-4-hydrogen','medium')
        assert any('/wiki/cases/' in f for f in meta['files'])==meta['extra']
        assert any('/common/' in f and not f.endswith(('common/README.md','common/core.md')) for f in meta['files'])
        assert meta['original']==digest(HERE/(src+'.txt')) and meta['response']==digest(HERE/(k+'.txt'))
        assert meta['lengths']==counts(text(k+'.txt'),src=='G')
        print(k,src,meta['seconds'],len(meta['files']),max(meta['lengths'].values()),[f for f in meta['files'] if '/wiki/' in f])
    print('匿名段数',len(mix()))
