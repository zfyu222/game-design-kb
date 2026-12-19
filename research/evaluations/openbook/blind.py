"""只提供题目、目标、匿名正文和一致的选稿问题。"""
import sys,re,json
sys.dont_write_bytecode=True
from desk import P,read,goal,OUT,sha
def parts(t):
    v=read(P/(t+'.txt'))
    assert sha(v)==read(P/(t+'.sha'))
    title=list(re.finditer(r'(?m)^(排戏|路上)[ \t]*$',v))
    assert [x[1] for x in title]==(['排戏','路上'] if t in 'HQD' else ['路上','排戏']),t
    return {title[0][1]:v[:title[1].start()].strip(),title[1][1]:v[title[1].start():].strip()}
groups=[('排戏','DQH'),('路上','FSA'),('路上','QHD'),('排戏','ASF')]
def judge(no):
    g=groups if no==1 else [(topic,tags[1:]+tags[:1]) for topic,tags in reversed(groups)]
    v="""独立匿名选稿。只用本单，不得使用其它模型、网络、目录或其它资料。下面四组都是独立任务，各组作品用稿号标记。只在组内比较。请从游戏策划的角度看每组哪篇最值得投半天先做，允许并列或都不投。每稿四项各打 0、1、2 分。0 缺失或相反，1 有提及但说服力弱，2 有具体操作或可见反应支持。
1 新意。拿掉人名和修辞，能否说出区别于常规对话选项或自动跟随的事。
2 人物。同伴能否按自己的处境主动做事，玩家能否看懂。
3 选择。另一种动机能否换一种做法，在见主顾或过浅水时带来差异。
4 想继续。是否有具体一步让你想亲手试、换种办法重玩。
另列违反题面硬约束处，没有就留空。每组说明为什么选它，哪些情况会改选。给具体动作，不猜作者或分组。只写一份合法 JSON 数组，四项依照下方组序。每项格式 {"topic":"排戏","scores":{"稿号":"四位012数字串"},"pick":["稿号"],"why":"理由和改选条件","risks":{"稿号":"违反的明确条件"}}，scores 覆盖组内三篇，risks 无则空对象。稿号用单个字母。不要用 Markdown 围栏。只用文件写入工具写到 """+OUT+f"/judge{no}.json 。完成后仅报已写。\n\n"+goal()
    for topic,ts in g:
        v+='\n\n'+read(P/('one.md' if topic=='排戏' else 'two.md'))+'\n'
        for t in ts:v+='\n【'+t+'】\n'+parts(t)[topic]+'\n'
    return v
if __name__=='__main__':
    folder=P.__class__(sys.argv[1])
    for i in (1,2):
        (folder/f'judge{i}.txt').write_text(judge(i),encoding='utf8')
