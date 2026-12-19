# 通俗改写后，Hydrogen 能否从知识库获得稳定加成

2026-12-18 · [事前约定](plan.md) · [委托题面](tasks.tsv) · [盲评原稿包](blind_packet.md) · [盲评打分](scores.tsv) · [随机映射](key.json) · [知识库作用复盘](../use.md) · [上轮双模型对照](../hybrid_models/README.md)

**结论分为清晰的两层：**
1. **放任自主查库（`kb_auto`）仍无稳定加成**：`kb_auto` 对纯闭卷 `closed` 仅以 `22 / 32` 对 `20 / 32`（`3 胜 4 平 1 负`，硬错误各 1 篇）略占优，未过事前约定的“至少 5 题胜出”门槛；原因依然是强模型在 **6/8 题里直接“跳过”查库**。
2. **要求必查一次后（`kb_forced`）出现稳定正向加成**：在同一 8 道新 CRPG 委托下，`kb_forced` 取得 **`28 / 32`（硬错误 1 篇）**，相对 `closed`（`20 / 32`）和 `kb_auto`（`22 / 32`）均呈 **`5 胜 3 平 0 负`**（零退步、未增硬错误），**跨过事前设定的至少 5 题胜出门槛**。

| 组别（均仅测 `gemini-4-hydrogen` `medium`） | 总分（满分 32） | 硬错误篇数 | 查询 / 跳过 / 开页 | 均字数 | 总耗时 | 相对 `closed` |
| --- | ---: | ---: | --- | ---: | ---: | --- |
| `closed`（纯闭卷） | 20 | 1 | — | 642 | 176.4s | — |
| `kb_auto`（常驻摘要 + 自主查库） | 22 | 1 | 2 / 6 / 2 | 630 | 296.8s | 3 胜 4 平 1 负 |
| `kb_forced`（常驻摘要 + 必查一次） | **28** | 1 | 8 / 0 / 7 | 638 | 365.8s | **5 胜 3 平 0 负** |

注：本轮改用全新高难度 8 题以避开旧 8 题 `28/32` 闭卷天花板；`kb_auto` 与 `kb_forced` 均额外提供[策划常驻摘要](../../../common/core.md)及 `desk.py ask --cases`，开页读取上限由 4000 字放宽至 6500 字，因此不与上轮旧题分数直接纵向相加比较。

## 逐题盲评结果

24 份稿件按题随机打乱为 `A`–`C`，盲评全部完成并写入 [scores.tsv](scores.tsv) 后揭盲复算。

