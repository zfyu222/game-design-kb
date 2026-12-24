# M3 第七专题 · 战斗中的出手机会

2026-12-17 · [公共课](../../common/topics/combat/README.md) · [离线图表](../../common/topics/combat/lab.html) · [研究计划](../plan.md)

**续读问题**来自[游戏平衡章表](../chapters/game_balance.md)第 10 章的旧提问。对局时长和可供决策的回合数何时脱节？现有[挑战与学习](../../common/principles/challenge.md)能区分看不懂、做不到和学不会。它还没有解释双方都看清了、数值也相等时，为什么一方的动作根本不会生效。

本次通读 Ian Schreiber 与 Brenda Romero 的 *Game Balance* 第 10 章 Combat，英文 EPUB 内部位置为 `ops/xhtml/ch10.xhtml`，中文对照同路径。回查第 23 章和 Tynan Sylvester 的 *Designing Games* 第 3、5 章相关段落。按章只新增第 10 章。以下转述以书内小节定位，章内访谈只按书中转述使用，未另核访谈原件。

## 打几下与要作几次决定

*Game Balance* 第 10 章 What is Combat?、Feel vs. Solution 和 The Pillars of Combat 先问想让人感到什么，再从类型、时间规则、节奏、感受、参与者、成长和战斗所占比重限定方案。Time 里的 initiative 中译作「先攻顺序」，指决定行动次序的规则。Pacing 另谈快慢压力。有倒计时的回合也会催人，实时对局中也可能大部分准备都在交手前完成。

The Constraints of Combat 把全局长度、单次交战时长、频率、人数、命中次数放在一起。Number of Hits 建议先决定普通敌人预期要承受几击，再调武器和生命。The Variety of Combat 又提醒，若目标、敌人行为和结果都过于固定，重复攻击容易变成例行操作。书中提到伤害和生命浮动，也谈到射程、敌人组合、地形和行为变化。

[体验引擎第 5 章](../chapters/designing_games.md) `OEBPS/ch05.html` 的 Turn-Based Decision Pacing 从另一个角度解释相同现象。不限时回合允许玩家自行安排思考时间，但重复执行小决定仍会占用时间，选择过于庞大也会让人迟迟无法下手。

**我们的归纳。** 分别记经过几轮、实际结算几次、玩家能改写哪项结果。若设计目标是精确推演，可以保留固定伤害，改成有救援期限或有两个互相牵制的目标。加随机值会使计算失准，也可能损害本来想保留的计划感。课堂中的先手公式、救人题和四种等可能伤害组合是新增推导，不能把这些数值当作原书建议。

## 有应对手段和来得及用

第 10 章 The Feel of Combat 的 Clarity、The Timing 与 Variety of Counters（中译「应对手段的多样性」）共同强调识别行为、预判、地形和实际可执行的回应。格子场地要能移动到掩体，连续移动还要留出闪避时机。原书同时收录对过度解释的担忧。值得分辨的是，玩家在破解敌人套路，还是连自己为什么倒下都不知道。音效、镜头、命中表现也会影响对威力的判断，不能仅凭一句「武器弱」归因到伤害。

第 23 章 `ops/xhtml/ch23.xhtml` 的 Versatility、Unrestricted Ability to Change 与 Opportunity Costs 说明专用手段的组合价值依赖何时可换、切换耗时和此前放弃了什么。一背包合适的武器也可能没有一件来得及换上。

*Designing Games* 第 5 章 Information Balance 与 Ways to Hide Information 讨论信息多寡以及速度造成的信息不可用。第 3 章 `OEBPS/ch03.html` 的 Depth 和 Accessibility 把熟练者还有什么可学与新手能否开始有效游玩分开。早给提示可能使新手有机会应对，也可能拿掉读招的练习。

