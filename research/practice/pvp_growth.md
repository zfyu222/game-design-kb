# 对战成长的阅读依据

[研究索引](README.md) · [公共专题](../../common/topics/practice/pvp_growth.md)

## b12

Progression in PvP Games · [Game Balance](../chapters/game_balance.md) 第 12 章 · `ops/xhtml/ch12.xhtml`

Ian Schreiber 与 Brenda Romero，Power Curves、Game Length 至 Sidequest 12.2。作者借正和、负和、零和描述选定实力总量的变化，需另看领先者会否因领先而继续获益。卡坦的拒绝交易、赛车的追赶道具与跟车省油给人的可控感不同。Netrunner 的双方争夺各自占优的阶段长度。龟缩、围攻领先者、无望者决定胜负、出局后久等，应分开修。负反馈未必反复换领先者，例如每轮差距减半也能始终同一方领先。

## b14

Metagame Systems · [Game Balance](../chapters/game_balance.md) 第 14 章 · `ops/xhtml/ch14.xhtml`

同书，Harkness 到 Proving the System、Tournament and League Play、Sidequests 14.1–4。名次只排先后，实力分用于预测，累计积分还混有出勤。匹配越严，可能等得越久。预测偏差要分队友熟悉度、装备、选对手、掉线和保底看。三胜三负加连胜星仍能升段。用同一公式生成和预测胜负只能检查模型内部行为，另留真实对局核对。书中旧赛季作为例子。

核算两处。两人一场的单循环，N−1 是每人场数，全部共 N(N−1)/2 场。八人各打七场共 28 场，四桌同时打可排七轮。固定对手，无平局、没有其他加减分，赢加 X、输扣 Y，X、Y 非负且不同时为零，期望不涨不跌要求胜率为 Y/(X+Y)。[复核赛程与积分](../foundation/numbers.md#赛程)14.2 的对称奖惩仅改变每局赌注，不能阻止主动挑更弱的对手。

## g15

Massively Multiplayer Storytelling · [Game Writing: Narrative Skills for Videogames](../chapters/game_writing.md) 第 15 章 · `OEBPS/xhtml/chapter15.xhtml`

Richard A. Bartle，Sandboxes and Theme Parks、Phasing and Instancing、Expansions 与 Goals。预写的任务、根据反应调整的叙事和玩家事后讲出的经历可以共存。角色升级过快仍会卡在剧情前提，等级同步也可能拿掉原有按键。相位随个人进度改所见，副本把小队单独放到一份场景。老玩家亲历的历史对新人是背景。判断合作门槛须同时检查能力、地图和任务可见性。作者对沙盒长期优势的偏好、职业比例与流失解释不当作普遍结论。

## 匹配松紧的公开测试

动视 2024 年的匹配报告原文多次连接超时，没有读到，下面都来自转述：[Game Developer](https://www.gamedeveloper.com/design/deprioritizing-skill-based-matchmaking-turned-call-of-duty-into-the-bad-place)、[VGC](https://www.videogameschronicle.com/news/removing-skill-based-matchmaking-leads-to-a-drop-in-players-activision-study-suggests/)、[Charlie INTEL](https://www.charlieintel.com/call-of-duty/activision-explains-why-skill-based-matchmaking-remains-in-call-of-duty-333863/)。北美一半玩家参加，只是降低实力的权重，没有完全去掉。中低实力玩家的回访降了一个多百分点，幅度不大。团队死斗里，比分差 30 以上的对局在所有实力段都变多。报告还说，只保护最弱的四分之一也不够。

连败概率由本库计算：每局独立、胜率 50%，逐局推算「当前已连败几局」的分布，直到出现所需的连败。10、20、50 局内至少一次五连败分别是 10.9%、25.0%、55.2%，三连败分别是 50.8%、78.7%、98.3%。真实对局里状态会起伏，也不完全独立，实际连败可能更多。
