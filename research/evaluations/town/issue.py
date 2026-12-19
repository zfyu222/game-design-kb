from desk import base, P

if __name__ == '__main__':
    folder = P.relative_to(base.ROOT).as_posix()
    for tag in 'HBWD':
        command = f'python -B {folder}/desk.py {tag}'
        access = ('本席只按以下委托独立作答，不追加任何项目资料、文件或技能。' if tag in 'HW' else
                  f'本席从 {command} read AGENTS.md 开始，所有资料仅通过此命令自主查阅。把 read AGENTS.md 换为 read 路径或路径#小标题（可多个）、list 路径片段、find 关键词 [路径片段]、route 设计 "原话"、lookup 词 --read。可读策划库与策划技能。')
        spec = f'独立匿名交稿。{access}不列目录、不看别的稿件或任务、不上网、不调用其他模型。不透露身份或资料。不运行额外命令或脚本。只写 {folder}/{tag}.txt，UTF-8。写后执行 {command} done 并照输出写交稿说明。仅报交稿。'
        with (P / (tag+'.task.txt')).open('x', encoding='utf8') as f:
            print(spec, base.read(P/'brief.md'), base.goal(), sep='\n\n', file=f)