**我们的归纳。** 先分辨第一次能认出的时刻、实际输入时刻、角色可行动时刻和动作真正生效的时刻。课堂模型只处理可按住、持续格挡、可重叠等待的情形。若屏幕外仍有声音提示，不能把第一次出现在镜头里的时刻自动当作最早信号。换装、移动、以前一次行动预防危险也属于可研究的应对。

## 两次出手之间与两场仗之间

第 10 章 Variety of Behaviors 与 Calculating Player Power vs. Enemy Power 讨论如何通过差异化行为让玩家考虑应对顺序。章内引用 Dr. Cat 对敌人行为会诱发哪些玩家策略的看法。Melee vs. Ranged Combat 与 Managing for Degenerate Strategies 还提示，地形可能让某种打法在许多场合压过其他办法。若这种做法恰好有趣，可以围绕它重新设计变化。不能从使用频率高直接判定它有害。

Time Outside of Encounters 区分战后的恢复与对下一战的期待。Response to Player 还给出由玩家推进速度改变压力的例子。暂停射击可以留出横穿空地的时机，推迟下一波则可能留出整理装备和回味险胜的机会。「两名弩手」是我们的几何与时间推演，书中没有给出这些时长。

本轮未研究匹配、公平感的实际分布、联网延迟、自动难度调整或稳定的真人反应时间。图表展示规则结果，不证明玩家感受，也没有新增 AI 盲测结论。

## 打击反馈的实验

**[Kao 等 2024，CHI](https://people.csail.mit.edu/dkao/pdf/3613904.3642656.pdf)。** 1,699 人，自制动作 RPG，五种版本，先玩满 10 分钟再填问卷。「觉得自己能行」的平均分：普通 5.19，挥就放大 4.80，打中才放大 5.39。「好玩程度」依次是 5.23、5.12、5.55，但没有测出版本对好玩程度的直接影响，是经过好奇和胜任感间接起作用。光球挡住命中效果是作者看录像后的推测，没有单独验证。

**[Juul 与 Begy 2016](https://jesperjuul.net/text/juiciness.pdf)。** 46 名学生，朴素版对华丽版的消除游戏。华丽版评分 3.74 对 3.26（p=.20），得分 40,340 对 49,682（p=.12），都不显著。

**[Kao 2020](https://www.sciencedirect.com/science/article/pii/S1875952118300879)。** 3,018 人，特效分无、中、高、极端四档，中档和高档较好。只读了摘要，并对照了 2024 年论文的概述。「做三档来比」由此推出。

**延迟。** [Ivkovic 等 2015](https://dl.acm.org/doi/10.1145/2702123.2702432)的摘要说，41 毫秒的本地延迟就已明显影响射击瞄准。没有读全文，所以公共课没写这个数。

**宽容判定。** [《蔚蓝》开发者的帖子](https://threadreaderapp.com/thread/1238338574220546049.html)说明了离台起跳和提前按跳，并说不是他们首创。0.1 秒来自[公开源码](https://github.com/NoelFB/Celeste)里的 `JumpGraceTime`。停顿的说法来自[樱井政博视频的报道](https://upcomer.com/sakurai-starts-new-youtube-channel-sharing-game-development-secrets/)，没有看原视频。

## 怎样复算

在仓库根目录执行 `node research/combat/check.cjs`，仅需 Node.js。脚本从[教学页](../../common/topics/combat/lab.html)读取实际函数和滑块范围。

- 双方生命各 1–20、单击伤害各 1–10，三种顺序共 120,000 组。页面逐轮扣血，脚本用各自需要的命中次数复查每轮生命、出手和胜负。
- 认招 0–600、解锁 0–720 毫秒，每 10 毫秒一档，两种同刻优先级共 8,906 组。页面按两个时刻中的较晚者计算，脚本逐毫秒推进到举盾完成。所有输入均为教学假设。
- 另列[救人题](../../common/topics/combat/case.md)的合法操作次序，检查先后手、同时结算、生命门槛、减伤和一次抵消。复算[伤害浮动](../../common/topics/combat/model.md#加一点伤害值多少)的四种结果。
