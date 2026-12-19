"""只发匿名正文，执行事前规定的操作。"""
import sys
from study import P,Path,parts,brief,read,sha,save,load
names=dict(zip('JAHSDGQF','云月沙松竹水山雪'))
def job(i):
    topic=['送行','风筝'][i-1]
    condition=('每稿照三条路线分别接写站台。第一条跳过店铺，第二条在店里选第一种做法，第三条选另一种。若再有选择取第一个。说清站台上谁先做什么，玩家还能决定什么。' if i==1 else
    '每稿从初始画面走两次。各点三下，先左、左、右。重开再左、左、中。每下点初始身份那只，动作平稳后点下一次，如果玩法只在运动中响应，取它明确给的时机并注明。写关键可见变化及两次最后有何不同。')
    text="""请担任制作接手者。只按本单，不读其它材料、不用网络和其它模型。各稿独立，严格照正文做，勿替作者补规则。"""+condition+"""每稿按单字编号先标「能走」或「要问」，有不清楚处写第一句影响执行的追问，尽量写到能确定的地方。纯演出细节或明确交给玩家的选择不算缺漏。每稿约140字，不投票、不比较、不写文件。只在最终回复返回八条。\n"""+brief(topic)
    for t,name in names.items():
        text+=f'\n\n【{name}】\n'+parts(t)[topic]
    return text
if __name__=='__main__':
    info={str(i):sha(job(i)) for i in (1,2)}
    if len(sys.argv)>1:
        save('handoff',info)
        for i in (1,2):
            (Path(sys.argv[1])/f'take{i}.txt').write_text(job(i),encoding='utf8')
    else:
        assert info==load('handoff')
        print('两份接手任务单核对通过')
