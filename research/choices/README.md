# 第 40–49 课的原书依据与核查

[研究进度](../README.md) · [公共课程](../../common/topics/choices/README.md) · [原书章表](../chapters/README.md)

2026-12-17。按英文主读本的编号章去重，新增通读 50 章。45 章由目录进入正文，M1、B2、B24、B25、S7 从节选补全，保留旧段落的定位。累计从 156 增至 206 章。本轮读英文 EPUB 正文、可提取的题注和章内练习，未逐幅核对图内文字，也未做完全部习题。新课按问题合并，每章下分列原书观点、例子和迁移时需留意的条件。

## 五十章分别去了哪里

D 为《体验引擎》，P 为《游戏设计中的程序化生成》，S 为《游戏设计艺术》，X 为 Advanced Game Design，M 为《游戏机制》，B 为《游戏平衡》，A 为《进阶游戏叙事工具箱》，G 为 Game Writing，W 为 Writing for Games。数字沿用各书章号。点章号可查原题、英文文件、论据和边界。

| 公共课 | 原书章节 | 新增通读 |
| --- | --- | ---: |
| 40 [系统优雅](../../common/topics/choices/elegance.md) | [D2](elegance.md#d2) · [P4](elegance.md#p4) · [S4](elegance.md#s4) · [X5](elegance.md#x5) · [M1](elegance.md#m1) · [M7](elegance.md#m7) | 6 |
| 41 [生成模型](../../common/topics/choices/generation_model.md) | [P10](generation_model.md#p10) · [P12](generation_model.md#p12) · [P26](generation_model.md#p26) | 3 |
| 42 [生成内容的表达](../../common/topics/choices/authorship.md) | [P16](authorship.md#p16) · [P18](authorship.md#p18) · [P27](authorship.md#p27) · [P5](authorship.md#p5) | 4 |
| 43 [平衡目标](../../common/topics/choices/balance_target.md) | [B1](balance_target.md#b1) · [B2](balance_target.md#b2) · [B25](balance_target.md#b25) | 3 |
| 44 [自动调参](../../common/topics/choices/autotuning.md) | [B24](autotuning.md#b24) · [B30](autotuning.md#b30) · [B31](autotuning.md#b31) · [P24](autotuning.md#p24) | 4 |
| 45 [游戏提案](../../common/topics/choices/pitch.md) | [S1](pitch.md#s1) · [S7](pitch.md#s7) · [S29](pitch.md#s29) · [S30](pitch.md#s30) · [S31](pitch.md#s31) | 5 |
| 46 [设计决策权](../../common/topics/choices/authority.md) | [D14](authority.md#d14) · [D15](authority.md#d15) · [A11](authority.md#a11) · [A13](authority.md#a13) · [A14](authority.md#a14) | 5 |
| 47 [目标受众](../../common/topics/choices/audience_fit.md) | [D10](audience_fit.md#d10) · [S32](audience_fit.md#s32) · [S33](audience_fit.md#s33) · [G10](audience_fit.md#g10) · [A2](audience_fit.md#a2) | 5 |
| 48 [可交互写作](../../common/topics/choices/playable_writing.md) | [W1](playable_writing.md#w1) · [W2](playable_writing.md#w2) · [W8](playable_writing.md#w8) · [W10](playable_writing.md#w10) · [W13](playable_writing.md#w13) · [W14](playable_writing.md#w14) · [G2](playable_writing.md#g2) · [A1](playable_writing.md#a1) | 8 |
| 49 [跨媒介改编](../../common/topics/choices/adaptation.md) | [A4](adaptation.md#a4) · [A5](adaptation.md#a5) · [A6](adaptation.md#a6) · [A7](adaptation.md#a7) · [S19](adaptation.md#s19) · [G11](adaptation.md#g11) · [W12](adaptation.md#w12) | 7 |

按书核数，D 4、P 9、S 9、X 1、M 2、B 6、A 9、G 3、W 7。P10 的英文目录与章首署名不同，见[冲突记录](generation_model.md#p10)。题注、练习和同一章在多处使用都不另计。

## 查阅前后

此前从[规则生成](../../common/topics/revisit/rule_generation.md)和[区域变化](../../common/topics/revisit/region_variation.md)能想到换地形、换招式，观察玩家是否改变路线。仍有个难题。去掉穿透后，玩家为什么还引敌人排队？合看 D2、P4、M7，走廊既方便一剑穿多人，又限制同一刻能围攻的人数。只删穿透看不出两者各起多少作用。第 40 课先让敌人这一轮不能出手，单看为了多打中人，是否值得多走一步。若多走一步没有代价，还得先加回代价。这个推断需要试玩。

第 49 课还有一处分歧。A6 让人找原作最打动人的地方，W12 追问原作默认谁能支配谁。把师姐让船当成必留情节，可以把绕路和追踪交给徒弟。若想让船家有主意，得让玩家听见他为何不肯载人，并检查绕路是否真能走。两种改法保护的体验不同。

## 可复查的数字

在知识库设计目录运行 `python -B research/choices/verify.py`。脚本只用标准库。

- [P4](elegance.md#p4) 枚举有放回抽取，指定两种同场的概率是 24/125。35 种无序组合不等可能。[P26](generation_model.md#p26) 重数序列后继，不把结尾接回开头。
- [B25](balance_target.md#b25) 按原收益表把删掉的招放回来，原解可被单方改进。用分数核对另一组候选策略的上下界都为 110/399。只验证此表的两人零和模型。
- [B24](autotuning.md#b24) 复算单侧概率与总体方差。[B31](autotuning.md#b31) 四颗公平独立六面骰，总和 13、14、15 分别有 140、146、140 种，合计 426/1296。另看格挡窗口的起点和两端。

## 检索复盘

在同一「设计」入口试九种说法。改动前只有「翻译完对话太长了」会给出结果，落在对话确认。改动后以下九句都能先到相应条目。引擎、排期、本地化直接到小节，避免先读完整篇。

| 原话 | 现在先读 |
| --- | --- |
| 技能加到十招怎么还是只用一招 | 系统优雅 |
| 自动调参出来的结果好玩吗 | 自动调参 |
| 有必要换引擎吗 | 引擎选型 |
| 发行商只给十分钟怎么讲 | 游戏提案 |
| 自己做的游戏卖给谁 | 目标受众 |
| 写了好多背景故事用不上 | 可交互写作 |
| 翻译完对话太长了 | 游戏本地化，保留对话确认作为次选 |
| 改编小说怎么让人自己玩 | 跨媒介改编 |
| 怎样给编剧排期 | 编剧排期 |

「双方属性相同，为什么先手必胜」仍优先查先攻顺序。见[回归检查](../test_route.py)。这些问法参与过规则修改，只能说明入口更容易找到。尚未验证陌生问题、真人学习效果或 AI 的交稿质量。后续独立评估沿用正常入口，由参与者自行决定是否查阅。
