# 公共策划知识库建设计划

2026-12-18 更新 · [建设纲领](../charter.md) · [知识地图](../common/learn.md) · [进度与下次起点](README.md#下次从哪里继续) · [章节账本](chapters/README.md)

**当前状态 · V1.0 候选版。** [三批修订](v1/revisions.md)已完成。[收尾复盘](v1/results.md)记录资料走查和 AI 自主查库对照。真人学习迁移缺少有效样本，AI 在最初两题上未见整体收益，[后续双模型对照](evaluations/impact/README.md)在试玩分析等环节看到局部改进。[12 月 18 日复核](evaluations/focus/README.md)发现同一优势未能稳定迁移，短入口与通用反例复核均未达到全面推广的依据。[三领域方法试验](evaluations/methods/README.md)未达到扩大试用条件。[按失分重测](evaluations/paths_test/README.md)显示原库在 Flash 上有局部收益，增加例子未持续提高成绩。维持按实际问题修订，暂停连续扩写。

## 策划Wiki三阶段计划

**进度**　2026-12-18 三阶段完成。第一阶段通过[维护走查](wiki/README.md#第一次维护走查)。第二阶段完成[自主查阅和定向复核](evaluations/wiki_trial/README.md)，没有达到扩大试用条件。第三阶段交付[离线阅览室](../study.html)和[查找工具与走查结果](reader/README.md)。今后只在实际工作出现新证据、查找困难或材料变化时维护。真人学习迁移未测，保留候选版。

**2026-12-18 启动。** 延续现有中文 Markdown、原书版本记录、公共知识和项目知识的分工。目标是下一次遇到相似问题时，能找到以前漏掉的情况，知道哪些条件已经改变，并据此修正设计。保留现有 L0 到 L4 层级，经验按需读，不把每次失误塞进常驻摘要。

### 第一阶段　让经验能查到也能纠错

1. 在研究区按问题归并成功和失败经历，保留原稿、反例、适用范围、建议和重查条件。由主条目找经验，也能从原始证据反查要复核的判断。
2. 把查阅、新增资料、纠错、审核、撤回写入[维护流程](wiki/README.md)。保留审核日期、理由和依据版本。材料变化时提醒复查，避免把待查判断继续作为定论。
3. 把维护接到现有 Agent 入口。在日常工作中识别有价值的新证据，常规答疑不重复建页。原书、原始交稿与历史评审保持原样。

**验收条件**　用真实记录从查错走到复核。能按问题找到原文，换掉一段依据能定位受影响的经验，改动无关段落不会误伤，撤回后保留历史。用不同领域核对是否通用，跑通全库检查。阶段一不以 AI 成绩提高作为结论。

### 第二阶段　用网状叙事检验能否少犯同类错误

从[镖局、修琴与渡船](evaluations/paths_test/README.md)挑出可重复判断的问题。旧题只用来发现问题，另备未见过的情境，保留本来就应该成立的路线作为对照。事前定下改选条件、评分和停止标准。

- 推演时看少做一步、换序、旁人不知情后还能办什么。
- 自查时对同一初稿比较普通复核与自行查经验的复核，分开数修对、漏掉、改坏的地方。
- 取舍时保持规则不变，换体验目标或预算，观察能否说明该改选什么、该保留什么。

同模型、同题、同预算比较原库和带经验入口的版本。让 Agent 自己检索，记录查到什么和交付实际怎么变。匿名评审配合可重走的规则，检查换题、换序后是否仍改善，并记录查阅成本。若只在原题提高或新增严重错误，保留为研究记录。跨场景成立的部分再依[规范](standards.md)修订主条目。

### 第三阶段　分别改善学习和工作体验

人从学习地图阅读，按需用 Obsidian 浏览同一批文件和反向链接。Agent 从工作问题定位最短的可用依据。用真实查找任务看能否从现象找到解释、反例和出处，记录读了多少无关内容。真人学习效果另验，暂不安排读者测试。只有现有文件和离线检索出现可复现的瓶颈，再评估额外服务。

## 从哪里接上

2026-12-18，[独立模型重排](semantic/rerank/README.md)达到可选试查条件。保留普通入口。下一次用实际查找记录检查十二页候选是否有正确资料、摘录能否说明问题、排序是否误删，以及读回原文后有没有实际改变决定。

2026-12-18，三阶段后已[统一 Skill 的查询入口](routing.md)，并用[本地语义模型](semantic/README.md)检查旧漏题与新问题。后续优先收集真实查找失败的例子，记录找到的相邻页面能否解决原问题。暂不部署语义服务。

[早期验收](evaluations/m1_review.md)留下知识分层、研究规范和检索入口。[M2 对照](evaluations/m2/README.md)留下首个「选择」专题，也暴露出整包提供知识未必有用。此后已进入 M3，依次积累了[换序](order/README.md)、[发现](discovery/README.md)、[资源](resources/README.md)、[关系](relationships/README.md)、[检定](expertise/README.md)五组研究。每项都只回答了所属领域的一部分问题。

[中断前的选题记录](coverage.md#先补哪一块)把第六项留给关卡空间。期间做了[评估与原型](evaluations/README.md)，包括回雁镇。恢复前按书目核对为 13 部、257 章，通读 117、仅节选 16、仅目录 124。保留以往出处、未决问题和失败案例，不重跑已结束的评估。截至第 60 课，13 部英文主读本的 257 个编号章已全部通读，其中 8 章另有复核记录。接着按影响取舍的程度复核和归并，具体起点看进度页。

## 两种读法共用一份知识

- **学习游戏策划**。读者先遇到一个自己能想象的难题，试着做决定，再看原因、不同选择的代价和一个能让答案反过来的条件。顺着[学习路线](../common/learn.md)读下去，应能在没接触过的类型里解释同一个原理。
- **在其他项目做设计**。从[公共入口](../common/README.md)选择问题，用自己的项目目标和限制判断适用性。短答放在条目开头，例外紧跟主张，推导、案例和证据按需展开。公共正文能独立阅读，CGame 的世界观、项目目标和脚本不会自动成为另一个项目的前提。
- **CGame 应用**。只把本项目实际采用的选择、依据和反馈放进[项目区](../project/README.md)。案例可以给研究提供反例。暂停继续扩写 CRPG 叙事原型及大轮模型对照，保留既有成果。

## M3 的执行顺序

下列是优先顺序。编号沿用原有专题，和知识地图中的领域编号分别维护。后续选题依照书库缺口和已有答案调整。

| 批次 | 要解决的问题 | 先读哪些材料 | 希望读完能做什么 |
| --- | --- | --- | --- |
| 第六专题，已形成首版 | [关卡空间与探索路线](../common/topics/space/README.md) | 复用空间与地标研究，补读《游戏设计中的程序化生成》6–9 章 | 用一张图分出发现、通行与回程，在不同目标下决定是否加捷径 |
| 第七专题，已形成首版 | [战斗中为何多一个出手机会就会翻盘](../common/topics/combat/README.md) | [游戏平衡](chapters/game_balance.md)第 10 章，回看第 23 章和[体验引擎](chapters/designing_games.md)第 3、5 章 | 比较回合战与即时战的决策窗口。分清能否反制、何时知道和能否执行 |
| 第八专题，已形成首版 | [交易、价格与资源循环](../common/topics/trade/README.md) | [游戏平衡](chapters/game_balance.md)第 7、8 章，与[资源专题](resources/README.md)对照 | 算清一圈交易的得失，解释为什么稳定收益有时维持玩法、有时压掉其他选择 |
| 第九专题，已形成首版 | [游戏循环、学习与系统反馈](../common/topics/loops/README.md) | [系统方法](chapters/systems_approach.md)第 6、7 章，复用[回路研究](deep/systems.md) | 画出单次操作、局内选择与长期进度如何互相影响，找出等待、重复和失衡的原因 |
| 第十专题，已形成首版 | [多人合作与分工](../common/topics/coop/README.md) | [体验引擎](chapters/designing_games.md)第 7 章、[游戏设计艺术](chapters/art_of_game_design.md)第 24、25 章 | 识别各自作主、等待和代劳，比较带新手与共同商量的设计 |
| 第十一专题，已形成首版 | [界面与可用性](../common/topics/interface/README.md) | [游戏设计艺术](chapters/art_of_game_design.md)第 15、22 章、[体验引擎](chapters/designing_games.md)第 9 章、[设计工作坊](chapters/game_design_workshop.md)第 11 章 | 比较键盘与指针操作，分清发现入口、选中、执行和改错的困难 |
| 第十二专题，已形成首版 | [制作实践与范围取舍](../common/topics/production/README.md) | [系统方法](chapters/systems_approach.md)第 11、12 章、[游戏设计艺术](chapters/art_of_game_design.md)第 26、27 章，复用[原型与验证](evidence.md#原型与验证) | 交付时间减半时，怎样让策划、程序和美术保住同一项体验，先验证最影响取舍的未知条件 |
| 第十三专题，已形成首版 | [试玩与证据](../common/topics/playtest/README.md) | [系统方法](chapters/systems_approach.md)第 12 章试玩段、[游戏平衡](chapters/game_balance.md)第 24 章，复用[设计工作坊](chapters/game_design_workshop.md)第 9 章 | 面对看似矛盾的试玩结果，分清谁有机会尝试、谁得到提示，决定改设计还是先补证据 |
| 第十四专题，已形成首版 | [决策与策略](../common/topics/strategy/README.md) | [游戏平衡](chapters/game_balance.md)第 25 章，复用[可行性与支配](deep/systems.md#常用方案是否处处占优)及[体验引擎](chapters/designing_games.md)第 7 章 | 大家都出同一招，要不要削弱它？当对手能应变，先后顺序会怎样影响取舍 |
| 第十五专题，已形成首版 | [数值设计](../common/topics/damage/README.md) | [游戏平衡](chapters/game_balance.md)第 10、17、19、24 章，对照[游戏设计艺术](chapters/art_of_game_design.md)第 12 章 | 平均伤害相同，为什么换一把武器会多挨一刀？从分布、血量门槛和出手机会判断该改哪个数字 |
| 第十六专题，已形成首版 | [体验目标与取舍](../common/topics/experience/README.md) | [游戏设计艺术](chapters/art_of_game_design.md)第 9 章、[体验引擎](chapters/designing_games.md)第 1 章，复用[体验目标与取舍](deep/experience.md#体验目标与取舍) | 既想留住探索乐趣，又不想让人卡住，何时该自动指路？如何决定冲突的体验目标谁优先 |
| 第十七专题，已形成首版 | [创意与原型](../common/topics/prototyping/README.md) | [游戏设计艺术](chapters/art_of_game_design.md)第 8 章、[设计工作坊](chapters/game_design_workshop.md)第 7 章，复用[原型与验证](evidence.md#原型与验证) | 只有一个下午，怎样选出能检验新玩法的原型，哪些结论必须等玩家亲手操作 |
| 第十八专题，已形成首版 | [游玩场合与注意力](../common/topics/venue/README.md) | [游戏设计艺术](chapters/art_of_game_design.md)第 3 章，复用[信息与注意力](deep/narrative.md#信息与注意力) | 接了电话回来，补哪项信息就能继续，哪些信息反而泄题 |
| 第十九专题，已形成首版 | [画面、声音与氛围](../common/topics/atmosphere/README.md) | [游戏设计艺术](chapters/art_of_game_design.md)第 23 章、[体验引擎](chapters/designing_games.md)第 1 章节选 | 分清持续气氛、即时信号与实际行动，决定美术和声音先试哪一处 |
| 第 20–24 课，已形成首版 | [玩家为什么再来一局](../common/topics/revisit/README.md#玩家为什么再来一局) | [玩家与回访](revisit/players.md)、[洗牌](revisit/tables.md#洗牌和首次成功) | 连玩十局、想通一招和次日回来，分别需要什么证据 |
| 第 25–29 课，已形成首版 | [把策划判断写进数值表](../common/topics/revisit/README.md#把策划判断写进数值表) | [策划表与数值](revisit/tables.md) | 把不同的目标和结算顺序放进同一张表，找出从哪一行起应当改选 |
| 第 30–34 课，已形成首版 | [生成关卡与战斗](../common/topics/revisit/README.md#生成关卡与战斗) | [地图、谜题与波次](revisit/generation.md) | 地图和规则变化后，每个角色有没有路，玩家还有没有办法判断 |
| 第 35–39 课，已形成首版 | [生成内容与验收](../common/topics/revisit/README.md#生成内容与验收) | [内容工具和表达](revisit/generation.md#让变化有上下文) | 让美术改得动，让玩家听得明白，哪些约束应逐局检查 |
| 第 40–44 课，已形成首版 | [系统优雅、生成与平衡](../common/topics/choices/README.md) | [系统优雅](choices/elegance.md)、[生成模型](choices/generation_model.md)、[表达](choices/authorship.md)、[平衡目标](choices/balance_target.md)、[自动调参](choices/autotuning.md) | 规则增加后，玩家换打法了吗，程序能替我们查清哪些条件 |
| 第 45–49 课，已形成首版 | [提案、受众与写作](../common/topics/choices/pitch.md) | [提案](choices/pitch.md)、[决策](choices/authority.md)、[受众](choices/audience_fit.md)、[写作](choices/playable_writing.md)、[改编](choices/adaptation.md) | 谁需要看哪次操作，谁有权改变它，换一种媒介还能做什么 |
| 第 50–52 课，已形成首版 | [对战、积压与计分](../common/topics/practice/pvp_growth.md) | [对战成长](practice/pvp_growth.md)、[系统边界](practice/system_boundary.md)、[计分与主题](practice/rules_meaning.md) | 在结果相同的情况下，怎样分清账号、操作、瓶颈和计分的影响 |
| 第 53–55 课，已形成首版 | [原型、交付与作品集](../common/topics/practice/prototype_sequence.md) | [原型](practice/prototype_sequence.md)、[计划](practice/iteration_plan.md)、[作品集](practice/portfolio.md) | 选择先验证的条件，说明交付取舍和谁做了什么 |
| 第 56–60 课，已形成首版 | [从故事结尾到生成责任](../common/topics/practice/story_structure.md) | [五十一章的原书依据](practice/README.md) | 让人从经历中读懂变化，分清可供解释的空白和事实矛盾 |
| 通读后第一轮归纳，已完成 | [常驻判断与十项原理](foundation/README.md) | [跨书比较](foundation/README.md#十个入口为什么成对放)、[数字复核](foundation/numbers.md) | 用同一次失误检验三种不同的体验目标，比较何时帮忙、何时留给玩家 |
| 通读后第二轮归纳，已完成 | [学会了还是有人帮忙](../common/topics/expertise/improvement.md) | [武馆试弓](../common/topics/expertise/range.html)、[原书依据和复算](foundation/improvement.md) | 保持同一瞄点比较帮助，再换风向让人重新判断。合作时保留搭档提供的信息 |
| 通读后第三轮归纳，已完成 | [为什么第二天还来](../common/topics/revisit/return_reasons.md) | [签到簿](../common/topics/revisit/register.html)、[原书与复算](foundation/return_reasons.md) | 区分想再玩、怕损失、守约和等候，比较两天内来过和连续两天都来 |
| 通读后第四轮归纳，已完成 | [多给几招就更自由吗](../common/topics/agency/options.md) | [过桥练习](../common/topics/agency/bridge.html)、[原书与复算](foundation/options.md) | 把多做成一件事与少做一次判断分开。查新手、冷门技能和经营菜单 |
| 通读后第五轮归纳，已完成 | [输了以后，下一把改哪里](../common/topics/loops/failure.md) | [武馆和渡口](../common/topics/loops/retry.html)、[原书与复算](foundation/failure.md) | 比较按早、按晚与来不及，区分过关和验证猜想 |
| V1.0 整体审查，已完成 | [十六个领域查得怎样](v1/README.md) | [按问题选课](../common/guide.md)、[目录及入口复查](v1/audit.py) | 核对课程入口、抽查内容边界，保留漏查和误查记录 |
| 修订一至三，已完成 | [入口、原书与反例](v1/revisions.md) | [术语表](../common/glossary.md)、[导读四题](../common/guide.md#自己试一次) | 59 个短答、三处条件对照、四题自查 |
| 自学，已走查材料 | [自学练习](../common/practice.html) | [题意反馈与边界](v1/results.md#自学先要知道题目在问什么) | 真人换题未验证 |
| AI 对照，已完成 | [原稿与查阅记录](v1/results.md#两道题的自主查库对照) | [独立选稿](v1/trial/verdict.txt) | 分开看检查点、选稿和额外阅读 |

## 一批怎样算有成果

1. 先用已有条目回答问题，写下还解释不了的情形。核对英文原文，保留章节、作者和适用条件。翻译争议回查中文。复用和复读都不重复计数。
2. 用中文写成可独立阅读的一课。让人能回答「为什么」「换个目标会怎样」「怎样发现自己想错了」。按问题合并作者意见。不同意见仍标清来自谁、差在哪里。
3. 至少给一个可推演的具体例子和一个跨类型的反例或变式。让读者先作判断，再看参考解释。规则演算、作者经验、团队推论和真实玩家反馈分开写。
4. 更新地图、相关术语、主条目、研究证据和章表。试一次日常问法和一次术语定位。检查链接和例子。对检索结果只说能否找到，不能推断 AI 能力提升。
5. 进度页只留一个当前续读入口，记录本次新增、遗留边界和下一项具体材料。较大的迁移评估等多个领域积累后再安排，按真实入口自查，不提前发段落。

**进度分开记。** 读了多少章看章节索引。哪些问题已经能学、能查，看知识地图。能否改善设计，看实际应用证据。三者不折成一个完成百分比。
