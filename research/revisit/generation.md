# 每次不同，哪些东西一定得一样

[课程](../../common/topics/revisit/README.md) · [阅读进度](README.md) · [原书章节索引](../chapters/procedural_generation.md)

本次通读 *Procedural Generation in Game Design*，2017，英文第 3、11、13、14、15、17、20、23、25 章。位置均按 `OEBPS/xhtml/chapter章号.xhtml`，不补零。各章作者与署名专栏分别记录。下列设计建议是对照后的推论，作者报告的成效仅限其书中案例。

## 从地块到手工房间

**Liam Welton，第 3 章 Aesthetics in Procedural Generation。** Atmosphere in Sunless Sea、Establishing the Rules、图 3.1、Blurring the Boundaries、The Result。作者把生成器看作会严格执行规则、判断力却有限的合作者。为了既让人逐渐离开熟悉区域，又能积累经验，团队从 18×18 格改为 6×6 大块。36 块中 12 块定位，其余 24 块在五个区域内变化。中间地带隔开不合拍的风格，来回擦过边界不急着切音乐，天气可越过局部边界。手工逐块增添变体很费排错工夫，资料片转向在空地按可调密度放置装饰。格子少了反而可以少设相邻禁令。这个案例没给出所有地图都该放大的比例。

**Loren Schmidt，第 15 章 Generative Artwork。** Techniques、Perception of Intent、图 15.1–15.4。作者从机械绘图谈到对称、落笔方式与后处理。增加复杂度和提高表现质量可以分开。若只是增加建筑种类，同样可能看不出规划。先安排街区用途、建筑群，再到房子能给局部安排一个理由。Mark Mayers 署名 Procedural Art Case Study，图 15.5，讲 Desolus 的手工地形轮廓、侵蚀细化、树种、粒子与着色器。是资源与表达方式的选择，不保证自动节省工时。

**Kepa Auwae，第 23 章 Content Tools Case Study。** System Overview、Example Room、图 23.1–23.7。Wayward Souls 用分层图与调色表表达格子和实体，图层名关联出现机会、互斥、依附和触发行为。作者按底图、入口、柱子等变化、敌人说明一次组合。图 23.7 展示同房间在不同条件下的结果。重点在策划和美术能否轮流修改、直观看见条件影响，不要求沿用该文件格式。避免重复需另记用过的组合。

对照[原型最不能省的条件](../../common/topics/prototyping/model.md)，要试构图就保留形状与观察距离，要试推车就保留转角和障碍。把决定通行的门、作为路标的灯和纯装饰分开。若更换装饰会隐藏通行提示，就要升级为受保护的关系。Welton 反对费力维护大量手工变体，Auwae 则展示如何维护手工房。关键区别在于改动能否单独预览、复用和追错。

## 三种不同的保证

