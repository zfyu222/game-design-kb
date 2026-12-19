# 一次插话，怎么会变成下次拒绝的理由

[本轮研读](README.md) · [角色与个性](../chapters/procedural_generation.md)

**要做的决定。** 同伴听见一句冒犯朋友的话。玩家看见他皱眉了。下周玩家来请他帮忙，需要他记住什么？一条反感的数值可以改变他愿不愿开口。若还让他替朋友讨一个说法，就要能说出谁当着谁说过什么。若玩家能当场打圆场，再查这句话说出口之后，谁有机会改主意。

## 只换词还是连下一步也换

Emily Short 把 Description、Realization、Creation 分作描述、呈现、创建。描述能填充一群过路人的来历。给已有角色选当下要说的话、做的动作以及怎样表达，属于呈现。让系统拼出新人物，还得知道这些特征放在一起能否表现出来。

- 在 Versu 中，诗人 Brown 最初有一套华丽台词，反复听就像装饰。后来作者让他把事情越闹越大。玩家示好，他表现得格外热切，玩家拒绝，他会抱怨。另一个人物专对有地位的男性不客气，偏偏出场时周围多是有钱人，玩家很难看出他挑人。第一例改了人物反应，第二例还缺一个能看出差别的场合。
- 同一系统的纸牌演示里，两位跨时代的人物因共享话题而接上话，听着像后一位在挖苦前一位。作者没有给他这个意图。另一方面，若意见真的变了，Versu 除了改数字，也留下理由文字。人物评价对方时能回扣某次晚餐说个不停的经历。听起来接得好与确实记住了某件事，须分开检查。
- Short 报告，早期测试时两个老朋友优先彼此交谈，陌生的主角很难加入。团队增加与玩家交谈的权重，测试者反而说更真实。她还举出一个迁移失败的例子。短篇办公室闹剧需要当事人匆匆误会，摄政时期的长戏需要试探和确认。只缩放受辱的数值，改变不了人在下一步会不会先求证。

以上通读 *Procedural Generation in Game Design* 第 21 章 Characters and Personalities，英中 EPUB 均在 `OEBPS/xhtml/chapter21.xhtml`。依次见 Introduction，Creation 下的 Mechanically Significant、Easy to Communicate，Selecting Dialogue，Callbacks to Earlier Events（回扣先前的事件），Pitfalls 下的 Overgeneralization、Overrealism。中译选核。测试结果来自作者报告，没有独立样本或逐局记录。对短篇、只演一次的过客，原文也给纯文字表现留了位置。

## 生好友的气减五到底减了什么

McCoy 等人写的 Comme il Faut（CiF）能把三件经常写在一起的事拆开。以下按论文的模型和示例读。数值用于说明写法，不能当成已验证的平衡参数。

1. **关系与看法。** 同住又竞争可以同时成立。尊重是有方向的，一方对另一方为 30，反过来却可以是 85。生某个人的气也能是暂时的、有对象的状态。见 [Social Story Worlds With Comme il Faut，PDF 3／刊页 99，Traits and Statuses、Relationships and Networks](https://cs.uky.edu/~sgware/reading/papers/mccoy2014cif.pdf#page=3)。
2. **有无可能与有多想做。** 动作的先决条件（preconditions）决定是否允许，影响规则（influence rules）改变倾向。表 I 中，对朋友生气那一例，−5 是对友好互动意愿的负向影响。不能据此在好友关系上直接扣五点，也不能断定他一定拒绝。算完意愿，具体发生的交换和另行触发的规则才可能改变社会状态。见[论文 PDF 4／刊页 100，Social Exchanges](https://cs.uky.edu/~sgware/reading/papers/mccoy2014cif.pdf#page=4)与[PDF 7／刊页 103，表 I 和触发规则](https://cs.uky.edu/~sgware/reading/papers/mccoy2014cif.pdf#page=7)。
3. **有记录与谁知道。** 社会事实库（Social Facts Database，SFDB）能按时间、人物、作者标注的性质找往事，配合不同叙述角度的文字。文中明确设定所有人物立刻知道所有事件，不模拟秘密。隐瞒、误传和事后补证若会改变选择，直接借这种记录会让缺席者知道得太多。见[论文 PDF 5／刊页 101，Social Facts Database](https://cs.uky.edu/~sgware/reading/papers/mccoy2014cif.pdf#page=5)。

## 反复谈到一个话题就能算出何时离队吗

Josh Sawyer 回顾前作，有同伴插话时，场上的人像没听见。续作希望有人接话。设计者选定谁在哪些话题上有摩擦，发言人也可以是另一位同伴。皱眉或开口反驳都能让玩家看见端倪，接下来可以岔开话题、推波助澜或从中调解。没谈到，就可能没有那段发展。访谈举反复听过大约六次的说法，是想说明积累到冲突时玩家能想起往事。没有给出「同一话题六次必然离队」的规则。见[发售前 Game Informer 对 Sawyer 的访谈，2018 年 2 月，同伴系统问答](https://gameinformer.com/b/features/archive/2018/02/06/pillars-ii-director-interview)。

《永恒之柱 II》手册区分性情表现、阵营声望、同伴对主角和对彼此的态度。除在意的话题外，特定脚本事件如重要任务的解决方式也能影响态度。与阵营相处可能引发对质甚至离队。手册没有规定任一话题的通用阈值，也没说明每次重复问话如何计入。见[Deadfire Game Manual 第 13 章，PDF 51–52／书 100–101](https://s3.amazonaws.com/obsidian-media/deadfire/deadfire-game-manual.pdf#page=51)。访谈可查设计意图，手册可查告知玩家的规则。两者都不能代替指定版本的实机记录。

## 当场让朋友本人接一句

**自拟反例，未实测。** 甲当众讲朋友乙迟到的糗事，丙皱眉。乙说「我让他说的，下面轮到我讲他了」。丙放下挡住甲的手。只让乙晚到一分钟，丙没听到这句话，就先打断甲。两版中甲说的话一样，乙原先都准许了。分开的只有丙听到了什么。若丙认为拿人取笑在任何情况下都不妥，他仍可打断，但不能自称受乙所托。

再让丙全程都在，改成只有一个版本里丙昨天亲口答应过「在新生面前我会拦着你们」。今天台下坐着新生。丙即使听完澄清仍会拦。换成只有老友在场的第二轮，检验他有没有把承诺扩给所有人。后一组能拆开意愿与明文约定。若设计目标只是让玩家体会席间尴尬，留在第一次皱眉即可，不必把玩笑存一辈子。
