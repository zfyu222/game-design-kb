"""原目录情境和另写的查找问题分开统计。"""
from pathlib import Path
from statistics import median
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from desk import data,read,HERE,find,summary,search_text,verify,locate
import lookup
import csv

def automatic(q):
    return [ref.partition('#')[0] for _,ref,_,_ in locate(q,3,'设计')]

def archived():
    # 更早的跨领域问题。正确页可以在课程之外，不能剔除这类问题。
    files={key:ref.partition('#')[0] for _,key,ref,_ in lookup.entries()}
    scores=[[],[],[]]
    for row in csv.DictReader(read(HERE/'v1/queries.tsv').splitlines(),delimiter='\t'):
        q=row['口语问题']
        wanted={files[k] for k in row['可用入口'].split()}
        candidates=[[ref for ref,_ in search_text.search(q)], [ref for _,ref,_ in find(q,3)],automatic(q)]
        for group,refs in zip(scores,candidates):
            group.append(next((i for i,ref in enumerate(refs,1) if ref in wanted),0))
    for label,group in zip(['旧正文','按课','先术语'],scores):
        assert len(group)==16
        print(label,'历史口语问题按具体文件',group,'首项、前三',group.count(1),sum(bool(i) for i in group),
              '找到正确页前的其他候选数，未命中按三条计',sum(i-1 if i else 3 for i in group))

def test(name,questions):
    rows,pages=data()
    old=[]
    new=[]
    full=[]
    brief=[]
    auto=[]
    skipped=[0,0,0]
    for n,q in questions:
        expected=rows[int(n)-1]
        files=set(expected['pages'])
        before=search_text.search(q)
        after=find(q,3)
        auto.append(next((i for i,r in enumerate(automatic(q),1) if r in files),0))
        old.append(next((i for i,(r,s) in enumerate(before,1) if r in files),0))
        new.append(next((i for i,(r,_,_) in enumerate(after,1) if r['n']==n),0))
        for j,(rank,count) in enumerate(zip((old[-1],new[-1],auto[-1]),(len(before),len(after),len(automatic(q))))):
            skipped[j]+=rank-1 if rank else count
        print(n,old[-1],new[-1],auto[-1],[r['n'] for r,_,_ in after])
        if new[-1]==1:
            full.append(len(pages[after[0][1]]))
            brief.append(len(summary(q,1)))
    print(name,len(old),'原首项、前三',old.count(1),sum(bool(i) for i in old),
          '新首项、前三',new.count(1),sum(bool(i) for i in new),
          '先术语首项、前三',auto.count(1),sum(bool(i) for i in auto),
          '找到或停止前的其他候选数',skipped,
          '首项正确时原文件与单条提示字符中位数',median(full),median(brief))
if __name__=='__main__':
    for task in ('设计','评审','研究'):
        for _,key,ref,_ in lookup.entries():
            first=next(locate(key,1,task))
            assert first[:2]==(key,ref), (task,key,first)
        assert 'voice.md' in summary('台词读起来很别扭',3,True,task)
        assert 'voice.md' not in summary('台词读起来很别扭',3,False,task)
        assert not list(locate('',3,task))
    print('三种任务的术语 ID 首项、经验开关和空查询通过')
    archived()
    course,pages=data()
    test('旧目录',[(row['n'],row['hint']) for row in course[39:]])
    fresh=[line.split('\t') for line in read(HERE/'reader/probes.tsv').splitlines()]
    test('改写题',fresh)
    assert all(find(str(n))[0][0]['n']==f'{n:02}' for n in range(1,61))
    assert not find('') and not find('xyzzyunlikely')
    assert 'jobs.md' in summary('三种差事',experience=True)
    assert 'jobs.md' not in summary('三种差事')
    assert 'voice.md' in summary('这个台词我完全看不懂，说话一点不像正常人',1,True,'设计').splitlines()[0]
    assert 'threads.md' in summary('优秀的网状叙事策划，究竟是怎样构思出任务之间的联系的？',1,False,'设计')
    assert verify(),'请运行 research/desk.py build'