**Danny Day，第 11 章 Puzzles。** 由[先前节选](../discovery/deduction.md#走得通与知道该试什么)扩至整章。Puzzle-Spaces 按起点与终点的数量及对应关系讨论规模和深浅。这与解题步数、不同走法条数分开。Desired Outputs 与 Puzzle Generation Approaches 依次谈可解、按规则推进、确定性复现，以及随机起点、由终点逆推、启发式筛选与置换。只换符号可以扩大题库，仍可能被识破。扫雷例子也不能当成任意摆法都可无猜测推出的保证。

书中 Backward from Goal State 把逆推与只能沿一条路走联系得太紧。[两灯反例](../../common/topics/revisit/puzzle_solvability.md)里两种顺序都能点亮，逆推仅给出其中一条。若要求唯一解，先定义交换独立动作算不算另一种，再单独核。隐藏信息与不可逆动作也会改变玩家能否发现那条路。

Desktop Dungeons、Player Hope as a Resource 至 Conclusion。未探区域会为双方恢复，走路本身消耗机会。作者报告把强敌放远后测试胜率反降，解释为玩家越过弱敌找物品，提前耗掉恢复机会。之后尝试让低级敌人占住部分通道、把低级可用法术放近，另有进场准备机制。作者报告当时 500 张每日图每张至少有 32 人通过，未使用同样布置限制的关卡仍有抱怨。这些说明样本中有人通过，不能证明未来都可解，也未隔离每一项改动。

**Michael Cook，第 25 章 Generating Rules。** Mix and Match、Game Design 101、Throwing Out the Rulebook。先改参数或用对象、事件和效果拼出可执行的规则。让对象的功能由规则决定，可以得到未预想的搭配。若目标是消除，就先排除没有消除手段的版本。再用随机动作探查过快结束、从不受损等异常。随机试走提供线索，未通关不能证明无解。和 Day 对读可分出三种保证。写得出来的动作能否触发，触发后目标能否抵达，知道内部状态的程序能抵达时玩家凭什么选。最后一项仍要回到[可观察的线索](../../common/topics/discovery/patterns.md#让玩家自己想出办法)。

## 敌人有路可走以后

**Mark R. Johnson，第 13 章 Artificial Intelligence。** Unpredictability and Artificial Intelligence、Movement and Combat、Ambient Behavior、Emergent Phenomena。作者区分下得强与值得交手。随机选择能减少套路，也可能破坏玩家有意诱敌的空间。玩家记住残血时被追，未必有专门追残血的规则。随机地图要求检查角色能力与地形组合、战斗距离、撤退和日常活动的目标。Cogmind 举日常工作，NetHack 举简单行为和物品相互影响，说明意外组合也可能值得保留。这里的 AI 指游戏内角色行为。

**Wyatt Cheng，第 14 章 Procedural Enemy Waves。** 对照四组 Pseudocode、Commentary、Key Characteristics 与结论。定时波便于统一考核，但可能积压。清场触发隔开难点，可能诱发拖最后一人回复。随时间提高在场下限，需要另设计时、击败目标或生存结束。按上一波剩余总血量触发能调节重叠，较难据此比较玩家强弱。即便清场，资源和技能冷却未必重置，下一波仍可能受影响。

实现不能照抄示意伪码。第三种在遍历未来时刻时反复覆盖下限，过最后一档还可能未赋值。应先给初值，取当前已生效的最后一档。第四种须单独生成第一波，明确空波、剩余恰等于阈值、过线回血和末波结束。本课自行约定小于等于触发，与书中严格比较不同。对照[行为与出手机会](../../common/topics/combat/README.md)，相同血量仍可能有不同数量的敌人同时出招。

## 让变化有上下文

**Bronson Zgeb，第 17 章 Audio and Composition。** Sampling、Pitch、Implementation 与 Procedural Composition in Skipping Stones。采样和作曲分开。变速会同时影响音高和持续时间，跨度太大时要考虑更多样本。Beat 让石头碰水的事件排到合适节拍。Scale、Steps、Chords 与 Motif and Repetition 对音阶、移动方向、和弦及动机复现加限制。主声部以四次主石投掷组织，另一颗同时投出的石头可伴奏，不按所有触水次数一律分句。章末又强调作曲家制作的音色。对照[动作回执](../discovery/moments.md#按下去是已经办妥还是刚发出请求)，把音乐对拍和确认命中分开。表 17.1 的 A4 对应 440，但同一列 C 行为 523.25，不能照列直接当作从 C 起算的同一八度。练习只用节拍间隔，不沿用音高表或引擎接口。

**Harry Tuffs，第 20 章 Poetry Generation。** 从开篇三首短摘、词库音节到以题材和标题带动选词、句式与结尾反思。A House of Many Doors 把经历投入某类创作，词库区分同义、相关、同题材与偶尔跳出范围，句式还顾及上文。作者指出音节数未处理重音，并希望能把选题更多交给玩家。荒诞允许失手变成笑料。中文对白不照搬英语音步，采用试读与事实校对。书中对生成技术能力的时代性评价不外推。

回到 **Johnson 第 13 章 Conversations、Dialects、Conversation System 与 Conclusion**。Ultima Ratio Regum 把说法与可问话题分开，前者受文化、情绪等约束，后者随玩家接触世界而扩充。能被问不代表知道，允许角色不知道。对照[知情与换序](../../common/topics/order/README.md)，能变换称呼和节奏，不代表可以随机改变证词、承诺或是否已经送达。

[复算与局限](README.md#查阅前后)
