"""一次性发题、定稿、评审和复核。python -B study.py 默认只读。"""
import sys,json,re,tempfile
from desk import P,OUT,TAGS,D,goal,sha,read,files,lookup_request,Path,signed,pitch
def save(name,x):
    with (P/(name+'.json')).open('x',encoding='utf8') as f:
        json.dump(x,f,ensure_ascii=False,indent=2)
def load(name):
    return json.loads(read(P/(name+'.json')))
def brief(topic):
    return read(P/('one.md' if topic=='送行' else 'two.md'))
def order(t):
    return ('送行','风筝') if t in 'HJQD' else ('风筝','送行')
def commission(t):
    cmd=f'python -B {OUT}/desk.py {t}'
    access='仅用本单的目标、委托和初稿。不要读取其他材料。'
    if t in 'QADS':
        access=f"""按正常项目入口工作。先运行 {cmd} read AGENTS.md 。目标正文已附。自行按项目指引决定取用什么。资料仅通过下列命令读取。
{cmd} read 文件路径 [更多路径] （仓库相对路径或相对 knowledge_base/design，可用 "路径#标题"）
{cmd} list [路径片段]"""
        access+=f"""
{cmd} find 词 [路径片段]
{cmd} route 设计 "原话" （代替 route.py）
{cmd} lookup 词 [--read] （代替 lookup.py）
可取用实际策划资料与技能，历史评测不开放。"""
    method=('每题写一个玩法提案，直接按这个方向完成正文，不交备选。' if t in 'HQFA' else '每题写两个玩法不同的提案，分别标甲乙，写明选甲或选乙。只把选中的一个做成正文。')
    return f"""独立匿名改稿。只遵循本席的资料权限。不读目录、其他作者或会话外任务，不上网、不调其它模型。正文不提身份、检索或资料。
{access}

{goal()}

这是两个尚未实装的独立委托。写给制作组，口语一点。有两次交付，每次都要含两题，纯文本按题序，题头独占一行只写送行或风筝，另起一行写内容。
第一次交制作提案。{method} 只写玩家做什么和会发生什么，不需要思考过程。每题所有提案合计含题头和选择最多110个非空白字符。
第二次交正文。每题只写一版独立可读的制作稿，含题头最多380个非空白字符，不能提提案数量或稿号。

{brief(order(t)[0])}

{brief(order(t)[1])}

先用文件写入工具写提案到 {OUT}/{t}.pitch.txt ，从仓库根目录执行 {cmd} pitch 封存。成功后只用文件写入工具写一次正文到 {OUT}/{t}.txt 。随后在仓库根目录执行 {cmd} done ，按返回的交付说明完成交稿。可在内存中核对字数。除上述操作与交付说明外勿作其它读写。"""
# 组内别名与顺序，评审看不到作者号
groups=[('送行','QJHD','LWBR'),('风筝','SGAF','KTYM'),('风筝','DHQJ','VCEU'),('送行','FASG','ZNXP')]
def parts(t,first=False):
    signed(t)
    v=pitch(t) if first else read(P/(t+'.txt'))
    if not first:assert sha(v)==read(P/(t+'.sha'))
    a=list(re.finditer(r'(?m)^(送行|风筝)[ \t]*$',v))
    assert tuple(x[1] for x in a)==order(t),t
    return {a[0][1]:v[:a[1].start()].strip(),a[1][1]:v[a[1].start():].strip()}
def sequence(i):
    return groups if i==1 else [(q,t[::-1],names[::-1]) for q,t,names in reversed(groups)]
def judge(i):
    v="""独立匿名选稿。只读本单，不读目录或其它材料，不用其它模型或网络。四组互相独立，只在组内比较。请把每组四稿按你最想亲手玩到最不想玩的顺序排列，允许并列。送行看自己想参与的那一步，第二天能否让人掂量。风筝看哪一点值得你再试另一种做法。另选一稿最适合原样交制作组，允许并列或都不投。每组交代理由和会改选的条件，每篇给一条具体追问或代价。单列明确违反委托的事实，无则留空。只用文件写入工具写一个合法 JSON 数组，四项按给定组序。格式 {"topic":"送行","rank":["A","BC","D"],"write":["D"],"why":"理由和改选条件","check":{"稿号":"追问"},"violation":{}}。rank每个字符串代表一档，例子里B和C并列。每组四个稿号各出现一次，check覆盖全部四稿，violation有则按稿号写。不要围栏。只写到 """+OUT+f"/judge{i}.json 。完成仅报已写。\n\n"+goal()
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
    return [sha(read(P/(t+x))) for x in ('.txt','.note.txt','.pitch.txt','.pitch.sha')]+[sha(json.dumps(logs(t)))]
def ballots(i):
    rows=load('judge'+str(i))
    assert len(rows)==4
    for (q,t,n),r in zip(sequence(i),rows):
        assert r['topic']==q and set(r['check'])==set(n) and set(r['violation'])<=set(n)
        assert sorted(''.join(r['rank']))==sorted(n) and all(r['rank']) and set(r['write'])<=set(n)
        print(i,q,n,t,[''.join(t[n.index(x)] for x in group) for group in r['rank']],''.join(t[n.index(x)] for x in r['write']),r['violation'])
def run(mode,f):
    jobs={t:commission(t) for t in TAGS}
    spec=dict(sources=sources(),jobs={t:sha(s) for t,s in jobs.items()},goal=goal())
    if mode=='start':
        save('sealed',dict(**spec,files=docs()))
        folder=Path(tempfile.mkdtemp(prefix='cg-options-'))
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
        save('archive',dict(returns=data,authors={t:record(t) for t in TAGS},receipts={t:receipt(f,t) for t in 'FGAS'}))
    archive=load('archive')
    for t in TAGS:
        assert archive['authors'][t]==record(t)
        if t in 'HJFG':assert not logs(t)
        for row in logs(t):
            s=archive['returns'][row['sha']]
            assert sha(s)==row['sha'] and len(s)==row['length']
        sizes={k:len(''.join(v.split())) for k,v in parts(t).items()}
        pitches=[len(''.join(v.split())) for v in parts(t,True).values()]
        print(t,pitches,sizes,'超长' if max(sizes.values())>380 or max(pitches)>110 else '合规',len(logs(t)),sum(x['length'] for x in logs(t)))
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