| 委托 | `closed` | `kb_auto` | `kb_forced` | 硬错 (`cl`/`au`/`fo`) | `kb_auto` 查阅与开页 | `kb_forced` 查阅与开页 | 实际差异说明 |
| --- | ---: | ---: | ---: | --- | --- | --- | --- |
| 税册 | 3 | 4 | 4 | 0/0/0 | [consequences.md](../../../common/principles/consequences.md) | [consequences.md](../../../common/principles/consequences.md) | **读后显效**：两开卷组均主动查库且读到信息隔离墙（摘要同步命中「还可以不做吗」），均补出“只打听 vs 当场答应举报”解耦；闭卷漏该解耦。 |
| 借船 | 4 | 4 | 4 | 0/0/0 | 跳过 | [receipt.md](../../wiki/cases/receipt.md) | 三组均满分；`kb_forced` 命中并打开改口收药 Wiki 案例，补入结案锁与“仅按郎中收条/回信/坦白判知情”。 |
| 重甲 | 4 | 4 | 4 | 0/0/0 | 跳过 | 查未开（选 `0`） | 三组均独立算对第 8 帧作废与第 9 帧过期并给生效 2→3 帧单改法；`kb_forced` 首条命中 [guard.md](../../wiki/cases/guard.md) 与战斗时机后选 0 直接作答。 |
| 镖车扩容 | 4 | 3 | 4 | 0/0/0 | 跳过 | [trade/case.md](../../../common/topics/trade/case.md) | `kb_auto` 跳过查库后漏掉跨本钱/薪资边界对照（自然波动跌 1 分）；`kb_forced` 读 [trade/case.md](../../../common/topics/trade/case.md) 后明确算出“本钱下限 29 两、≤28 两调至 4 两内”。 |
| 双门机关 | 1 | 1 | 2 | 0/0/0 | 跳过 | [playtest/case.md](../../../common/topics/playtest/case.md) | `closed` 与 `kb_auto` 均只测 25 秒通关者（幸存者偏差）；`kb_forced` 读 [playtest/case.md](../../../common/topics/playtest/case.md) 后唯独给出“12 新手随机 6+6、无论过没过全进无提示换位二房”。但因单轮限开 1 页，未打开同在候选里的 [discovery/patterns.md](../../../common/topics/discovery/patterns.md) 与 [playtest/patterns.md](../../../common/topics/playtest/patterns.md)，三组均漏“25 秒 vs 10 秒前 10 秒对齐”与“18 次者首局结果核查”。 |
| 酒馆传闻 | 0 | 1 | 2 | 1/1/1 | [generated_speech.md](../../../common/topics/revisit/generated_speech.md) | [generated_speech.md](../../../common/topics/revisit/generated_speech.md) | **单页限开导致部分收益**：两检索均已将 [generator_responsibility.md](../../../common/topics/practice/generator_responsibility.md) 与 [generated_speech.md](../../../common/topics/revisit/generated_speech.md) 同排前二；但两组都选开对白页（`kb_forced` 补齐三层知情链+告示牌盲测），均未打开同在候选里的生成责任页，加上该页摘要首段未露出“多日偏见”节，三组集体漏掉江湖客为贼/老户为苦主的分池偏见（同记硬错）。 |
| 营地行军粮 | 2 | 3 | 4 | 0/0/0 | 跳过 | [agency/options.md](../../../common/topics/agency/options.md) | **核心迁移跃升**：`closed` 缺 `2汤=18` 对照、缺提前预告与删菜对照；`kb_auto`（持 `core.md` 跳过）补出 `19>18>15` 与缺料；`kb_forced` 打开含“面馆 3/4 分钟”与“先找最依赖人群”的 [agency/options.md](../../../common/topics/agency/options.md) 后完整补出交替 3/4 刻钟+提前预告+“隐藏肉汤小分支对照试玩”，拿 4/4。 |
| 多波守城 | 2 | 2 | 4 | 0/0/0 | 跳过 | [generator_audit.md](../../../common/topics/revisit/generator_audit.md) | **核心迁移跃升**：`closed` 与 `kb_auto` 均错过版本/种子/失败前操作日志，也未设计“开局能否看出关桥窄巷”的真人认路试玩；`kb_forced` 打开 [generator_audit.md](../../../common/topics/revisit/generator_audit.md) 后直接照三层验收补齐两项缺失，拿 4/4。 |

## 知识库的作用复盘

按[知识库作用复盘规范](../use.md)分开记录：

