"""检查交稿、匿名化和资料日志。发卷仅一次，复核时无需调用外部模型。"""
from pack import *
tags=dict(zip('KRMT','BXFN'))
pairs=['XB','FN']
def check(t):
    v=read(P/(t+'.txt'))
    n=len(''.join(v.split()))
    assert sha(v)==read(P/(t+'.sha'))
    read(P/(t+'.note.txt'))
    def rows(ext):
        file=P/(t+ext)
        return [json.loads(s) for s in read(file).splitlines()] if file.exists() else []
    requests=rows('.jsonl')
    returned=iter(rows('.returns.jsonl'))
    for row in requests:
        if row['args'][0] and t in 'KM':raise AssertionError('闭卷额外请求')
        if t in 'RT':
            args,res=next(returned)
            assert args==row['args'] and sha(res)==row['sha'] and len(res)==row['length']
    assert next(returned,None) is None
    print(t,n,'合规' if n<=650 else '超长',len(requests),sum(i['length'] for i in requests))
    return v
def form(i,work):
    order=pairs if i==1 else [s[::-1] for s in reversed(pairs)]
    text=f"""本单为用户授权的独立盲评。你是接手程序与测试，只看本单。不得读其他文件、目录、技能、网络或调用模型。只写 {out}/judge{i}.txt。按顺序逐组比较，给出你更愿交程序的稿和自己更想亲手玩的稿，允许平手，说明关键理由和反例。再逐稿核对五项，用明确、需问、冲突三种描述逐项简记，用字母指代。指出必须请策划决定的最小问题，具体走一遍有问题的操作。仅样式和可由程序直接决定的细节不用算。别替正文补关键规则。完成后只报交稿。\n"""+read(P/'base.txt')+'\n\n检查项\n'+read(P/'protocol.md').split('把补后答案')[-1].split('给初稿加分。')[-1].split('若两对')[0].strip()
    for pair in order:
        text+='\n\n一组对照 '+pair+'\n'+'\n'.join(n+' 稿\n'+work[n] for n in pair)
    return text
if __name__=='__main__':
    work={tags[t]:check(t) for t in tags}
    for i in [1,2]:
        name=f'judge{i}.task.txt'
        if '--issue' in sys.argv:put(name,form(i,work))
        else:assert read(P/name)==form(i,work).strip()
    print('初稿、查询记录与两份盲评任务单一致')
    if '--issue' not in sys.argv:
        for n in ['judge1','judge2',*tags]:
            v=read(P/(n+('.fix.txt' if n in tags else '.txt')))
            print(n,'补充' if n in tags else '评审',len(''.join(v.split())))
