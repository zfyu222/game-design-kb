# 平衡目标的阅读依据

[研究索引](README.md) · [公共专题](../../common/topics/choices/balance_target.md)

## b1

The Foundations of Game Balance · [Game Balance](../chapters/game_balance.md) 第 1 章 · `ops/xhtml/ch01.xhtml`

Ian Schreiber、Brenda Romero，Kinds of Game Balance、Balance as Fairness 至 Main Quests A–D 的 Harmony 牌组。区分起点、策略、物件和成长。玩家能力跟上挑战、剧情和玩法推进顺畅，和对战双方机会相近需要不同证据。高手会利用偏差，也会像卡坦岛中拒绝和领先者交易那样抵消优势。作者把直觉、数学、小样试玩和大量记录并用。章末套牌是练习材料，没有在这里宣称验证了牌组。

## b2

Critical Vocabulary · [Game Balance](../chapters/game_balance.md) 第 2 章 · `ops/xhtml/ch02.xhtml`

同书，Critical Vocabulary、Solvability、Metagame 与 Sidequest 2.1。棋子位置相同，易位权仍可不同。可达状态、可见状态与完整状态要分开。规则确定也未必猜得到另一人的选择。先手足以打破表面对称。卡牌稀有度在全收集条件下未必构成代价，专门克制一张牌的牌可能把胜负提前到组牌时。先留下直觉判断再算，避免把事后解释当预见。

## b25

Intransitive Mechanics and Payoff Matrices · [Game Balance](../chapters/game_balance.md) 第 25 章 · `ops/xhtml/ch25.xhtml`

同书，Rock-Paper-Scissors、Game of Malkav、三人局至 Sidequests 25.1–3。混合策略对应长期期望。双方石头赢算双分时石、布、剪按 1∶2∶1 混合。三人三招各异算和时书中给出 3∶4∶3，若改为逐对相加，每个对手贡献可相加，前一配比又适用。不对称双分例的 1/12 是净分期望，不能直接换成多赢一局。格斗题血量变化后需重估收益。

复核 Game of Malkav 的两人零和假设。只追踪对纯招的最佳回应会漏掉对混合打法有用的招。按原表，书中列方概率 (10,0,12,0,7)/29 遇 P5 给行方 64/29，超过书中 9/29。书中行方 (0,43,0,32,0,12)/87 遇第四列只得 −62/87。两边都能单独改招获利。

另算一组，行方 (0,359,114,255,0,70)/798，列方 (0,201,224,219,154)/798。六行对该列分布的净分分别为 (−559,110,110,110,−460,110)/399。五列对该行分布给行方 (133,110,110,110,110)/399。最高与最低刚好碰在 110/399，故双方都无法单独改进。见[分数复算](verify.py)。这只验证原表，若治疗溢出或伤害会致死，须重建收益。
