"""route.py 自然语言兜底的评测集与回归用例。

## 背景

`route.py` 的术语表 230 条**全部可达**——只要输入术语全称、英文名或概念 ID。
但策划实际提问用的是自然语言，而 `RULES` 只有 144 条正则，
另外 86 条概念一条规则都没有。查不中时 `recommend()` 返回空，
命令行打印「没有匹配的专题」，等于死路。

第 2 轮 32 个互不通气的作答者**全部退回 `common/guide.md`**，
292 个条目只有 57 个被打开过（19.5%），这是直接后果。

## 评测集

16 条查询取自第 2 轮的 16 个考点（`design-eval/r2a/tasks/`）。
这些是真实出题人写的考点名，不是我为了好看编的。
真值定在**专题目录**一级（`common/topics/<目录>/`），不是具体文件——
路由只要把人带到对的专题就算成功，选哪一篇由人自己定。

另有 8 条「整句问法」，模拟策划真的会怎么问。

## 负例：不相干的请求必须返回空

`NEGATIVE_QUERIES` 全部抄自 `test_route.py` 里现成的「必须为空」断言，
一条没自己编。它们大多是作者故意设的近似陷阱，专治模糊匹配：
「两个窗口互相影响」对「两件事彼此影响」、「六个窗口彼此牵连」对镇上六个人那段。

**命中率和这一组必须一起看。** 只看命中率的话，把门槛压低就能刷分——
代价是给「给商店画一把椅子」也硬塞一条知识，那比返回空更糟。

## 三条没有采纳的改法，记在这里

1. **给二元组加权**（×1.0/×1.5/×2.0 纹丝不动，×3.0 突然跳两格）。
   不动→突跳，是在压某两条查询的阈值，不是真效应；而这 24 条是我自己写的、
   **没有留出集**。不采纳（也就少一个参数）。
   注：这三个数是在旧的「拿 230 条术语自己算 IDF」下量的，那套权重已被取代，
   数值不再对得上，结论（这个方向是过拟合）仍然成立。
2. **加第二道「必须命中一个高权重锚词」的门槛**：只掉召回，一个误报也没多清掉。
3. **换成教科书的 IDF 加权余弦**（查询和条目两边都归一）：负例清干净时只剩 7/24，
   比现在的覆盖率比值差。

## 这个评测集本身的局限

- 24 条查询里的 16 条考点名参与过规则调试（它们就是第 2 轮的考点），
  所以命中率**只说明入口更容易找到**，不说明知识库内容更有用，
  更不说明 AI 的交稿质量会变好。这一条与 `research/*/README.md` 里
  历次检索改动的自我约束一致。
- 真值定在专题目录一级，比定到具体文件宽松。
- 8 条整句问法是我模拟的，不是真实策划的提问记录。
- `FLOOR` 取的是「不新增 test_route 失败」的最低值，等于在这份负例上压阈值。
  换一批负例未必还准。

## 必须正视的一条结果

**整句问法 0/8，在任何门槛下都是 0/8。**
兜底把考点名的命中从 5 条提到 8 条，对「玩家为什么会再来一次」这类
自然语句的提问**一条也没帮上**——而那恰恰是造这个兜底的理由。
字词重合度够不着换一种说法的同义问法；要动这一块，得换检索手段，
不是接着调这个门槛。

用法：python -B test_fallback.py          # 跑评测，打印命中率
     python -B test_fallback.py -v       # 逐条显示
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True

import lookup  # noqa: E402
import route  # noqa: E402

# 第 2 轮的 16 个考点 → 期望落到哪个专题目录
TOPIC_QUERIES = [
    ("氛围与情绪基调", "atmosphere"),
    ("空间与探索", "space"),
    ("发现与线索", "discovery"),
    ("人物关系", "relationships"),
    ("顺序与先后", "order"),
    ("场合与中断", "venue"),
    ("原型与验证", "prototyping"),
    ("角色专长与检定", "expertise"),
    ("工期与取舍", "production"),
    ("核心循环与失败重试", "loops"),
    ("回访理由", "revisit"),
    ("玩家能动性", "agency"),
    ("体验目标排序与指路时机", "experience"),
    ("界面与信息流", "interface"),
    ("试玩设计", "playtest"),
    ("合作设计", "coop"),
]

# 整句问法：策划真的会这么问
SENTENCE_QUERIES = [
    ("玩家为什么会再来一次", "revisit"),
    ("怎么让这一关有气氛", "atmosphere"),
    ("线索撒在哪玩家才找得到", "discovery"),
    ("这个选择会不会只有一个最优解", "choices"),
    ("只剩四周了先做哪个", "production"),
    ("新手和老手的体验差在哪", "practice"),
    ("界面上该显示什么", "interface"),
    ("找几个人试玩才够", "playtest"),
]

ALL = [(q, t, "考点") for q, t in TOPIC_QUERIES] + \
      [(q, t, "整句") for q, t in SENTENCE_QUERIES]

# 不相干的请求，必须返回空。全部抄自 test_route.py 现成的「必须为空」断言。
# 这里再抄一份，是因为 test_route.py 的失败只报第一条，调门槛时看不到全貌。
NEGATIVE_QUERIES = [
    "重命名贴图", "给城镇写三句天气描写", "给商店画一把椅子", "给地上的东西加点文字",
    "先拿画笔再画圆", "先捡树枝再生火", "接任务前看看地图",
    "把任务太平镇的地名改掉", "创意园区美术", "整理任务列表",
    "我想写个有主见的商人", "帮我拿主意选哪个字体", "两边都一样宽", "自己来画张图",
    "隔几天还记得地图怎么走", "记住我的设置", "两个人抬箱子",
    "两个人想让玩家记住路线", "队友提醒玩家记住口令",
    "两个窗口互相影响", "先找谁做界面", "林子看不见了",
    "停下来拍张照", "修复自愿报名的界面", "不改结局字幕颜色",
    "自己选择头像", "换一下项目路线图的配色", "先手写一份策划案",
    "给商店画个写着卖价的招牌", "装备栏图标怎么换", "文档里这几个词太重复了",
    "原型是哪个历史人物", "美术馆几点开门", "游戏里的排班表", "砍掉几棵树",
    "按年龄排序", "调整鼠标速度", "主菜单背景换颜色", "换回窗口模式",
    "给主菜单加一段循环音乐", "等待资源文件加载完毕",
]


def topic_of(ref):
    """把术语表的 ref 还原成「专题名」。ref 相对 common/。

    三种形态都要认，否则评测对路由不公平：
    - `topics/<目录>/<文件>.md` → 目录名
    - `principles/<名>.md`      → 文件名（例如 `principles/agency.md` 就是 agency，
                                  它正是「玩家能动性」该去的地方）
    - 裸 `<文件>.md`            → 文件名
    """
    p = Path(ref.partition("#")[0])
    parts = p.parts
    if len(parts) >= 2 and parts[0] == "topics":
        return parts[1]
    return p.stem


def run(task="设计", limit=3, verbose=False):
    entries = list(lookup.entries())
    refs = {k: ref for _, k, ref, _ in entries}
    ok = empty = 0
    rows = []
    for q, want, kind in ALL:
        hits = list(route.recommend(task, q, limit=limit))
        got = [topic_of(refs.get(h[0], "")) for h in hits]
        hit = want in got
        ok += hit
        empty += not hits
        rows.append((kind, q, want, got, hit, bool(hits)))
    if verbose:
        print(f"{'类型':<5}{'查询':<24}{'期望':<14}{'命中':<4} 实际返回的专题")
        for kind, q, want, got, hit, nonempty in rows:
            mark = "✓" if hit else ("·" if nonempty else "空")
            print(f"{kind:<5}{q:<24}{want:<14}{mark:<4} "
                  f"{', '.join(x or '-' for x in got) or '（没有匹配的专题）'}")
        print()
    n = len(ALL)
    print(f"前 {limit} 项命中率：{ok}/{n} = {ok / n:.3f}　"
          f"（其中返回空结果的：{empty}/{n}）")
    nt = len(TOPIC_QUERIES)
    okt = sum(1 for k, _, _, _, h, _ in rows if k == "考点" and h)
    print(f"  考点查询 {okt}/{nt}　整句查询 {ok - okt}/{len(SENTENCE_QUERIES)}")
    return ok, n, empty


def test_exact_still_works():
    """回归：230 条术语全称 / 英文名 / ID 必须仍然精确可达，兜底不许抢走首项。"""
    entries = list(lookup.entries())
    bad = []
    for title, k, _, _ in entries:
        names = [t.strip() for t in title.split(" · ")] + [k]
        if not any((h := list(route.recommend("设计", nm, limit=3))) and h[0][0] == k
                   for nm in names):
            bad.append((title, k))
    print(f"精确可达回归：{len(entries) - len(bad)}/{len(entries)} 条仍可达")
    for t, k in bad:
        print(f"  [退步] {t}　{k}")
    return bad


def test_precision(task="设计", limit=3, verbose=False):
    """回归：不相干的请求必须返回空。和命中率一起看，缺一不可。"""
    leak = []
    for q in NEGATIVE_QUERIES:
        hits = list(route.recommend(task, q, limit=limit))
        if hits:
            leak.append((q, [h[0] for h in hits]))
    n = len(NEGATIVE_QUERIES)
    print(f"不相干请求返回空：{n - len(leak)}/{n}")
    for q, keys in leak:
        print(f"  [误报] {q}　→　{', '.join(keys)}")
    return leak


if __name__ == "__main__":
    v = "-v" in sys.argv
    sys.stdout.reconfigure(encoding="utf-8")
    print("== 自然语言查询评测 ==")
    run(verbose=v)
    print()
    print("== 精确性回归（不相干请求必须返回空）==")
    leak = test_precision(verbose=v)
    print()
    print("== 精确可达回归 ==")
    bad = test_exact_still_works()
    sys.exit(1 if (bad or leak) else 0)
