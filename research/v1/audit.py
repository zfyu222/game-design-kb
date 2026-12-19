"""检查学习目录与查阅入口。题目公开，检索结果不计入能力评估。"""
from collections import Counter, defaultdict
import csv
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
COMMON = HERE.parents[1] / "common"
sys.path.insert(0, str(HERE.parent))
import lookup
import route
from search_text import search


def read(path):
    return path.read_text(encoding="utf-8-sig")


def courses():
    learn = read(COMMON / "learn.md")
    names = re.findall(r"(\d\d) \[[^\]]+\]\((topics/[^/]+/README.md)\)", learn)
    for folder in ("revisit", "choices", "practice"):
        home = COMMON / "topics" / folder
        for line in read(home / "README.md").splitlines():
            m = re.match(r"^(?:- |\| )(\d\d)(?:\s+| \| )\[[^\]]+\]\(([^)]+\.md)\)",line)
            if m:
                names.append((m[1], "topics/" + folder + "/" + m[2]))
    assert [int(n) for n,p in names] == list(range(1,61)), names
    assert len(set(p for n,p in names)) == 60
    for number,name in names:
        page=COMMON / name
        assert page.is_file(), page
        if int(number) < 20:
            files=[page.parent / f for f in ("model.md","patterns.md","case.md")]
            assert all(p.is_file() for p in files), number
        else:
            files=[page]
        assert any("research/" in read(p) for p in files+[page]), number
    print("编号 01–60 各有一个入口，前 19 组含解释、方法和案例文件，各课或组有研究链接。")


def index():
    records=list(lookup.entries())
    for title,key,ref,_ in records:
        for query in [key,*title.split(" · ")]:
            first=next(route.recommend("设计",query),None)
            assert first and first[0]==key and first[2]==ref and first[3].strip(),(query,first)
    refs=Counter(r[2] for r in records)
    print(f"{len(records)} 个术语的中英文名和 ID 首项正确。{len(refs)} 个页或节定位，"
          f"{sum(n>1 for n in refs.values())} 处共用，{sum(n for r,n in refs.items() if r.startswith('../research/'))} 个词指向研究区。")
    articles=defaultdict(set)
    for page in COMMON.rglob("*.md"):
        for block in read(page).split("\n\n"):
            if len(block)>60 and not block.startswith(("|","[","#","-")):
                articles[re.sub(r"\[([^\]]+)\]\([^)]+\)",r"\1",block)].add(page)
    print("跨文件相同长段落",sum(len(p)>1 for p in articles.values()))
    return {t.split(" · ")[0]:(k,r) for t,k,r,_ in records}


def probes(entries):
    sections=re.findall(r"^\| (\d\d [^|]+?) \|",read(COMMON/"learn.md"),re.M)
    rows=[line for line in read(COMMON/"guide.md").splitlines() if re.match(r"^\| \d\d ",line)]
    with (HERE/"queries.tsv").open(encoding="utf-8-sig") as f:
        cases=list(csv.DictReader(f,delimiter="\t"))
    assert len(sections)==len(rows)==len(cases)==16
    def score(got,wanted):
        if not got: return "空"
        return "对" if set(got).intersection(wanted.split()) else "偏"
    for section,line,case in zip(sections,rows,cases):
        assert line.split("|")[1].strip()==section and section.startswith(case["编号"])
        links=re.findall(r"\[([^\]]+)\]\(([^)]+)\)",line)
        assert len(links)==2,section
        for label,ref in links:
            key,expected=entries[label]
            assert expected==ref and lookup.lookup([label],expand=True).startswith(key+"　"),label
        assert entries[links[0][0]][0] in case["可用入口"].split(),section
    print("16 个领域的 32 个导读链接与术语指向一致。")
    for label,field,target,original in (("口语","口语问题","可用入口","初查口语"),
                                        ("短词","短词","可用入口","初查短词"),
                                        ("线索","含线索的问题","可用入口二","初查线索")):
        history=Counter()
        current=Counter()
        missed=[]
        for case in cases:
            wanted=case[target]
            history[score(case[original].split() if case[original]!="-" else [],wanted)]+=1
            if label=="短词":
                first=lookup.lookup([case[field]]).partition("　")[0]
                got=[first] if first in wanted.split() else []
            else:
                got=[r[0] for r in route.recommend("设计",case[field])]
            grade=score(got,wanted)
            current[grade]+=1
            if grade!="对": missed.append(case["编号"]+"="+(",".join(got) or "空"))
        print(label, "记录",dict(history),"当前",dict(current),"待看"," ".join(missed) or "无")


def examples():
    # 只取两个旧目录的情境列。正文搜索自身排除目录与所有链接。
    ranks=Counter()
    skipped=[]
    for group in ("choices","practice"):
        root=COMMON / "topics" / group
        for line in read(root/"README.md").splitlines():
            if not re.match(r"^\| \d\d ",line):
                continue
            _,num,link,q,_=line.split("|")
            name=re.search(r"\((.+\.md)\)",link)[1]
            expected=(root/name).relative_to(COMMON).as_posix()
            if not list(route.recommend("设计",q.strip())):
                ranks["原话空"]+=1
            hits=search(q.strip())
            assert all((COMMON/r).is_file() and not r.endswith("README.md") and s for r,s in hits)
            pos=next((i for i,(r,_) in enumerate(hits,1) if r==expected),0)
            ranks["题"]+=1
            ranks["首项"]+=int(pos==1)
            ranks["前三"]+=int(pos>0)
            if not pos:
                skipped.append(num.strip())
    assert ranks["题"]==21
    print("第 40–60 课旧情境",dict(ranks),"正文前三未回到原课",",".join(skipped))
    assert not search("   ") and not search("单")
    assert len(search("一间小饭馆，给睡前独玩的人还是给两个室友",1))==1


if __name__=="__main__":
    courses()
    probes(index())
    examples()
