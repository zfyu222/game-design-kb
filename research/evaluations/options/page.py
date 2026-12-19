"""沿用排戏读稿页的版式。离线选择，刷新清空。"""
from study import P,json,read,brief,logs,parts,load,groups
def render():
    rows=[]
    for j in (0,3,2,1):
        q,tags,names=groups[j]
        votes=[]
        for i in (1,2):
            ballots=load(f'judge{i}')
            votes.append(next(v for v in ballots if set(v['check'])==set(names)))
        rows.append(dict(name=q+(' · 一' if j%2==0 else ' · 二'),brief=brief(q).split('\n',1)[1].strip(),
            model='Codex medium' if 'H' in tags else 'DeepSeek Flash max',votes=votes,
            drafts=[dict(name=name,tag=t,body=parts(t)[q].split('\n',1)[1].strip(),
              mode=('自查' if t in 'QADS' else '无库')+(' · 双提案' if t in 'JDGS' else ' · 单提案'),pitch=parts(t,True)[q].split('\n',1)[1].strip(),
              note=read(P/(t+'.note.txt')),log=[' '.join(r['args'])+'　'+str(r['length'])+' 字符' for r in logs(t)])
              for t,name in zip(tags,names)]))
    css=read(P.parent/'openbook/page.template').split('<style>')[1].split('</style>')[0]
    return read(P/'page.template').replace('/*STYLE*/',css).replace('/*DATA*/',json.dumps(rows,ensure_ascii=False).replace('</','<\\/'))
if __name__=='__main__':
    (P/'read.html').write_text(render()+'\n',encoding='utf8')
