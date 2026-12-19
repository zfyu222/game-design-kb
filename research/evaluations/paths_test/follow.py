"""小范围验证。只在传入 run 和新临时目录时调用模型。"""
from audit import *
from trial import subprocess,shutil,ThreadPoolExecutor
TAGS2='QRST'
def run(pair):
    tmp,k=pair
    from trial import copy_library
    root=tmp/k
    root.mkdir()
    base=copy_library(root,False)
    core=base/'common/core.md'
    link='人物能说这句话吗？先想他怎么知道的，再看[人物先走或没传到时怎么演](topics/agency/patterns.md#人能不能照这个剧本演完)。'
    core.write_bytes(core.read_text(encoding='utf8').replace('## L1',link+'\n\n## L1').encode())
    page=base/'common/topics/agency/patterns.md'
    example=text('sample.md').strip()
    if k in 'QT':example+='\n\n'+text('change.md').strip()
    page.write_bytes(page.read_text(encoding='utf8').replace('## 还能不能达成目标',example+'\n\n## 还能不能达成目标').encode())
    brief,*tasks=text('fresh.txt').strip().split('\n\n')
    prompt='独立作答，禁止访问其他任务、外部资料、网络、历史、记忆或模型，不写文件，最终回复只交正文。按项目惯例，先自行打开 knowledge_base/design/common/core.md，再自己决定查什么、何时停。只允许在本目录查阅公共策划库。允许只读检索，如链接缺失可跳过。\n\n'+'\n\n'.join([brief]+(tasks[::-1] if k in 'ST' else tasks))
    (tmp/(k+'.prompt')).write_bytes(prompt.encode())
    cmd=[shutil.which('agy'),'-p',prompt,'--print-timeout','900s','--model','gemini-4-hydrogen','--effort','medium','--output-format','stream-json']
    with (tmp/(k+'.jsonl')).open('xb') as out,(tmp/(k+'.err')).open('xb') as err:
        subprocess.run(cmd,cwd=root,stdout=out,stderr=err,stdin=subprocess.DEVNULL,timeout=960,check=True)
    stream=[json.loads(s) for s in (tmp/(k+'.jsonl')).read_text(encoding='utf8').splitlines() if s.strip()]
    assert stream[0]['init']['model']=='gemini-4-hydrogen' and stream[-1]['result']['status']=='SUCCESS'
    save(k+'.txt',stream[-1]['result']['response'])
    reads=[]
    for r in stream:
        s=r.get('step_update',{})
        if s.get('step_type')!='tool' or s['state'] in ('ACTIVE','PENDING'):continue
        t=s['tool_info']
        row={'tool':t['name'],'state':s['state']}
        if t['name']=='read_file' and s['state']=='DONE':
            a=t['parameters']
            p=(root/a['Path']).resolve()
            excerpt='\n'.join(p.read_text(encoding='utf-8-sig').splitlines()[a.get('StartLine',1)-1:a.get('EndLine')])
            row.update(path=p.relative_to(base).as_posix(),sha256=digest(p),example='教练悄悄换了首发' in excerpt,added='没递给店主' in excerpt)
        reads.append(row)
    store(k+'.json',dict(prompt=digest(tmp/(k+'.prompt')),response=digest(HERE/(k+'.txt')),reads=reads))
    print(k,'OK',flush=True)
def bundle():
    items=[]
    for k in TAGS2:
        assert read(k+'.json')['response']==digest(HERE/(k+'.txt'))
        a,b,c=re.split(r'(?m)^[#* \t]*(?:乐队|救援)[* \t：:]*\r?$',text(k+'.txt'))
        assert not a.strip()
        titles=['乐队','救援'] if k in 'QR' else ['救援','乐队']
        items.extend((k,t,t+'\n'+s.strip()) for t,s in zip(titles,[b,c]))
    for k,h in ['QR','ST']:assert read(k+'.json')['prompt']==read(h+'.json')['prompt']
    if not (HERE/'shuffle.json').exists():
        order=list(range(8))
        random.SystemRandom().shuffle(order)
        store('shuffle.json',order)
    order=read('shuffle.json')
    assert sorted(order)==list(range(len(items)))
    return [items[i] for i in order]
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='run':
        with ThreadPoolExecutor(4) as pool:list(pool.map(run,[(Path(sys.argv[2]),k) for k in TAGS2]))
    for i,(k,t,body) in enumerate(bundle(),1):
        if not (HERE/'mini.tsv').exists():print(i,body)
        else:
            num,bits,why=text('mini.tsv').splitlines()[i-1].split('|')
            assert int(num)==i and len(bits)==5 and set(bits)<=set('01') and why
            print(i,k,t,len(''.join(body.split())),bits.count('1'),any(r.get('added') for r in read(k+'.json')['reads']))
