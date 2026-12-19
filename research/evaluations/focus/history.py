"""按题和检查点还原上轮的两份评审，不把两张票当两次试验。"""
import sys, json
from pathlib import Path
from collections import defaultdict

ROOT=Path(__file__).resolve().parent.parent/'impact'
def read(name):
    return (ROOT/name).read_text(encoding='utf-8-sig')

def compare():
    counts=defaultdict(list)
    for tags,flag in [('KRNF','True'),('SJHL','False')]:
        key=json.loads(read(tags+'.key.json'))
        def scores(panel):
            return {int(i):[a,b] for i,a,b,*_ in (line.split('|') for line in read(panel+flag+'.tsv').splitlines() if line)}
        east,west=scores('east'),scores('west')
        for i,(title,a,b) in enumerate(key,1):
            k=int(json.loads(read(a+'.json'))['mode']!='open')
            for j in range(5):
                votes=[(m[x][j],m[1-x][j]) for m,x in [(east[i],k),(west[i],1-k)]]
                # 两位均给分才算达成；分别列出两位均判一方有、另一方无的情况
                op,cl=zip(*votes)
                counts[title,j+1].append((op==('1','1'),cl==('1','1'),votes==[('1','0')]*2,votes==[('0','1')]*2))
    for key,rows in sorted(counts.items()):
        assert len(rows)==4
        print(*key,*map(sum,zip(*rows)))

if __name__=='__main__':
    compare()
