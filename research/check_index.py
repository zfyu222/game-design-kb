"""离线检查策划资料中的相对链接、可达性、术语与章级统计。仅用 Python 标准库。"""
from collections import Counter, defaultdict
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote
import re
import sys

# 直接运行时不在研究资料旁写入 lookup 的缓存文件。
if __name__ == "__main__":
    sys.dont_write_bytecode = True

if __package__:
    from . import lookup, wiki, desk
else:
    import lookup
    import wiki
    import desk

HERE = Path(__file__).resolve().parent
DESIGN = HERE.parent
ROOT = DESIGN.parents[1]
ENTRY = ROOT / "AGENTS.md"
HOSTED = ENTRY.is_file()
BASE = ROOT if HOSTED else DESIGN


def read(path):
    return path.read_text(encoding="utf-8-sig")


class PageFiles(HTMLParser):
    """取排演页的锚点和直接引用的脚本、样式、图片。"""

    def __init__(self):
        super().__init__()
        self.files = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if fields.get("id"):
            self.ids.add(fields["id"])
        src = fields.get("href" if tag == "link" else "src")
        if tag in {"script", "link", "img"} and src and not src.startswith("data:"):
            self.files.append(src)


def check():
    sources = (
        [ENTRY, *DESIGN.rglob("*.md"), *(ROOT / ".agents/skills").glob("cgame-design*/SKILL.md")]
        if HOSTED
        else sorted(DESIGN.rglob("*.md"))
    )
    documents = {p: read(p) for p in sources}
    issues = wiki.check(DESIGN)
    if not desk.verify():
        issues.append("阅览室数据过期。请运行 python -B research/desk.py build")
    links = 0
    edges = defaultdict(set)

    def verify(passed, page, note):
        if not passed:
            issues.append(f"{page.relative_to(BASE)}　{note}")

    if HOSTED:
        for suffix, task in (("", "设计"), ("-review", "评审"), ("-research", "研究")):
            skill = ROOT / ".agents/skills" / ("cgame-design" + suffix) / "SKILL.md"
            body = documents.get(skill, "")
            commands = re.findall(r"`[^`\n]*?research/((?:desk|route)\.py [^`\n]*)`", body)
            verify(len(commands) == 1 and commands[0].startswith("desk.py ask ") and
                   f"--task {task}" in commands[0] and "--cases" in body,
                   skill, f"请检查统一的 desk.py ask 入口与任务类型 {task}")

    # Markdown 片段对应中文标题，HTML 片段对应元素 ID。
    pages = {}
    def html_page(path):
        if path not in pages:
            parser = PageFiles()
            parser.feed(read(path))
            parser.close()
            pages[path] = parser
        return pages[path]

    for page, body in documents.items():
        for link in re.findall(r"\]\(([^()\s]+)\)", body):
            if re.match(r"^[a-zA-Z][\w+.-]*:", link):
                continue
            links += 1
            name, _, anchor = unquote(link).partition("#")
            target = (page.parent / name).resolve() if name else page
            if not HOSTED and not target.is_relative_to(DESIGN):
                continue
            edges[page].add(target)
            if not target.is_file():
                verify(False, page, f"找不到 {link}")
            elif anchor and target.suffix.lower() == ".html":
                verify(anchor in html_page(target).ids, page, f"找不到页面锚点 {link}")
            elif anchor:
                text = documents[target] if target in documents else read(target)
                match = re.search(r"^#{1,6} +" + re.escape(anchor) + r" *$", text, re.M)
                verify(match, page, f"找不到标题 {link}")
    reached, todo = set(), ([ENTRY] if HOSTED else [DESIGN / "README.md", DESIGN / "charter.md"])
    while todo:
        current = todo.pop()
        if current not in reached:
            reached.add(current)
            todo.extend(edges[current])
    for path in set(documents) - reached:
        verify(False, path, "从项目入口无法到达")

    glossary = DESIGN / "common/glossary.md"
    ids = re.findall(r"\[\x60([a-z_]+)\x60\]", documents[glossary])
    duplicated = [k for k, v in Counter(ids).items() if v > 1]
    verify(ids and not duplicated, glossary, f"术语表为空或 ID 重复 {duplicated}")
    indexed = list(lookup.entries())
    verify([r[1] for r in indexed] == ids, glossary, "有术语无法按需查找")
    for title, key, ref, _ in indexed:
        try:
            for label in [key, *title.split(" · ")]:
                result = lookup.lookup([label])
                verify(result.startswith(key + "　"), glossary, f"{label} 没有首选 {key}")
            location, excerpt = lookup.section(ref)
            verify(bool(excerpt.strip()), glossary, f"{key} 空段 {location}")
        except (OSError, ValueError) as error:
            verify(False, glossary, f"{key} {error}")
    for word, expected in {
        "正反馈循环": "positive_feedback_loop", "玩家自主权": "player_agency",
        "信任": "character_relationships", "托付": "character_relationships",
        "角色塑造": "character_transformation", "续写": "relationship_handoff",
        "长期记忆": "relationship_handoff", "好感": "social_facts_database",
        "离队": "companion_reactivity", "character web": "character_web",
        "专长": "character_build", "检定": "skill_check", "失败代价": "skill_check",
        "重掷": "retry", "试错": "retry", "队友代劳": "party_assist",
        "重抽": "retry", "骰子": "skill_check", "加点": "stat_threshold",
        "技能点": "stat_threshold", "检定门槛": "stat_threshold", "反复读档": "reload_save",
        "save scum": "reload_save", "临界值": "break_even", "打平": "break_even",
        "fail forward": "failing_forward", "运气": "input_randomness",
        "连败": "hot_hand", "随机种子": "rng_state",
    }.items():
        verify(lookup.lookup([word]).startswith(expected + "　"), glossary, f"短词 {word} 未找到 {expected}")
    choices = lookup.lookup(["关系"], expand=True)
    verify("支配关系" in choices and "人物关系" in choices and ".md" not in choices,
           glossary, "关系有两种含义，不应只展开其中一种")
    gates = lookup.lookup(["门槛"], expand=True)
    verify("数值门槛" in gates and "参与门槛与无障碍" in gates and ".md" not in gates,
           glossary, "数值门槛与参与门槛需分别定位")
    turning = lookup.lookup(["临界值", "打平"], expand=True)
    verify(turning.count("## 怎样核对会让人改选的数字") == 1 and "## 怎样改得更省" not in turning,
           glossary, "指向同一临界值段落的两次查询应只展开一次")
    key = "relationship_handoff#留给下一位编剧的几句话"
    part = lookup.lookup([key, key], expand=True)
    verify(part.count("## 留给下一位编剧的几句话") == 1 and "## 哪一段过去值得保留" not in part,
           glossary, "按小标题展开越界、漏读或重复")
    for path in (DESIGN / "common/principles").glob("*.md"):
        concept = re.search(r"L1 [^·\n]+ · \x60([a-z_]+)\x60", documents[path])
        verify(concept and concept[1] in ids, path, "原理 ID 未进入术语表")
        for p in (glossary, DESIGN / "common/core.md"):
            verify(path in edges[p], p, f"缺少 {path.name} 的入口")

    # 公开专题的 ID 应直达声明该 ID 的主条目，即使另一个文件也存在。
    for path in (DESIGN / "common/topics").rglob("*.md"):
        concept = re.search(r"L[234] [^·\n]+ · \x60([a-z_]+)\x60", documents[path])
        if concept:
            ref = path.relative_to(glossary.parent).as_posix()
            verify(f"[`{concept[1]}`]({ref})" in documents[glossary], path, "专题 ID 或术语表入口不对应")

    for path in DESIGN.rglob("*.html"):
        refs = html_page(path)
        verify(path in reached, path, "排演页缺少入口")
        for ref in refs.files:
            if not re.match(r"^(?:[a-zA-Z][\w+.-]*:|//)", ref):
                filename = unquote(re.split(r"[?#]", ref)[0])
                verify((path.parent / filename).is_file(), path, f"找不到页面文件 {ref}")

    index = HERE / "chapters/README.md"
    counts = Counter()
    books = [p for p in index.parent.glob("*.md") if p != index]
    paired = 0
    for path in books:
        text = documents[path]
        rows = [s.split("|")[1:-1] for s in text.splitlines() if re.match(r"^\| \d+ \|", s)]
        prompts = re.findall(r"^(\d+)\. ", text, re.M)
        expected = list(range(1, len(rows) + 1))
        verify(rows and [int(r[0]) for r in rows] == list(map(int, prompts)) == expected,
               path, "章号与逐章待核问题不对应")
        stats = Counter()
        for row in rows:
            note = row[-1].strip()
            status = note.partition(" ")[0]
            verify(status in ("目录", "节选", "已读", "已复核"), path, f"第{row[0]}章阅读状态异常")
            verify(("](" in note) == (status != "目录"), path, f"第{row[0]}章状态与依据链接不符")
            translated = len(row) == 6
            verify(len(row) in (5, 6) and all(x.strip() for x in row)
                   and translated == ("中文对照 · " in text), path, f"第{row[0]}章定位列不齐")
            paired += translated
            stats[status] += 1
        counts.update(stats)
        reviewed = stats["已复核"]
        order = [len(rows), stats["已读"] + reviewed, reviewed, stats["节选"], stats["目录"]]
        verify(f"共 {len(rows)} 章，{summary(stats)}" in text, path, "本书统计与逐行记录不一致")
        verify(f"({path.name}) | " + " | ".join(map(str, order)) + " |" in documents[index],
               index, f"请更新 {path.name} 的小计")

    total = sum(counts.values())
    for page in (index, HERE / "README.md"):
        info = documents[page]
        verify(summary(counts) in info and f"{len(books)} 部" in info and f"{total} 个编号章" in info
               and f"{paired} 章另有中文" in info, page, "请核对书数、阅读总数及中文定位数")
    print(f"{len(documents)} 份入口或条目，{links} 条相对链接，{len(ids)} 个术语 ID")
    print(f"{len(books)} 部书，{total} 章，中文对照 {paired} 章。{summary(counts)}。")
    if issues:
        print("\n".join(issues), file=sys.stderr)
        return 1
    print("策划知识库结构检查通过。")
    return 0


def summary(stats):
    read_all = stats["已读"] + stats["已复核"]
    return (f'通读 {read_all} 章（含已复核 {stats["已复核"]} 章），'
            f'仅节选 {stats["节选"]} 章，仅目录 {stats["目录"]} 章')


if __name__ == "__main__":
    sys.exit(check())