| 维度 | 本轮可核对证据 |
| --- | --- |
| **送达了什么** | 24 席均在空临时目录、`agy --disable-slash-commands` 下运行，经 `stream-json` 校验工具调用全部为 0，本地 `desk.py ask --cases` 零报错、零静默回退。`kb_auto` 仅主动查询 2 次、打开 2 页（6/8 跳过）；`kb_forced` 8 题全查、开页 7 次，**8 题核心条目全部命中进检索前三**（7 题实读全文 845–4282 字，未触发 6500 字截断），平均字数三组相近（642 / 630 / 638 字）。 |
| **哪项决定可能变了** | ① **税册（`3 → 4`）**：`kb_auto` 与 `kb_forced` 打开 [consequences.md](../../../common/principles/consequences.md) 并在摘要中见到 `#还可以不做吗`，均明确将“套话打听”与“承诺举报”拆成两步防误触交互；② **营地行军粮（`2 → 4`）**：`kb_forced` 打开 [agency/options.md](../../../common/topics/agency/options.md) 后不仅算出 `1汤2粥 19 > 2汤 18 > 3粥 15` 与提前预告，更独有“先拉隐藏肉汤小分支对照试玩，排查是否特定关卡或保底人群退路”；③ **多波守城（`2 → 4`）**：`kb_forced` 打开 [generator_audit.md](../../../common/topics/revisit/generator_audit.md) 后独有“随机种子/版本号/落地参数/失败前操作日志”与“真人试玩验证开局能否看出关桥/窄巷”；④ **双门机关（`1 → 2`）**：`kb_forced` 打开 [playtest/case.md](../../../common/topics/playtest/case.md) 后唯独避开“只测过关者”的幸存者偏差（`6+6` 随机、无论首关过否均进无提示换位二房）；⑤ **酒馆传闻（`0 → 2`）**：`kb_forced` 读 [generated_speech.md](../../../common/topics/revisit/generated_speech.md) 后补全无活口三层知情降级与“事实锁死+告示牌盲测”。 |
| **有什么别的解释** | ① **常驻摘要 + 采样波动**：`营地行军粮` `kb_auto` 在跳过查库下仍比 `closed` 多 1 分（`2 → 3`），可能受益于上下文里的 `core.md`，也可能是同模型采样波动；`镖车扩容` `kb_auto` 跳过查库后从 `closed` 的 4 跌至 3 亦属正常波动。② **强模型闭卷高基线**：`借船` 与 `重甲` 闭卷已满分 4/4，无上升空间。③ **单页打开限流了多面覆盖**：`双门机关` 与 `酒馆传闻` 中，检索其实已经把解决剩余失分点的关键页（[playtest/patterns.md](../../../common/topics/playtest/patterns.md)、[discovery/patterns.md](../../../common/topics/discovery/patterns.md) 与 [generator_responsibility.md](../../../common/topics/practice/generator_responsibility.md)）全部排进前三；因试验每题仅允许打开 1 页且摘要只摘首块匹配段，导致模型拿走一页收益却仍漏掉另一页的分池偏见或 18 次首局核查。 |
| **本轮怎么处置** | ① **证实通俗改写 + 必查机制对 Hydrogen 确有显著加成**（`kb_forced` 相对 `closed` 净胜 `+8` 分、`5 胜 3 平 0 负`、零退步），检索命中与强模型迁移在正文可读后工作稳定。② **揭示真实 Agent 工作流的关键短板不在“搜不准”而在两处调度行为**：一是强模型默认会像 `kb_auto` 那样跳过 `6/8` 题目并漏掉真实盲区（营地、守城、双门）；二是实际 Skill 工作中面对同一问题命中 2 篇互补条目（如对白知情 vs 多日小报偏见）时，**允许同时打开 2 页原文**比死限单页更能吃满知识库。③ **下一步**：针对设计/评审类任务试点“先查后写”工作规约（允许命中互补时按需读 2 页），并把强模型仍易遗漏的“多日生成分布偏见”设为自检触发项；**推翻条件**：若在后续 CGame 真实长任务多轮编辑中，强制查库/读 2 页造成上下文冗余分心、增加返工或无法减少人工审校硬错，则退回纯按需触发。 |

## 试验边界与离线复算

- 8 题均为面向 CRPG 常见失误的新造委托；仅由单一 AI 按[事前盲评表](plan.md#盲评标尺与判定门槛)打分，揭盲前严格隔离 `key.json` 与 `runs/*.json`。
- 运行下列离线检查可复核全部 24 份 `runs/*.json` SHA-256、工具调用零次数、选号与开页一致性及统计结果，不消耗在线推理：

```powershell
$ev = 'knowledge_base/design/research/evaluations/hydrogen_rewrite'
python -B -X utf8 "$ev/check.py"
```

如需重跑（调用本机 `agy`，产生推理开销），将 `runs/` 移出后执行：

```powershell
python -B -X utf8 "$ev/run.py" run
python -B -X utf8 "$ev/blind.py"
```
