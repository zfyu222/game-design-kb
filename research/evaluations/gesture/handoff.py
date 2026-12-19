"""原稿封存后生成相同的三条接写任务，第二位反向阅读。"""
import sys
from study import P,Path,parts,brief,read,sha,save,load
names=dict(zip('AFDQSH','春夏秋冬风雨'))
def job(i):
    text="""独立担任接手写澡堂的编剧，只用本单，不看目录、其它材料、模型或网络。以下六稿互相独立。请逐稿照正文接到澡堂，固定三次经历。甲没去面馆。乙见了阿常没点歌。丙点了歌。乙丙若有多个做法，选稿中按顺序第一个符合的做法，写明你取的选项。若原文不支持指定经历，写明。不要替作者改戏。每条先写「能写」或「要问」，再写开场谁做什么、玩家在澡堂还能决定什么。原文未定到无法开工，就写第一句要问的话。明确留给玩家的选项不算缺条件。每条约60字。只用最终回复返回六组，每组以单字稿号开头，不比较、不投票、不写文件。"""+'\n\n'+brief('点歌')
    order=list(names)
    for t in (order if i==1 else order[::-1]):
        text+=f'\n\n【{names[t]}】\n'+parts(t)['点歌']
    return text
if __name__=='__main__':
    info={str(i):sha(job(i)) for i in (1,2)}
    if len(sys.argv)>1:
        save('handoff',info)
        for i in (1,2):
            (Path(sys.argv[1])/f'take{i}.txt').write_text(job(i),encoding='utf8')
    else:
        assert info==load('handoff')
        print('核对两份接写任务单通过')
