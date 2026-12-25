# 策划知识库研究计划与进度

[建设纲领](../charter.md) · [公共知识](../common/README.md) · [策划首页](../README.md)

**2026-12-19 · 改为独立的公共策划知识库。** 删除了原宿主项目的项目知识区、旧的项目评估记录和由评估提炼的经验 wiki。项目专属的目标、事实、决策与试玩反馈改由各项目自己的仓库维护；新的 Agent 策划能力评测放在仓库外，不再把评测材料存进本库。本页只保留知识建设的进度、研读入口和适用边界。

## 进度记录

**2026-12-24 · [仓外镜像双盲复测](usefulness.md#回答有没有变好)与边界修订。** 针对 `08f5be8` 用 16 道全新一线策划题做预注册检索与镜像双评审盲评（评测原稿留仓外）：14 道库内题首轮直中 9 道（另 4 道正解在备选栏），2 道库外题全部触发“把握不大”；32 题次盲评查库组 21 胜 9 负 2 平（`p = 0.0428`，16 题共识 10:3:3，硬伤 0 对 3）。据此补了 8 处口语检索词，并在 3 处小节补齐“教学小样本勿直接当上线红线”的边界提醒。

**2026-12-23 · [有用性测试](usefulness.md)与检索改版。** 改成按小节查找，补了 63 节和日常问法表。48 道全新题里，前三条能直接回答的从 3 道升到 25 道；查库后回答是否更好，没有结果。

**2026-12-18 · 公共知识全量通俗化改写。** 按[通俗写作规范](standards.md#例子怎么写)完成 10 篇基础原理、全部专题导读、`model.md`、`patterns.md`、`case.md` 及第 20–60 课的精修，保留入链锚点、精确算例与课程表语法，通过全库结构检查。

**2026-12-18 · [本地混合检索成为默认入口](routing.md)。** 设计、评审、研究三种任务都调用 `desk.py ask`：十二页候选、本地 Qwen3 重排、保留原首项。术语和课号直接定位，模型缺失或出错时退回规则入口。

**2026-12-18 · [本地小模型试查](semantic/local/README.md)。** 同样十二段，Qwen3-Reranker-0.6B 和在线模型前三命中 26、27 题，第一项命中 21、26 题，共 36 题。题目均为模拟。

**2026-12-18 · [独立模型筛选与重排](semantic/rerank/README.md)。** 36 道题中，原入口前三命中 18 道，融合候选直接取前三命中 20 道，独立 AI 筛选命中 27 道，另 8 条库外请求全部空选。保留为可选研究工具。

**2026-12-18 · [统一召回](routing.md)与[语义检索对照](semantic/README.md)。** 新写的 24 题中，统一入口、纯语义、混合方案分别在前三项找对 13、13、15 题。语义模型仅保留为独立研究工具。

**2026-12-18 · [离线阅览室](../study.html)与[按问题查找](reader/README.md)。** 60 课共用公共原稿。12 条改写问题中，原正文搜索和术语优先加课程补位分别在前三项找回 8、11 课。

**2026-12-17 · [收尾复盘](v1/results.md)。** 完成[三批修订](v1/revisions.md)。自学收到题意不清反馈，已改写并走查[练习页](../common/practice.html)，真人迁移仍未验证。

**2026-12-17 · [整体审查完成](v1/README.md)。** 核对 60 个编号入口，抽查 16 条学习路径，补齐[前十九个专题目录](../common/learn.md#按编号找课)、[按问题选课](../common/guide.md)和[正文搜索](routing.md#只记得例子时)。停止连续新增专题。检索修订与实际学习、交稿效果分开验收。

**2026-12-17 · 输了以后，下一把改哪里。** 回查五部英文原书的六章选段。[对照武馆与渡口](../common/topics/loops/failure.md)，再[逐拍查看和换牌](../common/topics/loops/retry.html)。[原书、复算与检索复盘](foundation/failure.md)。

**2026-12-17 · 多给几招就更自由吗。** 先试[护送师弟过桥](../common/topics/agency/bridge.html)，再看[面馆要不要添菜](../common/topics/agency/options.md#换到面馆，大家只做一种面)。[原书、复算与检索复盘](foundation/options.md)。

**2026-12-17 · 为什么第二天还来。** 用[武馆签到簿](../common/topics/revisit/register.html)练习判断断签是否该清零，用[收船](../common/topics/revisit/return_reasons.md#只来收船，算不算白来)看只来十秒也能完成什么。[原书与检索复盘](foundation/return_reasons.md)。

**2026-12-17 · 过关以后，怎么知道玩家学会了。** 把练习、装备、补偿和朋友帮忙归到[同一课](../common/topics/expertise/improvement.md)，可以[重算第三箭](../common/topics/expertise/range.html)。[依据与检索复盘](foundation/improvement.md)。

**2026-12-17 · 通读后复查 L0 和 L1。** 交叉核对 13 部书的研读记录，保留三条标准与十项原理。新增[最后八拍](../common/judgement.md)和面馆变式。回到原书核对[赛程、积分、双骰和成本](foundation/numbers.md)。[归纳与检索复盘](foundation/README.md)。

**2026-12-17 · 13 部主读本的编号章全部通读。** 续读 10 部书中余下的 51 章，整理成[第 50–60 课](../common/topics/practice/README.md)。[逐章依据、复算与检索复盘](practice/README.md)。

**2026-12-17 · 第 40–49 课首版。** 从系统优雅与涌现续读，9 部英文原书新增通读 50 章，整理为[玩法、提案与改编](../common/topics/choices/README.md)十课。[逐章依据、复算与检索复盘](choices/README.md)。

**2026-12-17 · 第 20–39 课首版。** 新增通读《体验引擎》1 章、《游戏平衡》10 章、《游戏设计中的程序化生成》9 章，按问题合成[四组课程](../common/topics/revisit/README.md)和[六道练习](../common/topics/revisit/lab.html)。[逐章依据、复算与检索复盘](revisit/README.md)。

**2026-12-17 · 第一至十九专题首版。** 从玩家选择、换序、角色关系、线索发现、专长检定、资源成长，到关卡空间、战斗、交易、循环、合作、界面、制作、试玩、策略、数值、体验目标、原型、游玩场合与声画氛围。每个专题的研读依据见下方成果总览。知识地图的十六个领域都有可读专题，仍有未展开的问题。

## 研读与方法记录

- [专业判断研究与已有知识抽查](judgment.md)：策划判断由哪些能力组成，知识库能帮上哪一步。
- [按稿自查](rehearse.md)：交稿前照着正文实际走一遍的方法与可选工具。
- [工作缺口与覆盖](coverage.md)：各类策划工作需要的知识和当前覆盖情况。
- [从创意到制作取舍](casting/README.md)：[发想与选案](casting/options.md)、[任务之间的联系](casting/threads.md)，写成[创作方法](../common/invention.md)和[按需构思](../common/threads.md)。
- [推理与输入](discovery/deduction.md)、[人物相处与用人判断](relationships/gesture.md)：线索发现与人物关系专题的补读。

## 成果总览

13 部英文主读本共 257 个编号章。按章去重，累计通读 257 章（含已复核 8 章），仅节选 0 章，仅目录 0 章。通读覆盖 100%，只衡量书目阅读。另查一处卷末词表和一处附录。

| 工作 | 成果 | 已覆盖 |
| --- | --- | --- |
| 研究规范与范围 | [知识编写与维护](standards.md) · [书目与版本](sources.md) · [离线自检](standards.md#维护以后怎么查) | 知识归属、阅读状态、入选与复核依据 |
| 查找与追溯 | [章节索引](chapters/README.md) · [中英术语表](../common/glossary.md) · [按任务找资料](routing.md) | 257 章各有英文定位、中文主题词及待核问题，214 章另有中文对照定位。术语数量由离线检查按现有条目统计 |
| 跨书归纳 | [首轮节选](evidence.md) · [第二轮研读](deep/README.md) · [第三轮补读与复核](round3/README.md) | 区分作者观点、跨书归纳、反例与未决问题 |
| 公共策划知识 | [摘要](../common/core.md) · [L0 设计哲学](../common/philosophy.md) | 3 条 L0 判断标准、10 个 L1 原理条目。常驻摘要保留判断与按需入口 |
| 首个完整专题 | [玩家体验、能动性与有意义的选择](../common/topics/agency/README.md) | 从 L0、L1 到 L2 解释、L3 方法、L4 纸面案例 |
| M3 规则、制作与故事 | [十一课](../common/topics/practice/README.md) · [逐章依据](practice/README.md) · [复算](practice/verify.py) | 玩家在什么条件下会改变做法，哪些现象还有另一种解释，怎么把两者分开看 |
| M3 玩法、提案与改编 | [章节与查阅前后](choices/README.md) · [复算](choices/verify.py) | 多加一条规则、一个场景或一种媒介，玩家能多做什么，怎么知道这件事值得做 |
| M3 重玩、数值表与生成内容 | [连玩与回访](revisit/players.md) · [策划表与数值](revisit/tables.md) · [生成内容](revisit/generation.md) · [复算](revisit/check.cjs) | 同样的回访率、累计收入或通关记录，哪些差别会让人换方案 |
| M3 创意与原型 | [原型保真度](../common/topics/prototyping/model.md) · [先试哪个](../common/topics/prototyping/patterns.md) · [研究与复算](prototyping/README.md) | 哪一步被简化后，结果可能反过来 |
| M3 游玩场合与注意力 | [游玩场合](../common/topics/venue/model.md) · [恢复](../common/topics/venue/patterns.md) · [两种前情](../common/topics/venue/case.md) | 能否接手，谁在等待，哪些信息要保密 |
| M3 画面、声音与氛围 | [场景感受](../common/topics/atmosphere/model.md) · [概念图](../common/topics/atmosphere/patterns.md) · [试听](../common/topics/prototyping/lab.html#mood) | 分开检查情绪底色、行动信号和能否及时应对 |
| M3 体验目标与取舍 | [目标排序](../common/topics/experience/model.md) · [自动指路](../common/topics/experience/patterns.md) · [老松树下](../common/topics/experience/case.md) · [原文与边界](experience/README.md) | 两种目标能否分时满足，提前替人决定会拿走哪次难以补回的机会 |
| M3 数值设计 | [伤害分布](../common/topics/damage/model.md) · [敏感性分析](../common/topics/damage/patterns.md) · [武馆试刀](../common/topics/damage/case.md) · [原书与复算](damage/README.md) | 先定要避开的还手，再看血量、每刀伤害和先后手分别改变了哪些结果 |
| M3 决策与策略 | [常用招式](../common/topics/strategy/model.md) · [收益矩阵与心理战](../common/topics/strategy/patterns.md) · [押镖算例](../common/topics/strategy/case.md) · [原书与复算](strategy/README.md) | 先固定对手找最佳回应，再允许双方调整，检查谁在决定前已经看清对方的选择 |
| M3 试玩与证据 | [试玩判断](../common/topics/playtest/model.md) · [主持稿](../common/topics/playtest/patterns.md) · [小鸭过河](../common/topics/playtest/case.md) · [原文与复算](playtest/README.md) | 区分动手与过关、不同提示时机、缺失记录和未尝试 |
| M3 制作实践 | [范围与依赖](../common/topics/production/model.md) · [交接与评审](../common/topics/production/patterns.md) · [四天赛道](../common/topics/production/case.md) · [原文与复算](production/README.md) | 保住能让玩家做决定的条件，分别查工作量、交期和能验证的问题 |
| M3 界面与可用性 | [焦点和模式](../common/topics/interface/model.md) · [改错](../common/topics/interface/patterns.md) · [旅馆练习](../common/topics/interface/case.md) · [原文与复算](interface/README.md) | 查出从输入到送达的第一处分歧，比较重排、改选与恢复 |
| M3 多人合作 | [共同决定](../common/topics/coop/model.md) · [带新手](../common/topics/coop/patterns.md) · [码头练习](../common/topics/coop/case.md) · [原文与复算](coop/README.md) | 分辨报信、替人作主和有意分工，比较互相依赖的收益与代价 |
| M3 游戏循环 | [画循环](../common/topics/loops/model.md) · [重复与等待](../common/topics/loops/patterns.md) · [备货练习](../common/topics/loops/case.md) · [原文与复算](loops/README.md) | 从当前决定追到下一次可用的消息，分清角色成长、玩家学习和时间跨度 |
| M3 交易与定价 | [商路](../common/topics/trade/model.md) · [定价](../common/topics/trade/patterns.md) · [升级练习](../common/topics/trade/case.md) · [研究依据](trade/README.md) | 核一趟、下一趟与全体玩家的账，按可行的替代方案给升级估价 |
| M3 战斗设计 | [先手](../common/topics/combat/model.md) · [应对](../common/topics/combat/patterns.md) · [救人练习](../common/topics/combat/case.md) · [原文与复算](combat/README.md) | 区分一轮、一次出手、一次有后果的决定。辨认时刻、动作解锁与同刻优先级 |
| M3 关卡空间 | [自学](../common/topics/space/README.md) · [原文依据](space/README.md) · [回程练习](../common/topics/space/case.md) | 方向、载重、折返和环路，区分场地改变和判断改变 |
| M3 换序与知情 | [两件事能否任意先做](../common/topics/order/README.md) · [跨书研读](order/README.md) | 七部作品的证据和反例。用一关无对白的纸鸟游戏和一份分支任务提案分别检验通路与人物所知 |
| M3 线索与发现 | [公共知识](../common/topics/discovery/README.md) · [研读与反例](discovery/README.md) | 5 部书和 3 篇公开研究。能否发现和愿不愿选分别观察 |
| M3 资源与成长 | [公共知识](../common/topics/resources/README.md) · [跨书核对](resources/README.md) · [先拿奖励还是留电备用](../common/topics/resources/case.md) | 三部书和一份公开的属性设计讲稿。按时间、库存、资格和当时可见的信息检查还能保住的目标 |
| M3 角色与关系 | [公共知识](../common/topics/relationships/README.md) · [研读与反例](relationships/README.md) · [队友帮一次还是每次都帮](../common/topics/relationships/case.md) | 交接承诺、人物立场、知情、缺席和长期变化。查哪些旧事会改变下一次选择 |
| M3 专长与检定 | [公共知识](../common/topics/expertise/README.md) · [研读与复算](expertise/README.md) · [技能怎么选](../common/topics/expertise/case.md) | 角色和玩家各会了什么、何时能求助、一次与多次检定、失败代价与下一次机会 |
| M3 发现专题迁移检查 | [雪场与矿城](discovery/transfer.md) · [查阅记录](discovery/transfer.json) · [复算](discovery/transfer.cjs) | 一份指标评审、一份庭审设计。把最短路线同时错过两条提示的条件补回做法 |
| M3 换序专题迁移检查 | [湾里清障与石绒街](order/transfer.md) · [查阅记录](order/transfer.json) · [复算](order/transfer.cjs) | 2 份独立提案。补上演出中止后人物已经得知消息的反例 |
| M1 验收 | [两条路径的验收](round3/README.md#两条路径的验收) | 10 组不同体验目标的判断检查 |

## 资料范围

本轮研究涵盖 13 部作品，其中 10 部有中英文对照，3 部仅有英文版。继续排除《你想当跑团主持人》。原书路径、书名和版次集中维护在[书目与版本](sources.md)。

研究方向分为设计基础与体验、机制与系统、叙事与角色。采用多 Agent 协作时，可由三位研究者分别查证，主负责人对照原文、处理分歧并合并条目。评估阶段使用独立上下文，避免把预期答案带入测试。

## 选版与跨书归纳

1. 先核对书名页、作者或编者、版次和版权信息。以英文原版为主，中文译本用于确认术语和对照上下文。两种语言、多个格式只算一部作品。
2. 先记录原文的主张、论据和适用条件，再用中文归纳。译文与原文有出入时，先排查版次、增删和上下文差异。保留影响设计判断的分歧及双方定位。若只有译本可读，标注「原文待核」。
3. 按设计问题汇合各书观点，把原作者的判断、跨书归纳和项目推论分开。遇到异译时更新术语表。若术语相同但适用条件不同，保留各自的解释。

## 里程碑与验收

### M1 知识基础

1. 以英文主读本建立章节索引，保留原章节名，补充中文主题词和必要的译本定位。按章节记录版本、阅读范围、关联概念和待核问题。PDF 使用文件页序并注明可见书页号，EPUB 使用章名、小节或内部文件路径。扫描页核对页面图像。
2. 区分仅查目录、部分阅读、已读正文和已复核。围绕同一个设计问题比较各来源的主张、依据、适用条件和反例。
3. 提炼 L0 与 L1 候选知识，编写常驻摘要和评估题。说明每条核心知识能改善什么判断、何时可能失效。将有争议的观点保留为待研究项。

**验收时**，抽查一条核心判断，能从中英文术语找到同一条目，从中文摘要追溯至英文原文，能分辨作者观点与我们的推论，也能说明它在另一类游戏中的适用边界。

### M2 能力验证

围绕「玩家体验、玩家能动性与有意义的选择」完成首个 L0 至 L4 专题。用实际工作检验设计、评审和研究三种任务的分工。先使用 Markdown、相对链接和全文搜索，记录漏查或误查的具体问题。

**验收时**，在同一模型、项目事实、题目和制作约束下，比较仅有基础资料、增加常驻摘要、再增加完整专题三种条件。匿名评审结果，比较问题识别、方案取舍、可行性、证据使用和上下文消耗。测试覆盖多种游戏类型，保留未用于编写知识条目的新题。

### M3 全面建设

按[公共建设计划](plan.md)持续补足各领域，维护自学路线和按需入口。记录能改变取舍的实例、反例与适用条件。阶段性检查跨项目使用，保留未解决的问题。

**验收时**，能查明研究书目中每部作品各章节的覆盖情况、未纳入内容和理由。用新任务检查跨领域召回，复查典型错误是否再次发生。

## 下次从哪里继续

**公共知识保持 V1.0 候选版，按实际问题维护。** 教材改动后[更新阅览室并检查](reader/README.md#维护和复查)。暂不追加常驻要求或检索服务，也不扩充常驻摘要或自动加课。

- **去特化收尾。** 各专题的举例继续覆盖不同品类（动作、策略、模拟经营、竞技、解谜、开放世界等），叙事与任务设计的内容标明适用范围。
- **Agent 策划能力评测在仓库外进行。** 评测用题、答卷与评分不存入本库；评测发现的知识缺口，按[编写规范](standards.md)回到公共主条目修订，并保留原问与原稿以便复查。
- **实际查不到或查了仍会做错的案例**，先保留原问和原稿，对照[已有漏例](v1/README.md#检索实查)再修检索或条目。只有反复遇到库内无法回答的同类问题，再补读对应章节。
- **真人证据。** 若收到自愿提供的真实练习或试玩记录，优先复查原答、查阅后改动和换题判断。各练习页的计算已复算，玩家感受仍待真人试玩。

## 已完成专题的适用边界

第十七至十九专题共用[竹林挡箭](prototyping/README.md#怎么检查练习)。讲解、页面状态和实际玩家的感受要分开。

第十六专题的三份委托均为教学假设。能否自己认路、是否愿意求助，仍需[实际地图试玩](../common/topics/experience/patterns.md#怎样看出改错了)。

第十五专题只验证给定的必中规则、两种顺序和三种乙刀规则。能否看懂保底、敢不敢赌一次提前结束仍需[实际试玩](../common/topics/damage/patterns.md#从算例回到试玩)。

第十四专题限定两人、每趟重置和指定收益。先后亮牌和双方独立选路已[复算](strategy/README.md#怎样复算)。真实对手是否会学会应对、会不会觉得好玩，仍待验证。

第十三专题的 16 份记录均为自拟，只能复算计数与缺失范围。玩家是否学会仍需[另一次换题观察](../common/topics/playtest/case.md#下一轮只回答一件事)。

第十二专题限定两人并行制作和给定的假设工时，不能代替项目估算。见[复算和边界](production/README.md#怎样复算)。

第十一专题只核对本地规则及指定键鼠路径。触屏、读屏、手柄和网络延迟留在[界面研究](interface/README.md#怎样复算)。

第十专题只核对报信与选点规则，代劳、参与感和自愿再组队见[研究边界](coop/README.md#知识库起了什么作用)。

第九专题只验证给定消息下能做哪些决定，学习、疲劳和长期体验见[研究边界](loops/README.md#知识库起了什么作用)。

第八专题用固定报价和已知收货量，动态市场与多人竞争留在[交易研究](trade/README.md#知识库能帮到哪一步)。

第七专题的演算不涵盖多人集火和真实输入延迟，后续从[战斗研究](combat/README.md)续查。

第六专题仍缺镜头、速度和设备的实测依据，记录在[边界](space/README.md#本轮边界)。依据不足处保持假设，不以此阻塞其他主题。

第一至五专题（选择、换序、关系、发现、专长）与资源专题的规则推演均为纸面算例，玩家是否在意其中的代价仍需真人试玩；各自的反例与未决问题见对应研读页。
