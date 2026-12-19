from audit import P,base,original,ALIASES
folder=P.relative_to(base.ROOT).as_posix()
for name, pairs in [('north',['松竹','梅兰']),('south',['兰梅','竹松'])]:
    pre=f"""独立盲评。只看本任务单，禁止读其他资料、文件、目录或技能，不使用模型、脚本解题或网络。只写 UTF-8 的 {folder}/{name}.txt。最后仅报交稿。
请按文末给出的顺序阅读，两份一组，按下面的委托分别选更想亲手玩、联系更自然、交制作前更少要补规则的稿，可以平或都不选。每稿给一条具体编号经过，说清之前哪一步使别处能多做或少做什么，再举一处最担心的反例或需核实的地方。留意谁知道什么、物件去向、先后、能否中途离开、天亮时会怎样，不能给作者没写到的事加分。用自然中文，按匿名代号写，每组约450字。不用自己数字数。"""
    sections=[pre,base.read(P/'brief.md'),base.goal()]
    for pair in pairs:
        sections.append('这一组比较'+pair[0]+'与'+pair[1])
        sections.extend('【'+c+'】\n'+original(ALIASES[c]) for c in pair)
    with (P/(name+'.task.txt')).open('x',encoding='utf8') as f:
        print(*sections,sep='\n\n',file=f)
