# 哪些知识能让策划改变主意

[纲领](../charter.md) · [日常判断](../common/thinking.md) · [先前实验的局限](evaluations/why.md) · [新版对照](evaluations/transfer/README.md)

## 先研究策划要识别什么

[美国国家科学院《How People Learn》第二章](https://www.nationalacademies.org/read/9853/chapter/5)总结了人类专家能认出有意义的结构，把知识围绕原理组织起来，并知道在什么情况下调用。对我们有用的假设是，检索「丢失机会的最后时刻」可能比检索某一关的物品名更能复用经验。人类学习研究不能证明换一段提示就能让模型具备专长。

三个开发案例给出了不同约束。以下是对公开演讲简介和开发报道的阅读，没把简介当作完整讲稿。

| 开发者谈的难题 | 对我们提出的问题 | 如果把经验抄过头 |
| --- | --- | --- |
| [Joshua Sawyer 谈分支对话](https://gdcvault.com/play/1015758/Do-%28Say%29-The-Right-Thing)如何同时承载玩法、叙事和玩家表达 | 玩家要表达态度，还是要办成事？两种都要时，能否把表达留给玩家，后果放回另一场戏？ | 只要两条路最后汇合就删掉不同说法，可能删掉了扮演角色的乐趣。 |
| [Kelsey Beachum 谈好奇心驱动的探索](https://gdcvault.com/play/1027008/Independent-Games-Summit-Sparking-Curiosity)如何让玩家想自己找下一处地方 | 这条信息是知情决定所必需的，还是恰好要留给玩家发现的？ | 过早亮出路线会毁掉推理。把不可逆代价也藏起来，则可能让选择变成猜。 |
| [Matthew Davis 谈《陷阵之志》的取舍](https://www.gamedeveloper.com/design/video-how-subset-games-designed-i-into-the-breach-i-)涉及删减、反复迭代和最终平衡 | 能否用更便宜的变化保住玩家在意的差别？删掉以后，哪一次行动会消失？ | 只按实现便宜与否裁剪，也可能砍掉最能体现玩法的一步。 |

**综合判断。** 「让玩家自己发现」和「及时说明后果」可以同时成立。让玩家知道这一步会让渡船离开，仍可以让他自己发现岸边有谁愿意帮忙。若设计目标是突遭变故，是否预告还要看事后能做什么。摘要只留需要反复使用的思路。操作细节在专题，具体实例另读。

## 抽查旧库的增量价值

以[逐项差异](evaluations/compare_items.py)和旧稿为依据。这里只能判断这些任务是否用得上，无法给模型的先验知识列清单。

| 抽查内容 | 不给资料时的表现或失误 | 这次怎么处理 |
| --- | --- | --- |
| [可行性](../common/principles/balance.md) | [印章、棋盘](evaluations/systems/README.md)两组都全过 | 保留入口。具体数值有规则先算，不自动附送长案例。 |
| [反例和条件](../common/topics/agency/model.md) | [戏院](evaluations/diagnosis/README.md)两模型都只有节选稿会按原因改变安排，有一稿提醒太晚 | 常驻保留「什么证据会换方案」，另把最后机会落到具体操作。 |
| [任务顺序](../common/topics/order/patterns.md) | [排演单](evaluations/m2/field.md)台词合格仍会泄漏未知消息 | 换一项角色不知情的事，连动作一起查。 |
| [资源](../common/topics/resources/patterns.md) | [支线改错](evaluations/correction/README.md)有作者把赶不上写成走不了 | 同时核对入口、收益和剩余目标，可能失败不自动封路。 |
| [观察与统计](../common/topics/discovery/patterns.md) | [数码头人数](evaluations/correction/README.md)有作者拿到分母提醒仍少写开场总数 | 只在涉及试玩证据时取统计段，区分设计结论和已知数字。 |
| [人物关系](../common/topics/relationships/patterns.md) | [匿名交接](evaluations/relationships/README.md)能执行，仍可能漏查错误 | 留在按需层。只在人物接手或关系连续性受影响时才调取。 |
| [实例](../common/quick.md) | [误用看价例子](evaluations/diagnosis/README.md#容易跟着例子走的地方)仅见一次，追加四稿未重现 | 先给检查方法，需要演示再翻例子。不能据此认定案例普遍有害。 |

沿用旧文献、原理和检索 ID。新增的是识别何时需要调用、怎样转成玩家动作和何时停止。正式项目的过往事实在[经验记录](../project/experience.md)。本次对照单独看交付质量，不能从上表直接断言新版有效。
