# 自动调参的阅读依据

[研究索引](README.md) · [公共专题](../../common/topics/choices/autotuning.md)

## b24

Statistics · [Game Balance](../chapters/game_balance.md) 第 24 章 · `ops/xhtml/ch24.xhtml`

Schreiber 与 Romero，A Tutorial Level、The Z Test、Anscombe’s Quartet 至两道 Sidequests。均值、中位数和分散程度提示该找哪些录像。分布、异常点、样本来源、事件漏记和共同原因都能改解释。工厂与获胜例还需问领先者是否更买得起工厂。

校正三处。按章内把旧均值和标准差视为已知、均值服从正态的假设，z=−2/3，单侧约 0.2525 指零假设下出现这么低或更低均值的概率，不能反推改动有效的概率是 75%。两组都靠抽样时还需计入旧组误差。零线性相关仍可能有确定关系，如 −1、0、1 与各自平方。均匀取 2 到 12 的总体标准差为 √10，约 3.16。

## b30

Advanced Formatting · [Game Balance](../chapters/game_balance.md) 第 30 章 · `ops/xhtml/ch30.xhtml`

同书，Merge Cells 到 Sidequests 30.1–3。以卡牌收益减成本为例，拆出可核验的小计，将输入和计算分开，冻结名称与表头。偏离目标多少用有正负号的数值表达，渐变中点可定为零。整行一起排序，保留标识。显示为整数的 1.4 乘十仍是 14。表格也可当格纸试排关卡、界面。迁移到试按表，显示精度和实际判定精度要分开。

## b31

Math Functions · [Game Balance](../chapters/game_balance.md) 第 31 章 · `ops/xhtml/ch31.xhtml`

同书，Pseudorandom、Statistical、Conditional Functions，Monte Carlo vs. Brute Force 到 Sidequest 31.2。两骰相加要两次抽样，一骰翻倍永远掷不出七。小空间按编号取商和余数，能列全就先算确数，非等可能结果需加权。随机列重算会变，比较前保存输入。均值可能跳过空格，分开记失败、退出和缺记录。用四骰总和 13–15 的练习核对枚举，见[脚本](verify.py)。

## p24

Automated Game Tuning · [Procedural Generation in Game Design](../chapters/procedural_generation.md) 第 24 章 · `OEBPS/xhtml/chapter24.xhtml`

Aaron Isaksen，图 24.1–24.10。选参数、生成、模拟、分析和可视化。固定技巧水平，引入按键时间误差和最短间隔，每轮重新生成障碍。达到 20 分停跑，观察低分、封顶和分布。跳速与重力联动，搜寻差异还能找到急按后长飘的 Frisbee Bird。模型简化了疲劳、学习和速度对精度的影响。强脚本也会错，失败不能证明无解。公共课固定同批输入比较再换样本是我们的建议。
