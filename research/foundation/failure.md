# 失手之后，玩家凭什么改变下一次行动

[公共课](../../common/topics/loops/failure.md) · [武馆与渡口](../../common/topics/loops/retry.html) · [复算](retry.cjs) · [进度](../README.md)

2026-12-17。定向回查五部英文原书的六个编号章。下述小节只作本题的交叉核查，通读和整章复核计数保持原样。两个练习均为自拟，尚未采集玩家表现。

## 原书支持哪些判断

| 位置 | 作者的判断或例子 | 本课用法与边界 |
| --- | --- | --- |
| Sellers，[Advanced Game Design 第 4 章](../chapters/systems_approach.md)，Interactive Loops: Building the Player’s Mental Model，图 4.4 | 从意图和行动，经游戏处理、状态变化、反馈，回到玩家更新理解 | 分开查输入到达、动作生效、画面表现和本人下一步。记录中有按键不能证明人看见了角色抬手 |
| Schell，[The Art of Game Design 第 15 章](../chapters/art_of_game_design.md)，透镜 63，Feedback | 按玩家此刻的目标和想知道的事判断该反馈什么，也考虑当时的感受 | 练读刀时给出动作差别。练跟拍时可以明确报拍。逐拍表用于核规则，不能据此决定正式界面要显示几格 |
| Sylvester，[Designing Games 第 5 章](../chapters/designing_games.md)，Information Starvation | 看不到必要信息会破坏预测，作者也举出某些游戏有意保留大量未知 | 隐藏验牌规则能留出推理。连是否验过都藏起来，玩家就难以解释一次拒绝。若目标已经改成碰运气，评价标准也会变 |
| Schell，[The Art of Game Design 第 14 章](../chapters/art_of_game_design.md)，Puzzle Principle #8 和 #9 | 作者认为提示能在准备放弃时重新引起兴趣，也主张让认真想过又卡住的人有机会看到答案 | 区分希望自己想出验证办法和希望尽快继续的人。允许查答案，别把看完演示后答对当作独立发现 |
| Schreiber 与 Romero，[Game Balance 第 11 章](../chapters/game_balance.md)，Desire for Mastery → Difficulty/Complexity Loop → Player Skill | 从安全尝试，到单独练习，再到和先前本领组合，是作者举出的一种安排 | 先固定落刀时间分清按早按晚，再把收招放回来。熟练后换停顿验证。没有指定真实反应时间或失败次数 |
| Dennis Wixon，收在 Fullerton [Game Design Workshop 第 9 章](../chapters/game_design_workshop.md)，Metrics in Game Design，PDF 353／书 320 | 玩家请求、观察者主动提示和系统自动介入会产生不同记录，是否求助与多久才求助都能记 | 问玩家“你觉得门认颜色吗”本身就可能给出猜法。要看独立推理，先记录他在提问前已经试过什么 |

**这里最容易混在一起的两件事**是告诉玩家刚才发生了什么，和替他指定下一步。可以立即确认“黑方牌验过，门没开”，把提示如何选牌留到玩家想要时。若玩家想的是快送药，知道哪块牌一定能过已经很有用。

## 复算武馆与渡口

在仓库根目录运行 `node research/foundation/retry.cjs`。网页把一次按键安排在第四至第八拍。假设指令在按键那一拍送到，不缓存，最早允许抬手的当拍即可接受。设第 p 拍起手，接下来的 p+1 和 p+2 两拍有效。要接住第八拍，只有第六、七拍可以起手。画面第九、十拍表示动作若未被打断的安排。

| 最早能抬手 | 第四拍按 | 第五拍按 | 第六拍按 | 第七拍按 | 第八拍按 |
| --- | --- | --- | --- | --- | --- |
| 第四拍 | 早 | 早 | 挡住 | 挡住 | 晚 |
| 第七拍 | 被上一拳占用 | 被上一拳占用 | 被上一拳占用 | 挡住 | 晚 |
| 第八拍 | 来不及 | 来不及 | 来不及 | 来不及 | 来不及 |

