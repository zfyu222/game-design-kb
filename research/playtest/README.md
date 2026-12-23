# 过关率上升之后，要不要把提示调晚

2026-12-17 · [公共课](../../common/topics/playtest/README.md) · [纸面练习](../../common/topics/playtest/case.md) · [进度](../README.md)

**决策**　两组新手留给自己动手的时间不同。可以同时报告按各版规则先试过的人数、开头相同时间内动过手的人数。前者有助于考察设计实际留出的探索机会，后者能查开局行为。都不足以把差异解释成意愿变化。以下的时间范围、例题和试验安排是本库推论。

## 主持人什么时候开口

Michael Sellers，[*Advanced Game Design: A Systems Approach*](../chapters/systems_approach.md)，2018，英文 EPUB `OEBPS/ch12.xhtml`。本次从第 12 章 Effective Playtesting 连续读到 Analyzing Feedback，止于 Phases of Production 之前。与[制作实践](../production/README.md#原型要做到多像成品)合计仍为节选。

- Goals for Your Playtests、Who Playtests Your Game? 把理解、投入和界面使用分开。见过一次就失去了第一次接触的条件。复玩能回答学过以后是否更顺。团队和熟人适合走粗样，目标玩家的初见另找人。
- Writing a Script、Creating a Survey、Final Checks 强调统一说明、可中止和自愿回答。先排一遍主持流程。问卷围绕本次决定，给正反两种评价留位置。请人指着画面讲下一步，可听出他以为哪些操作有用。
- Running a Playtest、Finishing Up the Playtest、Testing Methods 对照安静观察、指定任务与自由探索、由人代替程序回应和 Thinking Aloud。Sellers 提醒边玩边说可能拖累操作表现，尤其在忙于输入和判断时。局后听第一反应，再问具体经过。
- Analyzing Feedback 建议及时记下印象，跨人、跨版本寻找共通困难。保留负面反馈，先查玩家提议背后的问题。作者讲到有人嫌海盗游戏的探索拖时间，设计者因而把重点移到海战。这是作者的设计事例，不能据此推断所有慢段都该删。

[Fullerton 第 9 章已核页码](../discovery/playtest.md#第一次追问改变了什么)中，Play Session 鼓励说出想法，图 9.10 甚至保留局中追问。与 Sellers 给出的少说话建议一起看，问题在于这轮究竟要看手上能否跟得上，还是听出他以为按钮有什么用。Wixon 区分玩家求助、游戏自动提示和观察员介入。我们据此给[主持稿](../../common/topics/playtest/patterns.md)加上谁先开口和时间，保留自动提示之后的实际过关记录。

## 一个人卡住要不要改

Ian Schreiber、Brenda Romero，[*Game Balance*](../chapters/game_balance.md)，英文第 1 版，2022，`ops/xhtml/ch24.xhtml`。本次核对 Case Study: A Tutorial Level、Outliers、Common Mistakes 下 Sample Size 到 Correlation and Causality 的正文，含 Miscalculation。保留节选。未读全章和统计检验部分，不采用原图做数值练习。

- 教学关案例中，平均用时达到目标仍可能有人跳过对白。作者建议另量阅读时间来区分原因。原文先报均值 5、中位数 6，后文有一句把高低关系说反了。本课只采用「另查可区分解释的行为」这一点。
- Outliers 在研究典型玩法与极端情况时给出不同取舍，极快或极慢都值得追查。和 Sellers 找共同困难的建议放一起看，常见程度与能否复现要分开。我们给出的边界是能重现的死角可先修，单次长停留不足以砍玩法。
- Sample Size、Sample Bias 提醒检查人数和来源，Programming、Miscalculation 建议回到原始数据，用人工计数等办法独立核对。Correlation and Causality 提出胜者常买某建筑也可能是领先才有条件买，或受第三件事影响。对应本题，没见过灯的人可能只是更早过关，直接比两群人会把过关快慢带进分组。

复用[第 13、15、24 章原记录](../discovery/metrics.md#哪些依据能支持这些比较)。按原分组留住未过关者，另看哪些人实际接触过提示。新版第 8 秒后的动作已经发生在提示之下，改一条统计界线无法推算晚提示时这些人会怎样做。

## 几个人够用

[Nielsen 的总结](https://www.nngroup.com/articles/why-you-only-need-to-test-with-5-users/)说第一轮 5 人能找到约 85% 的可用性问题，前提是平均每人碰到 31% 的问题。1993 年的原论文没有读。[Medlock 等 2002](https://www.jpattonassociates.com/wp-content/uploads/2015/04/rite_method.pdf)记录了《帝国时代 II》教学关的边测边改，16 名没玩过即时战略的人，31 个问题修了 30 个，也用同一个 31% 估算发现机会。它是作者自评，没有对照组。

公共课的概率都是本库用二项分布算的。至少一人碰到为 1 −（1 − p）ⁿ。半数人做不到时，5 人里 0 或 1 人没做到为 6/32 ≈ 18.8%。两成人做不到时，3 人以上没做到约 5.8%，加上「2 人再测 5 人、合计 4 人以上」约 11.2%。两版过关率同为 75%、各 8 人，相差 2 人以上约 38.1%。

这些依据来自软件易用性测试，「问题」指用不明白，不是「不好玩」。没有找到判断好不好玩需要几个人的研究。

## 没理会太难了的案例

[《TumbleSeed》开发者复盘](https://aeiowu.com/writing/tumbleseed/)。到达比例依次是丛林 41%、沙漠 8.3%、雪地 1.8%、山顶 0.8%、通关 0.2%。上线前朋友的反馈、当时忙于赶工、事后对原因的判断，都是作者自述，没有对照组。上线后的流失还可能有别的原因，不能据此推断「上线前多试玩就能避免」。

## 怎样复算

在仓库根目录运行 `node research/playtest/check.cjs`。脚本将[表格](../../common/topics/playtest/case.md)和[交互页](../../common/topics/playtest/lab.html)逐人比对，再按预先列出的编号核对四种计数。新 3 只剩过关时间时，枚举第 0 到 18 秒的整数作为可能的首次转动，核对上下限。时间相同时先亮灯，第 45 秒过关有效。「无」只用于完整观察到结束的记录，提前退出不该照搬。

练习假设两批人都能从第 0 秒操作，提示准时、无其他人干预。真实项目应查实际显示与收到帮助的时刻。演算没有模拟人会怎样改变做法，未测真人、教学效果或长期记忆。

## 知识库起了什么作用

- 维护前用「过关的人更多了，主动尝试的人反而少了」走研究入口，没有命中。手动查到[已有的机会计数](../../common/topics/discovery/patterns.md#先数一次真实的机会)和[初见记录](../discovery/playtest.md)，据此保留未过关者、拆开主动求助和系统提示。已有条目没直接讲两个版本给的时间不同如何解释。
- 补读后加入两种时间比较和缺一笔时的上下限。反例是[打鼓](../../common/topics/playtest/case.md#换成打鼓)，抢在提示前动手可能损害合作。只把「多尝试」写成通用目标会误导。
- [入口回归](../test_route.py)保留旧的成功率问法，新增自然问法和英文定位。第一次加上「新版」后，受益人数排到了前面。现在当通用计数只命中版本词、且明确问到本课情形时，优先返回试玩判断。用原句和加上「新版」的问法复查，两者均首推本课。只检查能否查到相关判断。本轮没有安排 AI 分组对照。下一次拿真实试玩资料使用时，重点看是否因此改变下一轮的招募、主持方式或要记录的动作。
