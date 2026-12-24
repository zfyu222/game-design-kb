"""按小节找资料。只用标准库，不调用模型或网络。

为什么另写一份：desk.find 以整门课为单位，返回整页，命中的常常只是故事里的同一个词。
这里以小节为单位，把四样东西一起比：小节标题、术语表里指向它的条目、正文，
以及 asks.tsv 里“策划平时会怎么问”。正文多用武馆、面馆讲道理，
工作里的问法和它对不上字，asks.tsv 就是补这道缝的。

asks.tsv 每行一节：位置、策划会怎么问、换个游戏怎么问、玩家或老板怎么说、检索词。
新增小节时补一行。改标题时同步改位置。check_index.py 会查位置是否还在。
"""
from collections import Counter, defaultdict
from functools import lru_cache
from math import log
from pathlib import Path
import re
import sys
sys.dont_write_bytecode = True
if __package__:
    from . import lookup
else:
    import lookup

HERE = Path(__file__).resolve().parent
PUBLIC = HERE.parent / "common"
ASKS = HERE / "asks.tsv"
# 导航、目录和术语表不是答案。
SKIP = {"README.md", "glossary.md", "learn.md", "guide.md", "core.md"}

# 每样东西的分量。日常问法和检索词最接近提问人的说法，正文最容易误中。
FIELDS = {"标题": 1.5, "术语": 1.5, "检索词": 3.0, "问法": 2.0, "正文": 0.5}
SATURATE, LENGTH, SINGLE = 1.2, 0.4, 0.25

# 单字里的虚词，不参与比较。
EMPTY = set("的了是我你他她它们就都也还又很不没有吗呢吧啊么这那个一要想说在到和跟把给被让会能可以怎什为该哪些多少几")
# 只说明是哪类游戏、谁在说话，不说明要解决什么。留一点分量，免得题材相同就排到前面。
GENRE = re.compile(
    "解谜|三消|消除|塔防|肉鸽|roguelike|休闲|手游|网游|端游|页游|战棋|派对|竞速|赛车|篮球|足球|体育|侦探|推理|恐怖|农场|种田|餐厅|餐馆|"
    "钓鱼|拼图|卡牌|放置|模拟|经营|动作|射击|吃鸡|格斗|策略|回合制|开放世界|剧情|独立|单机|主机|音乐|节奏|平台|跳跃|沙盒|建造|生存|"
    "宠物|武侠|仙侠|科幻|像素|二次元|老板|制作人|运营|程序|美术|同事|策划|玩家|游戏|我们|他们|大家|有人|觉得|现在|结果|时候|"
    "应该|怎么|什么|为什么|是不是|要不要|有没有|能不能|该不该|还是|或者|但是|可是|不过|如果|所以|因为|一个|这个|那个|哪个|哪些|多少")
GENRE_WEIGHT = 0.3


def _tokens(text):
    out = []
    for run in re.findall(r"[a-z][a-z0-9_]+|[一-龥]+", text.lower()):
        if run.isascii():
            out.append(run)
        else:
            out += [c for c in run if c not in EMPTY]
            out += [run[i:i + 2] for i in range(len(run) - 1)]
    return out


def _clean(text):
    return re.sub(r"\[([^\]]*)\]\([^)]+\)", r"\1", text).replace("**", "").replace("`", "")


def sections():
    """逐节给出（位置，页名，小节名，正文）。太短的只是过渡，不收。"""
    for path in sorted(PUBLIC.rglob("*.md")):
        if path.name in SKIP:
            continue
        page, name, body, out = path.stem, "", [], []
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            if line.startswith("# "):
                page = line[2:].strip()
                continue
            head = re.match(r"^#{2,4} +(.+?)\s*$", line)
            if head:
                out.append((name, body))
                name, body = head[1], []
            elif not line.startswith("["):
                body.append(_clean(line))
        out.append((name, body))
        file = path.relative_to(PUBLIC).as_posix()
        for name, body in out:
            text = "\n".join(body).strip()
            if len(text) >= 40:
                yield file + ("#" + name if name else ""), page, name or page, text


def asks():
    rows = {}
    for line in ASKS.read_text(encoding="utf-8-sig").splitlines()[1:]:
        ref, *cells = line.split("\t")
        rows[ref] = cells
    return rows