最后一行第八拍前的按键同样被上一拳占用。页面优先提示整段都没有可行时机，逐拍表仍保留先前的按键。若只报“等收拳再按”，得到的是正确的局部事实和行不通的建议。把刀延到第九拍后，第八拍起手就能挡住，这是检查无解判断是否随条件更新的反例。若采用[按住等候的规则](../../common/topics/combat/model.md#看见了为什么还挡不住)，另算。

| 试牌 | 只认白 | 只认圆 | 一定能送到 | 一次就能分清 |
| --- | --- | --- | --- | --- |
| 黑方 | 不开 | 不开 | 否 | 否 |
| 白圆 | 开 | 开 | 是 | 否 |
| 黑圆 | 不开 | 开 | 否 | 是 |
| 白方 | 开 | 不开 | 否 | 是 |

表中两种解释互斥且穷尽，验牌不会随机出错。第一次黑方未开在两种解释下都成立。网页每次选牌比较两个假设，不从前一次点击累积。浏览器在 320、375、1000 像素宽度下分别检查 15 种按键组合与 8 种令牌目标组合，含键盘移动、回看和收起答案。没有测真人动作时延、提示是否好懂或何时愿意求助。

## 玩家怪谁的研究

[Juul 2009](https://jesperjuul.net/text/fearoffailing/)。85 人在线玩同一个小游戏后填问卷，其中 73 人是男性。比较丢过命的人，归因「我犯了错」的打分高于「游戏太难」（p<0.016）。选「运气不好」和「我不擅长」的人太少，没有纳入比较。输过几次再通关的人打分最高，但三类表现合起来只接近显著（p=0.06）。没有随机分组，也没有测是否重试。

「快速重试能让人立刻改正上一次的尝试」来自 [Sylvester 第 3 章](../deep/experience.md#挑战与学习)。没有找到「重试更快，玩家就多玩几把」的对照实验。

## 惩罚叠加的案例

《流放之路 2》的四项惩罚和开发者的说法见 [PC Gamer 2025-01-14](https://www.pcgamer.com/games/strategy/path-of-exile-2-devs-acknowledge-the-endgame-is-too-severe-but-are-sticking-to-their-guns-because-the-whole-death-actually-mattering-thing-is-actually-important/)。Mark Roberts 承认惩罚项太多，Jonathan Rogers 坚持死亡要有分量。0.2.0 版的 6 次机会和词缀减少次数见[官方补丁说明](https://www.pathofexile.com/forum/view-thread/3740562)。「四样」的分法是本库归纳。没有找到改动前后的留存数据。

## 死了也有收获的案例

《哈迪斯》「神之模式」的数字、不做普通简单模式的理由，以及「未必能搬走」的提醒，都来自创意总监 Greg Kasavin 受访，[Inverse 2021-08-11](https://www.inverse.com/gaming/hades-god-mode-interview)。他说叙事也为减轻失败的刺痛服务。没有找到它影响重试率或留存的公开数据。

## 检索复盘

按建设入口查纲领和进度，先读[信息与预期](../../common/principles/expectation.md)、[界面](../../common/topics/interface/README.md)、[学习迁移](../../common/topics/loops/patterns.md#怎么判断玩家真的学会了)和[让玩家自己想办法](../../common/topics/discovery/patterns.md#让玩家自己想出办法)。原有格挡稿按住即可等待，无法解释提前收手。新稿在同一次失败中区分改按键和改前一拳。原有解谜稿强调让玩家亲自验证，这次把同一块牌对送药与查规则的价值分开计算。

十二句定向问题中，原先十一句没找到专题，一句“明明按了格挡，怎么还挨打”能找到既有格挡规则。调整后，五句先查失败反馈，四句查出手复盘，三句查解谜提示。旧格挡仍保留在相关结果。初次把“试错记录”列为解谜提示的别名，导致单查“试错”出现歧义，已改回[重试](../../common/topics/expertise/model.md#第二次为什么有用)。[检索回归](../test_route.py)保留按键无反应、推理和反馈回路的相邻问法。原话用于修改规则，未做独立交稿的知识库增益对照。
