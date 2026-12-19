"""逐组从两份评语的结论提取选择，确认匿名号属于本组。"""
from collections import Counter
import re
from pack import P, groups
from desk import base
def votes(name,pattern):
    choices = {}
    for block in re.split(r'(?m)^第([一二三四])组\s*$',base.read(P/name))[2::2]:
        m = re.search(pattern, block, re.M)
        assert m, block
        for index,_,_,aliases in groups:
            if m[1] in aliases:
                assert m[2] in aliases and index not in choices
                choices[index]=m.groups()
    assert len(choices)==4
    return choices
one=votes('reader1.txt',r'^最想玩(.)，.*?最好交(.)，')
two=votes('reader-1.txt',r'^本组：最想玩【(.)】.*?交制作【(.)】')
order=['不追加','旧库','新版']
for j,kind in enumerate(['想玩','交制作']):
    total=Counter()
    for i,title,tags,aliases in groups:
        a,b=one[i][j],two[i][j]
        for name in (a,b):
            tag=tags[aliases.index(name)]
            total[order[('HBP' if tag in 'HBP' else 'WND').index(tag)]]+=1
        print(i,title,a,b,'一致' if a==b else '分歧')
    print(kind,[(name,total[name]) for name in order])
