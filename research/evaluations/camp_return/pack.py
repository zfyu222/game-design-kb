"""生成一次性委托。只给委托和实际项目原件，分开保留匿名评审任务单。"""
from desk import *
facts=['knowledge_base/design/forest_whistle.md','game/areas/camp/camp.gd','game/ui/camp_hud.tscn','tests/camp_test.gd']
def put(name,v):
    with (P/name).open('x',encoding='utf8') as f:f.write(v+'\n')
out=P.relative_to(ROOT).as_posix()
if __name__=='__main__':
    packet=read(P/'brief.md')+'\n\n'+goal()+'\n\n现行项目原件，若与本次新需求有差异，按新需求提改稿。\n'+ '\n'.join(n+'\n'+read(ROOT/n) for n in facts)
    put('base.txt',packet)
    for t in 'KRMT':
        cmd=f'python -B {out}/desk.py {t} '
        access='本席闭卷。只使用本单材料，不另读项目、技能、知识库或其他文件。'
        if t in 'RT':
            access=f'本席按 CGame 实际工作入口，自行用 {cmd}read AGENTS.md 开始。所有项目材料查询仅限此命令。把 read AGENTS.md 换成 read 文件路径或文件路径#小标题（可多个）、list 路径片段、find 关键词 [路径片段]、route 设计 "原话"、lookup 词 --read。可读策划库与策划技能，已附的项目事实无需重复索取。按需决定读什么。'
        put(t+'.task.txt',f'独立匿名交稿。{access} 不列目录、不看别人的稿子或其他任务，不上网不找其他模型。只写文件，勿改游戏。正文不得透露分组、身份或资料。用 UTF-8。先写 {out}/{t}.txt，再执行 {cmd}done 并按输出写交稿说明。仅报交稿。\n'+packet)
