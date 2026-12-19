# 策划知识库研究计划与进度

[建设纲领](../charter.md) · [公共知识](../common/README.md) · [CGame 项目知识](../project/README.md)

**2026-12-18 · [通俗改写后 Hydrogen 新八题对照](evaluations/hydrogen_rewrite/README.md)。** 公共库全量改写后仅测 Gemini 4 Hydrogen（`medium`，8 道全新 CRPG 委托）。`closed` 得 20/32（硬错 1）；自主用库 `kb_auto` 仍跳过 6/8 题、仅得 22/32（3 胜 4 平 1 负）；必查一次的 `kb_forced` 8/8 全命中前三、开页 7 次且达 **28/32（硬错 1，相对闭卷与自主均 5 胜 3 平 0 负）**，在税册、营地行军粮、多波守城、双门机关与酒馆传闻五题实质提分且零退步。同时验证单题限开 1 页会漏掉同在前三的互补关键页。

**2026-12-18 · 按[通俗写作规范](standards.md#例子怎么写)完成全部剩余 93 篇专题文档精修，实现公共知识库（`common/`）全量通俗化改写。** 覆盖战斗、数值伤害、博弈、经济、反馈循环、资源、空间、界面、协作、体验、试玩、制作实践、原型、游玩场合、氛围、核心选择补充及第 20–60 课（`revisit/`、`choices/`、`practice/`），全部保留入链锚点、精确算例与课程表语法；同步复核[格挡时机](wiki/cases/guard.md)与[扩摊定价](wiki/cases/stock.md)经验记录并重建离线阅读页，通过全库结构与验证测试。

**2026-12-18 · 按[通俗写作规范](standards.md#例子怎么写)完成全套 10 篇基础原理（`principles/`）及 CRPG 核心五专题导读页（`README.md`）精修。** 保留全部入链锚点、术语检索入口与算例边界，消除碎片短句，补全每条原理的“核心结论”前置与网状叙事/平衡实例；同步复核[台词反馈经验](wiki/cases/voice.md)并重建离线阅读页，通过全库结构与术语检查。

**2026-12-18 · 按[通俗写作规范](standards.md#例子怎么写)完成 CRPG 核心五专题（选择与能动性、换序、角色关系、线索发现、专长检定）共 10 篇 `model.md` 与 `patterns.md` 精修。** 保留全部入链锚点、术语检索入口与数学边界，消除碎片电报体，补足双时间线对照、软锁倒推、知情隔离与多变量试玩统计的自然语言说明。已同步更新离线阅读页并通过结构与术语回归检查。

**2026-12-18 · 固化[通俗写作规范](standards.md#例子怎么写)并完成全部 19 份专题案例（`case.md`）与样板[表现变化](../common/topics/expertise/improvement.md)重写。** 统一采用“先给核心结论 → 规则透明前置 → 接通游戏/CRPG 情境与行业通行术语 → 流畅自然人话 → 独立于互动页可读”五项标准，消除电报体与隐藏前提，补齐原型、场合与声画三篇独立规则说明。已同步更新离线阅读页并通过全库结构与规则复算校验。

**2026-12-18 · [DeepSeek Flash 与 Hydrogen 复测混合检索](evaluations/hybrid_models/README.md)。** 同八道制作委托、零工具隔离对照闭卷、旧入口与新默认。Flash 得 22 / 24 / 25 分（硬错 3 / 2 / 4，各跳 5 题，分差多来自未查库波动）；Hydrogen 三组均为 28 / 32（硬错 1 / 1 / 1，跳 6–7 题）。强模型读对猫咪旅馆、战斗时机后能正确迁移，但高估把握导致带路缺墙表全员跳过，且暴露“只有十分钟”劫持提案课、“A/B 混杂”漏查试玩页，以及口信读到「谁知道这件事」仍写全知师父。保留本地混合默认，不强制每题查库，转向盲区自检与定向修补。

**2026-12-18 · [本地混合检索成为默认入口](routing.md)，完成[八题策划对照](evaluations/hybrid/README.md)。** 三个 Skill 按任务调用 desk.py ask，十二页换候选、本地 Qwen3 重排、保留原首项。术语和课号直接定位，模型缺失或出错时退回旧入口。复测三组同一款本地 4B 写稿模型，闭卷 3、旧入口 7、新默认 9 分，满分 32。新旧两胜五平一负，净差集中在高度相似的押镖题，尚无稳定提升证据。

**2026-12-18 · [本地小模型试查](semantic/local/README.md)。** 同样十二段，Qwen3-Reranker-0.6B 和上轮在线模型前三命中 26、27 题，第一项命中 21、26 题，共 36 题。另 12 道新题，日常入口前三中 4 道，本地原摘录中 10 道。题目均为模拟。保留日常查找，找不准时可用本机补查，未新增在线推理。

**2026-12-18 · [独立模型筛选与重排](semantic/rerank/README.md)。** 36 道题中，原入口前三命中 18 道，融合候选直接取前三命中 20 道，独立 AI 筛选命中 27 道，另 8 条库外请求全部空选。44 次外部调用中位数约 15 秒。保留为可选研究工具，未改三个 Skill 的默认行为。

**2026-12-18 · [三个 Skill 统一召回](routing.md)与[语义检索对照](semantic/README.md)。** 三种任务都从 desk.py ask 查找，保留各自的任务类型。新写的 24 题中，统一入口、纯语义、混合方案分别在前三项找对 13、13、15 题。没有达到日常试用条件，语义模型仅保留为独立研究工具。

**当前阶段 · 策划 Wiki 三阶段已完成，公共知识保持 V1.0 候选版**　[三阶段计划](plan.md#策划Wiki三阶段计划) · [经验索引](wiki/index.md) · [十六个领域](../common/learn.md) · [阅读进度](chapters/README.md) · [下次从哪里继续](#下次从哪里继续)

**2026-12-18 · [离线阅览室](../study.html)与[按问题查找](reader/README.md)。** 60 课共用公共原稿。12 条改写问题中，原正文搜索和术语优先加课程补位分别在前三项找回 8、11 课。组合方式用这组问题调过，另保留[台词反馈](wiki/cases/voice.md)的漏查与处理。

**2026-12-18 · [经验入口换题试验](evaluations/wiki_trial/README.md)。** 32 段初稿只有一场有效会话自主打开经验正文。两位评审均未见总分提高。另用同一初稿复核 16 段，两种方法各修一处，均未改坏原有得分项。新增[药铺验收反例](wiki/cases/receipt.md)，经验仍按需查阅。

**2026-12-18 · [经验维护与复查](wiki/README.md)。** 首批四条记录，三条核对了原稿或规则，一条保留争议。新增从问题找经验、从证据反查引用、依据变化提醒和撤回记录，接入原有结构检查。未改公共主条目，尚未验证 AI 换题收益。

**2026-12-18 · [从失分项重测](evaluations/paths_test/README.md)。** 三题闭卷、原库、加链接和例子平均为 48、51.5、50.5 分，满分 60。两次候选改动未稳定增分，保留原库。附[分项复盘](evaluations/paths_test/losses.md)和[三份改稿](evaluations/paths_test/rewrite.md)。

**2026-12-18 · [经济、战斗和网状叙事的推演试验](evaluations/methods/README.md)。** 自主查阅未见提升。要求先读首页后，战斗的一道题减少了按键时机矛盾，叙事仍有离场角色凭空知情。三段方法留在研究区。

**2026-12-18 · [哪些知识值得查、读多少和怎么验](evaluations/focus/README.md)。** 两款模型分别比较闭卷、原入口和短入口，另用同一初稿对比普通审稿和反例复核。保留原入口，记录了自动复算能抓住的错误和四稿都漏的未传话路线。

**2026-12-17 · [DeepSeek Flash 与 Hydrogen 自主查库对照](evaluations/impact/README.md)。** 三题各跑正反题序。十二对中九对一致偏好查库稿，四份胜稿未被标硬错误。最稳定的改进是识别试玩同时改了两个功能。详见[测试与复算](evaluations/impact/method.md)。

**2026-12-17 · [收尾复盘](v1/results.md)。** 完成[三批修订](v1/revisions.md)。[自主查库对照](v1/results.md#两道题的自主查库对照)两题检查点打平，制作选择均给闭卷。自学收到题意不清反馈，已改写并走查[练习页](../common/practice.html)，真人迁移仍未验证。

**2026-12-17 · [整体审查完成](v1/README.md)。** 核对 60 个编号入口，抽查 16 条学习路径，补齐[前十九个专题目录](../common/learn.md#按编号找课)、[按问题选课](../common/guide.md)和[正文搜索](routing.md#只记得例子时)。停止连续新增专题。检索修订与实际学习、交稿效果分开验收。

**2026-12-17 · 输了以后，下一把改哪里。** 回查五部英文原书的六章选段。[对照武馆与渡口](../common/topics/loops/failure.md)，再[逐拍查看和换牌](../common/topics/loops/retry.html)。整章复核数不变。[原书、复算与检索复盘](foundation/failure.md)。

**2026-12-17 · 多给几招就更自由吗。** 回查五部英文原书的相关段落。先试[护送师弟过桥](../common/topics/agency/bridge.html)，再看[面馆要不要添菜](../common/topics/agency/options.md#换到面馆，大家只做一种面)。整章复核数不变。[原书、复算与检索复盘](foundation/options.md)。

**2026-12-17 · 为什么第二天还来。** 回查五部英文原书的相关段落。用[武馆签到簿](../common/topics/revisit/register.html)练习判断断签是否该清零，用[收船](../common/topics/revisit/return_reasons.md#只来收船，算不算白来)看只来十秒也能完成什么。整章复核数不变。[原书与检索复盘](foundation/return_reasons.md)。

**2026-12-17 · 过关以后，怎么知道玩家学会了。** 回查五部书的相关段落，把练习、装备、补偿和朋友帮忙归到[同一课](../common/topics/expertise/improvement.md)。可以[重算第三箭](../common/topics/expertise/range.html)，再试把风反过来。整章复核数不变。[依据与检索复盘](foundation/improvement.md)。

**2026-12-17 · 通读后复查 L0 和 L1。** 交叉核对 13 部书的研读记录，保留三条标准与十项原理。新增[最后八拍](../common/judgement.md)和面馆变式。回到原书核对[赛程、积分、双骰和成本](foundation/numbers.md)。本轮只复核指定段落，章级数量不变。[归纳与检索复盘](foundation/README.md)。

**2026-12-17 · 13 部主读本的编号章全部通读。** 续读 10 部书中余下的 51 章，含 8 章由节选补全。整理成[第 50–60 课](../common/topics/practice/README.md)，从对战、经营和计分讲到原型、交付与作品集，再到城市、场景和生成故事。[逐章依据、复算与检索复盘](practice/README.md)。

**2026-12-17 · 第 40–49 课首版。** 从系统优雅与涌现续读，9 部英文原书新增通读 50 章，含 5 章由节选补全。整理为[玩法、提案与改编](../common/topics/choices/README.md)十课。可先看[怎样让两招都值得用](../common/topics/choices/elegance.md)、[手算平衡目标](../common/topics/choices/balance_target.md)或[把师姐让船改成可玩的场景](../common/topics/choices/adaptation.md)。[逐章依据、复算与检索复盘](choices/README.md)。

**2026-12-17 · 第 20–39 课首版。** 从玩家情绪与动机续读。新增通读《体验引擎》1 章、《游戏平衡》10 章、《游戏设计中的程序化生成》9 章，其中两章由节选补全。按问题合成[四组课程](../common/topics/revisit/README.md)，可先动手试[六道练习](../common/topics/revisit/lab.html)。[逐章依据、复算与检索复盘](revisit/README.md)。

**2026-12-17 · 第十七至十九专题首版。** 通读[游戏设计艺术](chapters/art_of_game_design.md)第 8、3、23 章。以[竹林挡箭](../common/topics/prototyping/lab.html)串起[原型取舍](../common/topics/prototyping/README.md)、[游玩场合](../common/topics/venue/README.md)和[声画氛围](../common/topics/atmosphere/README.md)。补查[体验引擎](chapters/designing_games.md)第 1 章音乐与氛围两节。[跨书依据、复盘和复算](prototyping/README.md)。知识地图的十六个领域都有可读专题，仍有未展开的问题。

**2026-12-17 · 第十六专题首版。** [体验目标与取舍](../common/topics/experience/README.md)以[老松树下](../common/topics/experience/lab.html)的三份委托练习，区分自行发现、顺利通行和知情选择。通读[游戏设计艺术](chapters/art_of_game_design.md)第 9 章，补读[体验引擎](chapters/designing_games.md)第 1 章节选。[原文、分歧与练习边界](experience/README.md)。

**2026-12-17 · 第十五专题首版。** [数值设计](../common/topics/damage/README.md)用[武馆试刀](../common/topics/damage/lab.html)把单刀伤害、击倒次数、最坏结果和避免还手的概率分开算。补读[游戏平衡](chapters/game_balance.md)第 24 章基础统计段，回看第 10、17、19 章和[游戏设计艺术](chapters/art_of_game_design.md)第 12 章。章级总数未变。[原著与复算](damage/README.md)。

**2026-12-17 · 第十四专题首版。** [决策与策略](../common/topics/strategy/README.md)通过[押镖过山](../common/topics/strategy/lab.html)比较对手暂时不动、双方调整与先看后选。补读[游戏平衡](chapters/game_balance.md)第 25 章节选，回看[体验引擎](chapters/designing_games.md)第 7 章。章级总数未变。[作者观点、计分勘误与复算](strategy/README.md)。

**2026-12-17 · 第十三专题首版。** [试玩与证据](../common/topics/playtest/README.md)用[小鸭过河](../common/topics/playtest/lab.html)比较过关、提示前动手和相同时间内动手。补读[系统方法](chapters/systems_approach.md)第 12 章试玩段与[游戏平衡](chapters/game_balance.md)第 24 章教学关、离群值及常见错误选段。两章仍为节选，章数不变。[研究与复算](playtest/README.md)。

**2026-12-17 · 第十二专题首版。** [制作实践与范围取舍](../common/topics/production/README.md)用[四天赛道](../common/topics/production/lab.html)区分减少工作量、提前交付和保住体验。通读[系统方法](chapters/systems_approach.md)第 11 章及[游戏设计艺术](chapters/art_of_game_design.md)第 26 章，节选系统方法第 12 章。[来源与复算](production/README.md)。仅为练习，无项目工时和真人试玩。

**2026-12-17 · 第十一专题首版。** [界面与可用性](../common/topics/interface/README.md)用两版[猫咪旅馆](../common/topics/interface/lab.html)分清键盘焦点、选中对象、送达与收回。通读[游戏设计艺术](chapters/art_of_game_design.md)第 22 章，复用三章旧材料。[原文与复算](interface/README.md)。未做真人试玩或模型对照。

**2026-12-17 · 第十专题首版。** [多人合作与分工](../common/topics/coop/README.md)用双人送货区分互报消息、共同取舍和一起承担失误。通读[体验引擎](chapters/designing_games.md)第 7 章和[游戏设计艺术](chapters/art_of_game_design.md)第 24、25 章。[三个码头](../common/topics/coop/lab.html) · [作者分歧与复算](coop/README.md)。未做真人试玩或模型对照。

**2026-12-17 · 第九专题首版。** [游戏循环、学习与系统反馈](../common/topics/loops/README.md)用面包店和闪避训练区分一次提示、学习与规则自行运转。通读 [Advanced Game Design](chapters/systems_approach.md) 第 6、7 章。[开三天店](../common/topics/loops/lab.html) · [作者依据与复算](loops/README.md)。未做真人试玩或模型对照。

**2026-12-17 · 第八专题首版。** [交易、价格与资源循环](../common/topics/trade/README.md)从跑商和送信讲到交易双方的账和升级定价。通读《游戏平衡》第 7、8 章，复用资源研究。[原文与复算](trade/README.md) · [交互算例](../common/topics/trade/lab.html)。未做真人试玩或模型对照。

**2026-12-17 · 第七专题首版。** [战斗中的出手机会](../common/topics/combat/README.md)从一次后手失败讲到提前认招和格挡。通读《游戏平衡》第 10 章，回看第 23 章及《体验引擎》第 3、5 章。[研究与复算](combat/README.md) · [互动图表](../common/topics/combat/lab.html)。纸面例子保留适用边界，未做真人试玩。

**2026-12-17 · 第六专题首版。** 接续第五专题后的候选，通读《游戏设计中的程序化生成》第 6–9 章，对照原有地标和任务结构研究。[关卡空间与探索路线](../common/topics/space/README.md)区分能看见、能走通和能带东西返回。[研究依据](space/README.md)保留四篇原文各自的边界。未启动新一轮叙事测试。

## 历次研究与评估

**2026-12-17 · [回雁镇](evaluations/town/README.md)。** 六人六事，四份独立稿。两位自查作者中一位读到任务联系，另一位只读入口、目标、常驻摘要和目录。Codex 组两位盲评各选一稿，DeepSeek 组都更想玩自查稿，但认为另一稿联系更自然、少补规则。已修一条原话检索。逐屏复查后另做[交信与劝谈](evaluations/town/retry.html)，保留原稿对照。

**2026-12-17 · [出手之前](evaluations/clues/README.md)。** [补读推理与输入](discovery/deduction.md)，修补一次原话漏查和一处链接标题。客栈把红印提前，两个版本各有一人想用印核对。渡口六份初见回答都有可查的特征，没见新版提高。保留[按需查阅](../common/topics/discovery/patterns.md#让玩家自己想出办法)。

**2026-12-17 · [任务之间的联系](casting/threads.md)。** 局部复读三部书，结合开发者访谈，补了[按需构思](../common/threads.md)。[两题三组对照](evaluations/threads/README.md)中旧库和新版各获四次想玩选择，未见新版优势。另做[客栈短篇](evaluations/threads/rain.html)，补到能当面对账。

**2026-12-17 · [武侠网状叙事](evaluations/sword_web/README.md)。** 四份稿只有未追加资料的 V 获得两位评审一致的双向认可。已核对[知识库作用](evaluations/sword_web/evidence.md)，修正三次原话推荐落空，在换序专题补双向检查。[师弟的心事](../project/sword_web.md)是独立试玩稿，跑通 64 条键鼠路线、两次延迟坦白和重开，另检查六种故意改坏的规则。

**2026-12-17 · [师妹的木剑](../project/camp_return.md)。** 根据用户对铜哨版对白难懂的反馈，试玩入口改用武侠短任务。新稿单独跑过键鼠路线和退出检查，未做新一轮选稿。旧评审票只代表当时的模型偏好。

**2026-12-17 · [实际任务林间哨声](evaluations/camp_return/README.md)完成。** 两位评审在两组里都更想玩自主查库稿，交程序的选择两组都分歧。[知识库作用](evaluations/camp_return/README.md#知识库的作用)逐稿核对了打开的资料与能追到的决定。四稿共跑 32 条路线，另有 48 次退出检查。[独立合并版](../project/camp_return.md)另外实测，不计入初稿表现。

**2026-12-17 · [送行与风筝](evaluations/options/README.md)完成。** 核对[发想与选案](casting/options.md)，把提案数量和资料权限分开比较。两位评审共同看好自查稿 6/8 对，[接手者](evaluations/options/field.md)能照稿走完的比例两边均为 5/8。双提案共同胜出 3/8 对，全在风筝。保留自主查库，按需再想一种玩法。已核[实际查阅与提案变化](evaluations/options/evidence.md)，可[试玩编线与排节拍](evaluations/options/kites.html)。

**2026-12-17 · [守夜与点歌](evaluations/gesture/README.md)完成。** 新核[人物相处与用人判断](relationships/gesture.md)，在[人物写法](../common/topics/relationships/patterns.md#一个相处的小动作)补一个例子。两位新版作者都自取资料。想玩票为只看委托 4、旧库 0、新版 4。新写法对应的守夜只拿到 1/4，未见稳定增益。已记录[各稿资料作用](evaluations/gesture/evidence.md)、[相同来路的接写](evaluations/gesture/handoff.md)和人数歧义。

**2026-12-17 · [画像与赛船](evaluations/retake/README.md)同稿改写。** 自主查库稿在接写上获选 6/8 次，在想玩上为 2/8。两位评审同选一篇接写，对母亲有没有摸到舵却理解不同。只把改善交接列作待验假设。已查[实际打开的资料](evaluations/retake/evidence.md)，并[手排五种来路](evaluations/retake/routes.md)。收稿后修补两次未命中的选择问法和报信例子。

**2026-12-17 · [排戏与路上](evaluations/openbook/README.md)改用自主查库。** 六名作者各写两个委托。开放整库的两位都沿现行入口主动读了创意构思，四次自然语言推荐却没有直接命中它。已分开记[实际查阅与原稿](evaluations/openbook/evidence.md)、作者自述和评审意见。后续日常能力测试默认不预送专题，结束后都留[知识库作用复盘](evaluations/use.md)。

**2026-12-17 · [从创意到制作取舍](casting/README.md)。** 新核两章英文节选，结合已有角色和任务研究，写成[创作方法](../common/invention.md)。从一次回哨做出[三个可玩的版本](../project/last_ferry/index.html)。两个独立编剧与制作视角都先选乙。甲和乙的结果组合相同，值得比较的是玩家会不会因决定时机改变想法。尚无真人试玩，也未测这条方法对创作质量的增益。

**2026-12-17 · [火熄以前](evaluations/lamp/README.md)自检试验完成。** 四份初稿的 12 项规则全过，无法据此判断操作回放是否优于自行重读。两份终稿仍没说清留灯的代价。另做的 260 个单处误写中，四条经过和输入等检查漏掉 24 个。补一条去原借灯人那里只问不取的经过，才全部查出。保留[按稿自查和可选工具](rehearse.md)，不扩大常驻摘要。[离线试玩](evaluations/lamp/play.html)

**2026-12-17 · [先捡铜哨的改稿与回放](evaluations/early/README.md)完成。** 给现有策划指引加一段工作步骤，两个模型都多写了改判条件，整体未提高。四稿都没有额外查询，也都漏掉键盘交还。保留短摘要，按具体交互补了验收提示。[试玩副本](../project/early.md)通过 20 条回放和重开检查，六种故意误写均被查出。正式任务未改，尚无真人试玩。

**2026-12-17 · 六阶段改进和复测已完成，当时暂缓批量读书。** [营地与转盘对照](evaluations/transfer/README.md)共 24 份短稿。两种模型用新版都比仅看题面得分高。与旧版比，Codex 持平，DeepSeek Flash 在两套评分下分别多 1 分和少 2 分。8 名可追加查阅的作者都没有调用查询，无法判断自主查阅是否更有效。[匿名对照原稿](evaluations/transfer/compare.html)

从[早期效果复盘](evaluations/why.md)出发，先[研究专业判断并抽查已有知识](judgment.md)，再改写[常驻摘要](../common/core.md)、[八种切入点](../common/thinking.md)和[玩家选择专题](../common/topics/agency/README.md)，支持[按需求原话查找](routing.md)。用[真实营地脚本](../project/experience.md)和一项不同玩法复测后，保留短入口和可选查询。常驻摘要少了 260 个字符，这次发给作者的默认材料总量却多了 160 个字符。

上轮[同一份支线改错](evaluations/correction/README.md)中，六稿都找对九处问题，保留六条正确内容。按交付正文计，题面、普通提醒、策划提醒三组，Codex 分别修好 9、9、7 处，DeepSeek Flash 为 6、4、7 处。样本小，没有一致优势。[先自己审一遍](evaluations/correction/read.html)，或读[合并修订示例](evaluations/correction/revised.md)。

上轮[从制作便签找问题](evaluations/diagnosis/README.md)的两道诊断题满分八项。与仅给题面相比，策划节选让 Codex 稿多过一项，DeepSeek Flash 稿持平。盲选中两位评审都偏爱 DeepSeek 的普通提醒稿。四份补测稿未重现误用参考例子的情况。可[先自己选稿](evaluations/diagnosis/read.html)。

上轮[两种模型的玩法对照](evaluations/systems/README.md)让 Codex 与 DeepSeek Flash 各做两轮。有无节选都通过八项检查。两位匿名评审四次首选相同，三次选只读题面的稿，一次选多读知识的稿。没有看到稳定增益。可以[走一次棋盘、调一次金章概率](evaluations/systems/lab.html)。尚无真人试玩反馈。

上轮[提醒时机对照](evaluations/timing/README.md)把同一份初稿交给三人改，两道题里两位评审都更喜欢带策划提醒的改稿。与写初稿前给同一段提醒相比，钟声题两人都偏好后给，理发题意见不同。可[先匿名挑一对](evaluations/timing/read.html)，再[敲钟或看合影](../project/timing.md)。尚无真人试玩反馈。

上轮[十二份改稿](evaluations/rewrite/README.md)中，策划提醒组更常把问题写完整，两位评审共同首选的两份稿都来自只拿需求的作者。[亲手换个条件](evaluations/rewrite/compare.html)，看谁会为了保住铺盖去求老杜，谁会为了留存根当众说出作者的名字。

上轮[六位作者](evaluations/supper/README.md)各自设计营地的最后一顿饭。两位评审都把一般提醒组的《从爹这儿锯》和设计指引组的《留一口》选在前两位，基本检查全部通过。可以[先自己挑](evaluations/supper/reader.html)，再[玩两个短故事](../project/supper.md)。尚无真人反馈。

上轮[八份改稿](evaluations/fieldtest/README.md)的 40 条操作都能跑，只有四份查出了全部 16 种误写。现行评审指引没表现出稳定优势。两位评审最难一致的是玩家是否知道错过这次就无法再托人送信。[两种提示的试玩](../project/letter.md)已在 Godot 营地副本通过回放，未收到真人反馈。

上轮[三道新题与借车验收](evaluations/pilot/README.md)里，三组规则判断都满分，六份验收方案都漏掉同一种错误。仅替换一个测试存档就能查出来。[直接试一次](evaluations/pilot/borrow.html) · [常见设计问题](../common/quick.md) · [检查样例](check_cases.py)

**2026-12-16 · M3 第五专题完成。** [角色构筑、技能检定和失败代价](../common/topics/expertise/README.md)研究专长怎样改变玩家和队友的分工。[帮阿棠拓字](../project/tide.md)把手艺接到次晨交簿之后。打开[离线排演](../project/tide/index.html)，让阿棠一边按纸一边问名。昨晚是听完故事还是临了旧字，会改变[只够做一门手艺时的选择](expertise/README.md#同样多的短场次)。去掉抽签，开场四种角色面对五个目标都能各自找到解法。拆掉几天前的旧匾，外行就留不下原拓。

[六份新题评审](evaluations/expertise/README.md)都找出一条能使投产建议反转的缺失规则。三组的事实项都拿到 8/8。增加摘要、指引或方法段落没有显示稳定优势。没人启用可选查阅。一份稿子两端都算对了，写到中间却给错了改选界限。由此补了[怎样核对会让人改选的数字](../common/topics/expertise/patterns.md#怎样核对会让人改选的数字)，常驻摘要仍为 959 个字符。新检查还没用独立新题验证。

上一项[角色、关系与往事](../common/topics/relationships/README.md)把[换岗](../project/whistle_routes.md)和[渡板](../project/ferry.md)接到[一周后](../project/return.md)。[匿名交接](evaluations/relationships/README.md)发现答卷都能被正确执行，错误规则也可能通过。渡口因此多了一组[能查出两种误写的对照](relationships/README.md#六组都能过为什么还要第七组)。[四份查证](evaluations/relationships/README.md#能从会议口语查回原意吗)和[单局续写](relationships/README.md#只给这一局接得下去吗)分别检验了取用资料的开销与交接文字。

## 成果总览

13 部英文主读本共 257 个编号章。按章去重，累计通读 257 章（含已复核 8 章），仅节选 0 章，仅目录 0 章。通读覆盖 100%，只衡量书目阅读。另查一处卷末词表和一处附录。尚无项目真人试玩数据。

M2 [两轮对照](evaluations/m2/README.md)中，大多数答卷都拿到满分，补发整份专题没有显示稳定优势。先给目标、事实、短摘要和角色指引，遇到会改变判断的问题再展开。[三项工作各查两次](evaluations/m2/retrieval.md)促成了[《游戏编剧》第 14 章补读](round3/dialogue.md)与[铜哨归还率的逻辑检查](../project/whistle_choice.md#归还率能说明玩家愿意牺牲吗)。

另一个收获来自[八份排演单的漏判](evaluations/m2/field.md#她凭什么不递那张签)。角色没有听见消息，台词没说错，却只在其中一条路上递出名签。让他看到的事相同，只改变他不可能知道的事，再查动作。若能从其他事实推出差别，也要保留这条理由。

| 工作 | 成果 | 已覆盖 |
| --- | --- | --- |
| 研究规范与范围 | [知识编写与维护](standards.md) · [书目与版本](sources.md) · [离线自检](standards.md#维护以后怎么查) | 知识归属、阅读状态、入选与复核依据 |
| 查找与追溯 | [章节索引](chapters/README.md) · [中英术语表](../common/glossary.md) | 257 章各有英文定位、中文主题词及待核问题，214 章另有中文对照定位。术语数量由离线检查按现有条目统计 |
| 跨书归纳 | [首轮节选](evidence.md) · [第二轮研读](deep/README.md) · [第三轮补读与复核](round3/README.md) | 区分作者观点、跨书归纳、反例与未决问题 |
| 公共策划知识 | [摘要](../common/core.md) · [L0 设计哲学](../common/philosophy.md) | 3 条 L0 判断标准、10 个 L1 原理条目。常驻摘要保留判断与按需入口 |
| 首个完整专题 | [玩家体验、能动性与有意义的选择](../common/topics/agency/README.md) · [三类 Skill](../README.md#策划知识库) | 从 L0、L1 到 L2 解释、L3 方法、L4 纸面案例。设计和评审先查事实，研究负责判断依据 |
| M3 规则、制作与故事 | [十一课](../common/topics/practice/README.md) · [逐章依据](practice/README.md) · [复算](practice/verify.py) | 玩家在什么条件下会改变做法，哪些现象还有另一种解释，怎么把两者分开看 |
| M3 玩法、提案与改编 | [章节与查阅前后](choices/README.md) · [复算](choices/verify.py) | 多加一条规则、一个场景或一种媒介，玩家能多做什么，怎么知道这件事值得做 |
| M3 重玩、数值表与生成内容 | [连玩与回访](revisit/players.md) · [策划表与数值](revisit/tables.md) · [生成内容](revisit/generation.md) · [复算](revisit/check.cjs) | 同样的回访率、累计收入或通关记录，哪些差别会让人换方案 |
| M3 创意与原型 | [原型保真度](../common/topics/prototyping/model.md) · [先试哪个](../common/topics/prototyping/patterns.md) · [复算](prototyping/check.cjs) | 哪一步被简化后，结果可能反过来 |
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
| M3 换序与知情 | [两件事能否任意先做](../common/topics/order/README.md) · [跨书研读](order/README.md) · [单页排演](../project/whistle_routes.md) · [复算](order/check.cjs) | 七部作品的证据和反例。用一关无对白的纸鸟游戏和一份营地提案分别检验通路与人物所知 |
| M3 线索与发现 | [公共知识](../common/topics/discovery/README.md) · [研读与反例](discovery/README.md) · [初见试玩与手记](../project/whistle_discovery.md) | 5 部书和 3 篇公开研究。复算同一行动顺序中两种机会在哪一步消失。能否发现和愿不愿选分别观察 |
| M3 资源与成长 | [公共知识](../common/topics/resources/README.md) · [跨书核对](resources/README.md) · [先拿奖励还是留电备用](../common/topics/resources/case.md) | 三部书和一份 CRPG 项目讲稿。按时间、库存、资格和当时可见的信息检查还能保住的目标 |
| M3 角色与关系 | [公共知识](../common/topics/relationships/README.md) · [研读与反例](relationships/README.md) · [队友帮一次还是每次都帮](../common/topics/relationships/case.md) | 交接承诺、人物立场、知情、缺席和长期变化。查哪些旧事会改变下一次选择 |
| M3 专长与检定 | [公共知识](../common/topics/expertise/README.md) · [研读与复算](expertise/README.md) · [技能怎么选](../common/topics/expertise/case.md) | 角色和玩家各会了什么、何时能求助、一次与多次检定、失败代价与下一次机会 |
| M3 专长专题新题 | [玻璃花房](evaluations/expertise/README.md) · [单局交接](../project/tide.md#只把这一局交给下一位策划) · [四折复算](expertise/README.md#四折怎样接在一起) | 封题后六份评审，两人分别评分。回到项目，检查同一份额下会改选的两种前情和不抽签的版本 |
| M3 角色专题新题 | [螺城小调与资料核对](evaluations/relationships/README.md) · [单局交接](../project/return.md#让另一位策划续写) · [复算](relationships/check.cjs) | 两份匿名稿、四段独立续场、一次编辑复核、四次查证。把任务里没有测到的错误带回项目排演 |
| M3 资源专题新题 | [洄声城与窑阵](evaluations/resources/README.md) · [独立追加题](evaluations/resources/README.md#换一道题后怎样) · [原始记录](evaluations/resources/record.json) | 8 份创作或评审，另有 2 份改动前后对照。按不同交易、工期和玩家已知的条件重算胜路 |
| M3 发现专题新题 | [雪场与矿城](discovery/transfer.md) · [查阅记录](discovery/transfer.json) · [复算](discovery/transfer.cjs) | 一份指标评审、一份庭审设计。把最短路线同时错过两条提示的条件补回做法 |
| M3 换序专题新题 | [湾里清障与石绒街](order/transfer.md) · [查阅记录](order/transfer.json) · [复算](order/transfer.cjs) | 2 份独立提案。补上演出中止后人物已经得知消息的反例 |
| M2 评估 | [两轮盲评](evaluations/m2/README.md) · [规则复算](evaluations/m2/replays.md) · [真实查阅](evaluations/m2/retrieval.md) | 8 道新题、1 道回归题、30 份短答卷。另有 6 份允许按需查证的实际交付 |
| M2 追加检查 | [排演与反例](evaluations/m2/field.md) · [早市备选稿](evaluations/m2/rehearsal.md) · [装糖台](evaluations/m2/field.md#换成装糖机还成立吗) | 8 份任务规格、4 份专项评审。另写一份备选稿，演算 20 种开摊状态 |
| M1 验收 | [M1 抽查](evaluations/m1_review.md) · [判断检查](evaluations/l0_l1_review.md) · [两条路径的验收](round3/README.md#两条路径的验收) · [公开题](evaluations/questions.md) · [评分依据](evaluations/README.md) | 对照「林间哨声」代码和 10 组不同体验目标。另有 6 道公开练习题、5 个评分维度 |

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

围绕「玩家体验、玩家能动性与有意义的选择」完成首个 L0 至 L4 专题。用实际工作检验策划、评审和研究三类 Skill 的分工。先使用 Markdown、相对链接和全文搜索，记录漏查或误查的具体问题。

**验收时**，在同一模型、项目事实、题目和制作约束下，比较仅有基础资料、增加常驻摘要、再增加完整专题与 Skill 三种条件。匿名评审结果，比较问题识别、方案取舍、可行性、证据使用和上下文消耗。测试包含「林间哨声」及其他游戏类型，保留未用于编写知识条目的新题。

### M3 全面建设

按[公共建设计划](plan.md)持续补足各领域，维护自学路线和按需入口。记录能改变取舍的实例、反例与适用条件。阶段性检查跨项目使用，保留未解决的问题。

**验收时**，能查明研究书目中每部作品各章节的覆盖情况、未纳入内容和理由。用新任务检查跨领域召回，复查典型错误是否再次发生。

## 下次从哪里继续

三阶段结束后转入按实际问题维护。遇到新失误先查[经验索引](wiki/index.md)，有新证据再按[维护流程](wiki/README.md)订正。教材改动后[更新阅览室并检查](reader/README.md#维护和复查)。暂不追加同类模拟题、常驻要求或检索服务。

**目前保持候选版，按使用反馈维护。** AI 方向从[失分项复盘](evaluations/paths_test/README.md)继续。有实际制作初稿时核对[少做最后一步](evaluations/paths_test/more.md)是否改变结果，记录修对和误改。战斗核对恢复操作前后的按键，叙事同时查[两种经历有没有被混在一起](evaluations/focus/revision.md#四稿一起漏掉的路线)和[人物怎么得知经过](evaluations/methods/walkthrough.md#客栈)。 [收尾记录](v1/results.md)已有三批修订、材料走查和双题盲评。若收到自愿提供的真实练习记录，优先复查原答、查阅后改动和换题判断。若遇到实际查不到或查了仍会做错的案例，先保留原问和原稿，对照[已有漏例](v1/README.md#检索实查)再修。暂不扩充常驻摘要或自动加课。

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

## 旧评估的待办存档

下列记录用于找回历史材料。只有重新安排对应评估时才启用。

[江湖两件事](evaluations/threads/README.md)中已用新任务分别检查发现联系、独办与换序。要求两边必须改变对方的项目再单测[两个方向](../common/topics/order/patterns.md#两件事都能改到对方吗)。初次理解每位读者只看一个开场。另保留[师弟的心事](../project/sword_web.md#还想知道什么)和[最后一班船](../project/last_ferry.md#第一次试玩问什么)的真人试玩问题。

优先在真实改稿时用[自查方法](rehearse.md)。保留原稿和最终交付，分别记录作者自己发现、接手人追问和实际运行才暴露的差异。先不增加同类满分题。

先用[已有副本](../project/early.md#哪种反馈会改变决定)收集第一次接触时的操作与意图。真实开发中遇到类似改稿，记录单用键盘、单用鼠标、只问就走三种情况下哪一句让接手人停下。新加的交互检查还没有独立新题证据，暂不扩大到所有任务。

下一次真实交付先让没看过设计说明的同事[只拿正文走一遍](evaluations/correction/README.md#复核规则和下一步)，记下在哪一步需要追问。优先查两件事。没读支线线索的人，交任务前能否知道会失去什么？测试出现哪种结果，会让团队撤回建议？分别记下资料没找到、找到却没用、用过却没写进交付的情况。只有反复遇到库内无法回答的同类问题，再补读对应章节。

当时暂停新专题，保留了[固定撤销规则，只改提示](evaluations/systems/README.md#接下来怎么用)，看关掉提示后是否还认得拐点。另保留[同题怎样写出不同玩法](evaluations/supper/README.md#接下来如何评审)。有试玩记录时先看[愿意回去改哪一步](../project/supper.md#怎样检查设计)和[两种按钮的首次试玩](../project/letter.md#第一次试玩时看什么)。独立改稿时把编剧和程序首次照稿开工遇到的追问、误解和修改分别记下来。[营地改稿](evaluations/fieldtest/README.md)只做了共用实现和操作复算，没测实际工时。

原候选**关卡空间和探索路线**已续建为[第六专题](space/README.md)。以下是当时未执行的项目试验设想。从[工作缺口](coverage.md#先补哪一块)出发。此前知道阿棠绕路会少一个回合，但究竟能否看到近路、绕远、回头，排演里直接写成了既定结果。把一处选择放回可以走动的空间。分开检查有路、看得出来、来得及改道三件事。拿一个 CRPG 场地和另一个没有对白的探索问题互相检验。先复用现有任务、引导与注意力的证据，再补读关卡组合和原型章节。

新题把设计目标与场地事实分开放。用一条实际走得到的路线区分两种解释，再安排一个看似同样、答案不同的场地。先验证读一小段资料能改变哪项取舍，再对照没有提示时会不会主动查到它。记录改判、误判、额外阅读和读过却没用上的材料。题面本身足够时继续允许直接作答。避免再用一道所有人只靠题面就能满分的题评估召回。

收到真人记录时，另查[初见记录](../project/whistle_discovery.md#怎样把证据写下来)、[渡口排班](../project/ferry.md#什么反馈会改变建议)、[重逢后的取舍](../project/return.md#什么结果会让我们删改)和[拓字时的分工](../project/tide.md#什么结果会让我们删改)。能从规则算出两条路有区别，尚不能说明玩家在乎哪一种代价。