@lru_cache(maxsize=1)
def _index():
    terms = defaultdict(str)
    for title, _, ref, hint in lookup.entries():
        terms[ref] += f" {title} {hint}"
    spoken = asks()
    docs, seen = [], Counter()
    for ref, page, name, text in sections():
        cells = spoken.get(ref, ["", "", "", ""])
        fields = {"标题": Counter(_tokens(name)), "术语": Counter(_tokens(terms.get(ref, ""))),
                  "检索词": Counter(_tokens(cells[3])), "问法": Counter(_tokens(" ".join(cells[:3]))),
                  "正文": Counter(_tokens(text))}
        docs.append((ref, page, name, text, fields, {k: sum(v.values()) for k, v in fields.items()}))
        seen.update(set().union(*fields.values()))
    mean = {k: sum(d[5][k] for d in docs) / len(docs) or 1 for k in FIELDS}
    return docs, seen, mean


def _query(text):
    weight = {}
    plain = GENRE.sub(lambda m: "\0" * len(m[0]), text.lower())
    for part, factor in ((plain, 1.0), (text.lower(), GENRE_WEIGHT)):
        for token in _tokens(part):
            weight[token] = max(weight.get(token, 0), factor * (SINGLE if len(token) == 1 else 1))
    return weight


def score(text):
    docs, seen, mean = _index()
    query = _query(text)
    result = {}
    for ref, _, _, _, fields, length in docs:
        total = 0
        for token, factor in query.items():
            if token not in seen:
                continue
            hit = sum(w * fields[k][token] / (1 - LENGTH + LENGTH * length[k] / mean[k])
                      for k, w in FIELDS.items() if fields[k][token])
            if hit:
                rare = log(1 + (len(docs) - seen[token] + 0.5) / (seen[token] + 0.5))
                total += factor * rare * hit / (SATURATE + hit)
        if total:
            result[ref] = total
    return result


def lead(ref):
    """这一节的第一句结论，给结果列表用。"""
    docs, _, _ = _index()
    text = next((d[3] for d in docs if d[0] == ref), "")
    rows = [s for s in text.splitlines() if s.strip() and not s.startswith("|")]
    return next((s for s in rows if re.match(r"^(核心|先|别)", s)), rows[0] if rows else "")


def trim(ref):
    return ref.strip().replace("\\", "/").removeprefix("common/")


def title(ref):
    docs, _, _ = _index()
    return next((d[2] for d in docs if d[0] == ref), ref)


def read(ref):
    """这一节的原文。位置写错时说清楚，不猜。"""
    try:
        return lookup.section(trim(ref))[1]
    except (OSError, ValueError):
        return "找不到这个位置。请照抄 ask 给出的 common/ 路径和小节名。"


def weak(text, rules=()):
    """最高分偏低，多半是库里没有专门的小节。

    14 分是看着两批句子定的：41 句不相干的请求最高 13.7，32 句真问题里有 8 句低于它。
    术语规则认出来的不算：那是有人专门为这种问法指过路的。只用来提醒，不拦结果。
    """
    return not rules and max(score(text).values(), default=0) < WEAK


def search(text, limit=3, boost=(), per_page=1):
    """boost 是术语规则命中的位置。规则命中只加分，不直接占名额。"""
    ranked = score(text)
    if not ranked:
        return []
    top = max(ranked.values())
    for n, ref in enumerate(boost):
        if "#" not in ref:
            # 规则只指到整页时，加给这一页里最像的一节，免得页首引子占掉名额。
            ref = max((r for r in ranked if r.partition("#")[0] == ref), key=ranked.get, default=ref)
        if ref in ranked:
            ranked[ref] += top * BOOST / (n + 1)
    pages, out = Counter(), []
    for ref, value in sorted(ranked.items(), key=lambda r: (-r[1], r[0])):
        file = ref.partition("#")[0]
        if pages[file] >= per_page:
            continue
        pages[file] += 1
        out.append((ref, value))
        if len(out) == limit:
            break
    return out


# 规则命中的加分，按首位得分的比例算。0.8 是在四组问题上都不退步的取值。
BOOST = 0.8
WEAK = 14

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for ref, value in search(" ".join(sys.argv[1:]), 5):
        print(f"{value:5.1f}  common/{ref}\n       {lead(ref)[:90]}")
