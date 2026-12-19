import sys,json
sys.dont_write_bytecode=True
from audit import P,read,parts,logs,ballots
def render():
    data=[]
    votes=[ballots(i) for i in (1,2)]
    for n,(topic,tags) in enumerate([('排戏','DHQ'),('排戏','AFS'),('路上','QDH'),('路上','SFA')]):
        title={}
        for t in tags:
            title[t]=dict(body=parts(t)[topic].split('\n',1)[1].strip(),kind='仅委托' if t in 'HF' else '入口' if t in 'QA' else '自主查库',
              note=read(P/(t+'.note.txt')),log=[' '.join(x['args'])+'　返回 '+str(x['length'])+' 字符' for x in logs(t)])
        data.append(dict(tags=tags,title=title,name=topic+' · '+('一' if n%2==0 else '二'),
            brief=read(P/('one.md' if topic=='排戏' else 'two.md')).split('\n',1)[1].strip(),
            votes=[v[topic,tuple(sorted(tags))] for v in votes]))
    return read(P/'page.template').replace('/*DATA*/',json.dumps(data,ensure_ascii=False).replace('</','<\\/'))
if __name__=='__main__':
    (P/'read.html').write_text(render()+'\n',encoding='utf8')
