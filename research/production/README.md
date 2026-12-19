# 工期变短以后，凭什么说还在做同一个体验

2026-12-17 · [公共课](../../common/topics/production/README.md) · [章节索引](../chapters/README.md) · [进度](../README.md)

本次研究一个小功能的内部试玩。交付期突然减半，团队要决定删什么、先验证哪项未知、不同岗位怎样判断交出来的东西能用。书中观点按原文范围记录。雨天赛道的数字、排法和验收主张均为本库推演。

## 哪些要写死，哪些留给同事

**不同岗位对同一句话可能有不同理解。** 通读 Jesse Schell，[The Art of Game Design 第 3 版](../chapters/art_of_game_design.md)第 26 章 `ops/xhtml/C29_chapter26.xhtml`。The Secret of Successful Teamwork 中，作者回忆海盗游戏把镜头留给船，原本期待画人物的动画师后来改为设计船帆和桅杆受损的细节。这是作者的团队经验，不能据此认定删掉人物自然会提高质量。可借用的提问是「原本想靠人物表现的变化，现在谁能让玩家看见？」

Designing Together 提醒实际制作者会做很多细小决定，为不确定的细节留余地能让他们参与设计。Team Communication 的 Objectivity、Clarity、Persistence、Unity 则要求把分歧落在待解的问题上，说清具体交付，保留记录，约定眼下往哪走。结合第 27 章[文档的用途](../relationships/web.md#会上说的是一种可能谁把它写成了必然)，写成三种不同的话。

- 已决定，车手过岔口以前有机会知道干湿。
- 交给美术选择，只要实际车速下看得清，牌面造型可以换。
- 仍未确定，初次玩的人是否会把牌子当成值得换路的依据。

**换期限时，目标也可能需要重谈。** 通读 Michael Sellers，[Advanced Game Design: A Systems Approach](../chapters/systems_approach.md)第 11 章 `OEBPS/ch11.xhtml`。Product Vision、Product Development、Communication 讨论了共同方向、让执行者参与估时、及早说出坏消息和在条件变化时重新协调。Team Roles、Who Do You Need and When? 讲到探索期小团队与等待设计决定的代价。作者举的人员构成是例子。不能按岗位名推定每个项目的拍板权。

What Successful Teams Do 转述 Game Outcomes Project 的问卷，成功口径涉及收益、评价和团队内部目标。这里没有回查原始样本、问卷或分析。团队基础能力也可能同时影响沟通质量和结果。保留为检查分歧的线索，不从相关性估算某种流程能增加多少成功率。Schell 的团队故事也不能当成独立对照实验。

## 原型要做到多像成品

Sellers 第 12 章 `OEBPS/ch12.xhtml` 本次节选 Effective Game Prototyping 至 Move Fast and Throw It Away，以及 Phases of Production 到章末。提案和试玩方法等段落未通读，按节选记一次。

- Effective Game Prototyping、Clear Goals and Questions、Knowing the Intended Audience、Other Prototypes。作者对游戏原型要求至少一次交互，同时承认画面展示、技术模拟等可以回答别类问题。垂直切片能展示多层协作，但拿它推算剩余关卡只需简单复制，会漏掉后续设计变化。作者主张快速试验代码与产品分开。这里保留「问清试验的用途」，不把他的代码处理偏好写为所有项目的规定。
- Stage Gating、The Preproduction Phase、Features and Assets、The Project Plan。作者建议在阶段节点决定继续、改做或停止。功能和素材即使还会变，也要先列到能估算为止。近期细排，远期保留较粗的安排。书中讨论的首发最低要求比一次内部试玩广得多。
- The Production Phase、Production Analytics、The Alpha Milestone、Finishing Your Game。新提议仍要检查收益和成本，跟踪估时和实际完成的偏差，在阶段末重看余下风险。已花的钱不能单独说明值得继续。书中同时强调完成和适时结束，二者要结合是否仍有值得交付的体验判断。

**两条建议怎么同时用。** 一边让执行者保留发挥空间，一边列出可估的工作。路牌造型先不定，干湿两态、可读时机、交给谁、同一局读哪份状态要先定。若本次偏偏在测形状是否易认，就要把待比较的造型也列进本次范围。另见[最早会迫使别人返工的决定](../round3/choices.md#哪部分值得最早做出来)和[原型形式的限制](../evidence.md#原型与验证)。

## 怎样复算

仓库根目录执行 `node knowledge_base/design/research/production/check.cjs`。读取[排期页](../../common/topics/production/lab.html)逐日输出，按[题设](../../common/topics/production/case.md)独立核对岗位工作量、先后限制和工期下界。

设 P 是路况天数，R 是回放天数，C 是提示天数，G 是看台天数。中间至少要有 P + R 天给程序，至少要有 1 + C + G 天给美术。若必须等路况才做提示且确有提示，还至少要 P + C 天。取这些下界中的最大值，再加首尾两天。本例里美术能在等路况时先画看台，逐日排法可以达到下界。多人共用工具、任务不能中途换手、合并返工等都可能让这个算法失效。

每种目标枚举 3 种路况、4 种提示、回放有无、看台有无、两种交接，共 96 组设置。没有提示时两种交接实际相同，仍按设置计数。每个目标都有 10 组四天内完成。要让车手能根据干湿选路，其中只有 1 组保留题设条件。要试途中变天，四天内为 0 组，能满足条件的最短为六天。这里的「具备条件」只看有不同路况且决定前有对应提示，第二个目标还要求途中可能改变。没有模拟玩家、车辆或真实生产过程。不能当成项目估期、成功概率或试玩结果。

## 知识库起了什么作用

建设前查「工期减半，先砍哪个功能」未命中。旧库的[设计取舍](../../common/philosophy.md#把成本花在玩家在乎的差别上)和[原型范围](../round3/choices.md#哪部分值得最早做出来)能指出删掉什么会失去验证机会。还缺一个能分清「删了工作」「提前交付」和「还能回答原问题」的案例。

增补后用两对情形核查。只改提示的时机，同样四天，能试的内容不同。只改干湿样例何时交，美术工作量相同，交付从四天变五天。又保留了节奏游戏反例，防止把先删表现当成通则。原有检索把「项目路线图怎么排期」作为不应命中关卡路线的例子。新增[排期做多细](../../common/topics/production/case.md#项目路线图要把每天都排满吗)后，回归改为只命中制作排期，另保留路线图配色不推方法的反例。入口回归只查能否找到相关段落，演算只查题设。没有真人试玩、实际团队工时或 Agent 对照，暂不评价知识库对真实交付质量的增益。
