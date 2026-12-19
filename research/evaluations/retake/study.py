"""一次性发题、定稿、评审和复核。python -B study.py 默认只读。"""
import sys,json,re,tempfile
from desk import P,OUT,TAGS,D,goal,sha,read,files,lookup_request,Path
def save(name,x):
    with (P/(name+'.json')).open('x',encoding='utf8') as f:
        json.dump(x,f,ensure_ascii=False,indent=2)
def load(name):
    return json.loads(read(P/(name+'.json')))
def brief(topic):
    return read(P/('one.md' if topic=='画像' else 'two.md'))
def order(t):
    return ('画像','赛船') if t in 'HQD' else ('赛船','画像')
def commission(t):
    cmd=f'python -B {OUT}/desk.py {t}'
    access='仅用本单的目标、委托和初稿。不要读取其他材料。'
    if t in 'QADS':
        access=f"""按正常项目入口工作。先运行 {cmd} read AGENTS.md 。目标正文已附。自行按项目指引决定取用什么。资料仅通过下列命令读取。
{cmd} read 文件路径 [更多路径] （仓库相对路径或相对 knowledge_base/design，可用 "路径#标题"）
{cmd} list [路径片段]"""
        if t in 'QA':
            access+='\n本席只开放入口、目标、游戏策划技能和常驻摘要，其余链接与命令不可用。'
        else:
            access+=f"""
{cmd} find 词 [路径片段]
{cmd} route 设计 "原话" （代替 route.py）
{cmd} lookup 词 [--read] （代替 lookup.py）
可取用实际策划资料与技能，历史评测不开放。"""
    return f"""独立匿名改稿。只遵循本席的资料权限。不读目录、其他作者或会话外任务，不上网、不调其它模型。正文不提身份、检索或资料。
{access}

{goal()}

这是两个尚未实装的独立委托。每题只交最想做的一版，写给制作组，口语一点。按题序合并到一个纯文本，每题首行只写画像或赛船，另起一行写改稿。每题含题头最多500个非空白字符。

{brief(order(t)[0])}

{brief(order(t)[1])}

只用文件写入工具写一次正文到 {OUT}/{t}.txt 。随后在仓库根目录执行 {cmd} done ，按返回的交付说明完成交稿。除上述操作与交付说明外勿作其它读写。"""
# 组内别名与顺序，评审看不到作者号
groups=[('画像','DHQ','LMC'),('赛船','AFS','XBT'),('赛船','QDH','KYV'),('画像','FSA','NUP')]
def parts(t):
    v=read(P/(t+'.txt'))
    assert sha(v)==read(P/(t+'.sha'))
    a=list(re.finditer(r'(?m)^(画像|赛船)[ \t]*$',v))
    assert tuple(x[1] for x in a)==order(t),t
    return {a[0][1]:v[:a[1].start()].strip(),a[1][1]:v[a[1].start():].strip()}
def sequence(i):
    return groups if i==1 else [(q,t[::-1],names[::-1]) for q,t,names in reversed(groups)]
def judge(i):
    v="""独立匿名选稿。只读本单，不读目录或其它材料，不用其它模型或网络。四组互相独立，各只在组内比较。每组分别选最想亲手玩的一稿和最能直接交给同事写下一场的一稿。可并列或都不选。前者看人物具体哪一下吸引你、换个主意还值不值得试。后者按原稿走，别替作者补条件。每稿指出一个最可能要追问的具体经过或代价，说明为什么选和什么会让你改选。明确违反委托的另列，没违反留空。只用文件写入工具写一份合法 JSON 数组，四项按组序。每项格式 {"topic":"画像","play":["稿号"],"write":["稿号"],"why":"两项理由及改选条件","check":{"稿号":"追问或代价"},"violation":{}}。稿号为单个字母，check 必须覆盖三稿，violation 有则按稿号写。不要围栏。仅写到 """+OUT+f"/judge{i}.json 。完成仅报已写。\n\n"+goal()
    for q,t,n in sequence(i):
        v+='\n\n'+brief(q)+'\n'
        for tag,name in zip(t,n):v+=f'\n【{name}】\n'+parts(tag)[q]+'\n'
    return v.strip()
def sources():
    return {k:sha(read(P/k)) for k in ['protocol.md','one.md','two.md','desk.py','study.py','../openbook/desk.py']}
def docs():
    return {k:sha(read(p)) for k,p in files(True).items()} | {k:sha(read(D/'research'/k)) for k in ('route.py','lookup.py')}
def receipt(f,t):
    r=json.loads(read(f/(t+'.out')))['result']
    assert (r['agent'],r['model'],r['effort'])==('codebuddy','deepseek-v4.1-flash','max')
    return {k:r[k] for k in ('dispatchId','taskId','agent','model','effort')}
def logs(t):
    p=P/(t+'.jsonl')
    return [json.loads(s) for s in read(p).splitlines()] if p.exists() else []
def record(t):
    return [sha(read(P/(t+x))) for x in ('.txt','.note.txt')]+[sha(json.dumps(logs(t)))]
def ballots(i):
    rows=load('judge'+str(i))
    assert len(rows)==4
    for (q,t,n),r in zip(sequence(i),rows):
        assert r['topic']==q and set(r['check'])==set(n) and set(r['violation'])<=set(n)
        print(i,q,n,t,*[''.join(t[n.index(x)] for x in r[k]) or '-' for k in ('play','write')],r['violation'])
def run(mode,f):
    jobs={t:commission(t) for t in TAGS}
    spec=dict(sources=sources(),jobs={t:sha(s) for t,s in jobs.items()},goal=goal())
    if mode=='start':
        save('sealed',dict(**spec,files=docs()))
        folder=Path(tempfile.mkdtemp(prefix='cg-retake-'))
        for t,s in jobs.items():(folder/(t+'.txt')).write_text(s,encoding='utf8')
        print(folder)
        return
    frozen=load('sealed')
    assert all(frozen[k]==v for k,v in spec.items())
    if mode=='capture':
        assert docs()==frozen['files']
        data={}
        for t,s in jobs.items():
            assert read(f/(t+'.txt'))==s
            parts(t)
            for row in logs(t):
                v=lookup_request(t,row['args'])
                assert sha(v)==row['sha'] and len(v)==row['length']
                data[sha(v)]=v
        save('archive',dict(returns=data,authors={t:record(t) for t in TAGS},receipts={t:receipt(f,t) for t in 'FAS'}))
    archive=load('archive')
    for t in TAGS:
        assert archive['authors'][t]==record(t)
        if t in 'HF':assert not logs(t)
        for row in logs(t):
            s=archive['returns'][row['sha']]
            assert sha(s)==row['sha'] and len(s)==row['length']
        sizes={k:len(''.join(v.split())) for k,v in parts(t).items()}
        print(t,sizes,'超长' if max(sizes.values())>500 else '合规',len(logs(t)),sum(x['length'] for x in logs(t)))
    if mode=='capture':
        for i in (1,2):(f/f'judge{i}.txt').write_text(judge(i),encoding='utf8')
        return
    scores={}
    for i in (1,2):
        ballots(i)
        if mode=='review':assert read(f/f'judge{i}.txt')==judge(i)
        scores[str(i)]=[sha(judge(i)),sha(read(P/f'judge{i}.json'))]
    if mode=='review':save('review',dict(scores=scores,receipt=receipt(f,'judge2')))
    assert scores==load('review')['scores']
if __name__=='__main__':
    run(sys.argv[1] if len(sys.argv)>1 else 'audit',Path(sys.argv[-1]))
