# 策划

[知识库首页](../README.md) · [新条目模板](../general/entry_template.md)

> **独立仓库说明（`game-design-kb`）**：本目录可作为跨项目中文游戏策划知识库独立使用，也可作为 Git submodule 挂载到游戏项目（如 `git submodule add https://github.com/zfyu222/game-design-kb.git knowledge_base/design`）。脱离宿主项目时，指向外层 `../`、`game/` 或 `.agents/` 的链接为可选宿主示例链接。
>
> - 离线阅读：直接用浏览器打开 [study.html](study.html)。
> - 按问题检索：在本目录运行 `python -B -X utf8 research/desk.py ask "问题原话" --task 设计 -n 3 --cases`（任务可选 `设计`、`评审`、`研究`）。
> - 结构与经验校验：`python -B -X utf8 research/check_index.py`、`python -B -X utf8 research/wiki.py check` 与 `python -B -X utf8 -m unittest discover -s research -p "test_*.py"`。

**查以前踩过的坑**　[经验索引与审核记录](research/wiki/index.md) · [资料更新与复查](research/wiki/README.md) · [三阶段计划](research/plan.md#策划Wiki三阶段计划)

## 策划知识库

**离线阅读**　[策划阅览室](study.html)涵盖 60 课，可以搜题、收藏、看练习与出处。Agent 按工作问题[查一段相关依据](research/reader/README.md)。

**从手上的问题开始**　[按问题选课](common/guide.md) · [四道换题练习](common/guide.md#自己试一次) · [赛车和钓鱼自学练习](common/practice.html) · [第 1–60 课目录](common/learn.md#按编号找课)。

**自学游戏策划**　从[十六个领域的知识地图](common/learn.md)开始。第一课用滑雪游戏讨论同一个现象的不同解释。接着学[关卡路线](common/topics/space/README.md)、[战斗中的先手与反制](common/topics/combat/README.md)和[交易与定价](common/topics/trade/README.md)。动手试试[调出手顺序](common/topics/combat/lab.html)、[安排跑商和送信](common/topics/trade/lab.html)，也可以[开三天面包店](common/topics/loops/lab.html)，看看[同一件事做十遍还在玩什么](common/topics/loops/README.md)。

**从一次失手看反馈与提示**　[输了以后，下一把改哪里](common/topics/loops/failure.md) · [武馆挡刀与渡口验牌](common/topics/loops/retry.html)。

**从一次过关看学习与成长**　[新手独练和朋友帮忙](common/topics/expertise/improvement.md) · [动手重算第三箭](common/topics/expertise/range.html)。

**从一个决定看策划怎么想**　[最后八拍，要不要替玩家弹完？](common/judgement.md) · [三条判断标准](common/philosophy.md) · [常驻摘要](common/core.md)。

**第 50–60 课**　[规则、制作与故事](common/topics/practice/README.md) · [经营一家小饭馆](common/topics/practice/system_boundary.md) · [怎样写家书](common/topics/practice/story_tools.md) · [13 部主读本的章节进度](research/chapters/README.md)。

**第 40–49 课**　[玩法、提案与改编](common/topics/choices/README.md) · [武馆里只教两招](common/topics/choices/elegance.md) · [过桥时学第三招](common/topics/agency/bridge.html) · [双人送餐练习](common/topics/choices/README.md#把三课用在同一件事上) · [逐章查原书](research/choices/README.md)。

**第 20–39 课**　[玩家为什么再来一局](common/topics/revisit/README.md) · [看懂签到簿](common/topics/revisit/return_reasons.md) · [算次日回访](common/topics/revisit/lab.html#visit) · [试两种冷却](common/topics/revisit/lab.html#turns) · [查夜市送药的坏局](common/topics/revisit/lab.html#market)。

**竹林挡箭练习**　[换箭序和试按键](common/topics/prototyping/lab.html#paper) · [中断后接着玩](common/topics/prototyping/lab.html#resume) · [换画面和声音](common/topics/prototyping/lab.html#mood)。[从第一课读起](common/topics/prototyping/README.md)。

**体验取舍练习**　[老松树下](common/topics/experience/lab.html)，玩家又绕回来了，什么时候才该指路？[比较三份设计委托](common/topics/experience/README.md)。

**数值练习**　[武馆试刀](common/topics/damage/lab.html)，木人只多 1 点血，为什么要换把刀？[看懂平均伤害、血量和还手次数](common/topics/damage/README.md)。

**策略练习**　[押镖过山](common/topics/strategy/lab.html)，把大道能送的货从八箱减到六箱，为什么镖师反倒可能更常走大道？[读懂对手怎样应变](common/topics/strategy/README.md)。

**试玩练习**　[小鸭过河](common/topics/playtest/lab.html)把提示提前了 12 秒。过关的多了，自己试的少了，要改回去吗？[看两种算法](common/topics/playtest/README.md)。

**制作练习**　[这条赛道从八天缩到四天](common/topics/production/lab.html)，删了两天的活，为什么交付日没变？[看懂工期和体验的取舍](common/topics/production/README.md)。

**界面练习**　[猫咪旅馆](common/topics/interface/lab.html)里，明明选了豆包，怎么最后是小白收到了毯子？[从一次误送学界面设计](common/topics/interface/README.md)。

**双人合作练习**　[三个码头](common/topics/coop/lab.html)里，岸上知道哪条路断了，船上知道哪儿水浅。两个人次次都能碰头，[谁在拿主意](common/topics/coop/README.md)？

**其他游戏的 Agent**　从[公共策划知识](common/README.md)按问题取用，采用各自项目的目标和事实。维护者查看[建设计划](research/plan.md)和[续读位置](research/README.md#下次从哪里继续)。

### CGame 应用与历次评估

[回雁镇 · 擂台前一晚](research/evaluations/town/play.html)　说书人借给你的醒木，送去客栈还是拿去补船？[试两处改稿](research/evaluations/town/retry.html) · [查库作用复盘](research/evaluations/town/README.md)

[袋口的红印](research/evaluations/clues/bag.html)　你会先自己查，还是让两个人当面说清楚？

[出手之前](research/evaluations/clues/try.html)　先想一想你会怎么办，再看客栈和渡口给的选项。[线索与选择复盘](research/evaluations/clues/README.md)

[雨停之前](research/evaluations/threads/rain.html)　跑堂的丢了三年工钱，女侠却说自己只劫了赃银。你信谁？[匿名挑稿](research/evaluations/threads/read.html) · [两件事怎么连起来](common/threads.md) · [查库效果](research/evaluations/threads/README.md)

[师弟的心事](project/sword_web.md)　林岚还想练剑，阿石却想退赛。今晚你先找谁？[双击试玩](research/evaluations/sword_web/play.cmd) · [网状叙事对照与查库复盘](research/evaluations/sword_web/README.md)

[师妹的木剑](project/camp_return.md)　明天就要上擂台了，师妹还接不住你这招。今晚怎么教她？[直接试玩](research/evaluations/camp_return/play.cmd)

[试玩两种风筝](research/evaluations/options/kites.html)　点三只风筝，试试把线编在一起，或让它们跟着节拍跳。[匿名挑稿](research/evaluations/options/read.html) · [多想一个点子和自己查库各帮了什么](research/evaluations/options/README.md)

[守夜和点歌](research/evaluations/gesture/read.html)　阿榆在等木板响，阿常在等你接唱。先挑一份想玩的，再看[人物写法有没有帮上忙](research/evaluations/gesture/README.md)。

[画像与赛船，哪篇想玩，哪篇能接着写？](research/evaluations/retake/read.html)　拿同一份初稿试改，分开选两次。[知识库作用复盘](research/evaluations/retake/README.md)

[试着给排戏和浅水路段选稿](research/evaluations/openbook/read.html)　先读匿名稿，再看作者实际查了哪些资料。[知识库的作用](research/evaluations/openbook/evidence.md)

[第二声就松手](project/last_ferry/index.html)　你答应新船长准点松缆。赶不上船的偏偏是她父亲。[三种做法与制作建议](project/last_ferry.md) · [任务太平时怎么改](common/invention.md)

[火熄以前](research/evaluations/lamp/play.html)里，先把灯借给船工，再去问郎中，第二天还有你的船位吗？[照稿自查](research/rehearse.md) · [改稿与回放结果](research/evaluations/lamp/README.md)

[先捡到哨，再问是谁的](project/early.md)可以在营地副本里直接试玩。再看[四份改稿为什么都让键盘玩家卡住](research/evaluations/early/README.md)。

拿到新需求时，先核对[项目目标](#游戏设计目标)与[常驻摘要](common/core.md)。遇到争议，可以[用需求原话找方法](research/routing.md)或看[八种思路](common/thinking.md)。[项目经验](project/experience.md)记录了哪项实测会改变任务设计。改版效果见[同题对照](research/evaluations/transfer/README.md)。

[小河镇的白名单](research/evaluations/correction/read.html)可以自己审一次支线，试试哪种验收会放过写错的规则。再看[合并修订示例](research/evaluations/correction/revised.md)与[同稿纠错评估](research/evaluations/correction/README.md)。

[只有半天，先改什么？](research/evaluations/diagnosis/read.html) 看三张制作便签，匿名挑选你愿意发给团队的建议。[两种模型的对照结果](research/evaluations/diagnosis/README.md)分别记了找出的问题和评审愿意采纳的改动。

[走错一步还能救吗？](research/evaluations/systems/lab.html) 自己走一次棋盘，或切到双色印章调概率。[跨模型对照](research/evaluations/systems/README.md)记录了 Codex 和 DeepSeek Flash 各自在有、无策划材料时的表现。

[敲一声钟试试](research/evaluations/timing/bell.html)，或者[看看寄给阿满娘的画](research/evaluations/timing/portrait.html)。[同稿改写对照](research/evaluations/timing/README.md)记录了创作前后给同一段提醒的效果。

[营地散伙饭](project/supper.md)有两个可以直接玩的短故事。也可以先[匿名挑两篇](research/evaluations/supper/reader.html)，看看你最想玩哪一个。

想看看改一条规则会让谁改主意，打开[老杜的面盆和小满的署名](research/evaluations/rewrite/compare.html)。[两位评审的盲读记录](research/evaluations/rewrite/README.md)说明十二份改稿分别保住了什么。

想先看能拿来做什么，打开[六个进城任务例子](common/quick.md)，或者直接[试试谁肯借车](research/evaluations/pilot/borrow.html)。想看一次实际改稿，可以在营地里[给妹妹寄信](project/letter.md)，再看[八份稿子分别漏了什么](research/evaluations/fieldtest/README.md)。

做设计时，先读下方的游戏设计目标和[策划常驻摘要](common/core.md)。根据问题查阅[公共策划知识](common/README.md)和[CGame 项目知识](project/README.md)。

建设或维护知识库时，先读[建设纲领](charter.md)，再查看[研究计划与进度](research/README.md)。查概念用[中英术语表](common/glossary.md)，核实依据用[专长与检定研究](research/expertise/README.md)、[角色与关系研究](research/relationships/README.md)、[资源与成长研究](research/resources/README.md)、[线索与发现研究](research/discovery/README.md)、[任务换序研究](research/order/README.md)、[第三轮研读](research/round3/README.md)、[第二轮研读](research/deep/README.md)、[首轮节选](research/evidence.md)和[原版章节索引](research/chapters/README.md)。

从设计问题找材料。要判断[玩家有没有真正的选择](common/topics/agency/README.md)，先看他原本想做什么。要处理[网状叙事里的换序、缺席和重访](common/topics/order/README.md)，从下一步由谁来办、还有没有办法办成查起。项目内的[双路线排演](project/whistle_routes.md)可用来试一遍这两种判断。遇到「支线没人走」或「提示已经写了」时，先查[玩家什么时候知道还有别的路](common/topics/discovery/README.md)。第一次来试玩的人只看[《换岗之前》初见页](project/whistle/trial.html)，以免先从排演说明里读到答案。

遇到两处任务共用人手、成长点花错以后才发现无解，先查[现在花掉，以后还有路吗](common/topics/resources/README.md)。[最后两块渡板](project/ferry.md)试写昨夜的决定怎样改变今天能为谁办事，可直接[排一次班](project/ferry/index.html)。

两人同样知情却不肯做同一件事，先看[角色、关系和往事](common/topics/relationships/README.md)。写到另一位编剧要接手，查[许可和承诺怎样分开](common/topics/relationships/patterns.md#留给下一位编剧的几句话)。在[再留一盏灯](project/return.md)里[试走一周后的渡口](project/return/index.html)，可以把这一局交给同事接写。

碰到角色构筑、技能检定和失败代价，查[玩家因此能多做什么](common/topics/expertise/README.md)。两人都能过，换成[同一次失手](common/topics/expertise/patterns.md#把同一次失手往下走)，看谁还保得住另一件事。在[帮阿棠拓字](project/tide.md)里，可以[换一门手艺](project/tide/index.html)，再去掉运气，看旧匾、换班和昨夜听到的一句话如何改变同伴能做的事。

项目内三类 Skill 分工如下。构思新方案用[游戏策划](../../.agents/skills/cgame-design/SKILL.md)，检查现有设计用[游戏设计评审](../../.agents/skills/cgame-design-review/SKILL.md)，查证一项主张或维护条目用[策划知识研究](../../.agents/skills/cgame-design-research/SKILL.md)。只取与手上工作相关的部分。

## 游戏设计目标

我们希望做一款以**网状叙事**和**玩家选择的自由度**为核心的 CRPG。

### 网状叙事

人物、任务和事件彼此牵连。玩家在一段故事里做出的决定，可能改变另一段故事中人物的命运。即使不同的道路再次交汇，过去的选择仍会影响谁愿意伸出援手、哪些路还走得通。

### 玩家选择的自由度

玩家能按自己对角色的理解，决定追求什么、相信谁、用什么方式达成目的，以及愿意为此付出什么代价。面对同样的处境，持不同立场的玩家都能找到符合自己信念的行动方式，并在后续经历中看见自己的决定如何改变人物关系和故事走向。

## 当前玩法

玩家在暮松营地自由移动，依据人物头顶标记和左上角目标完成委托。现阶段交互只有移动、交谈、拾取和交还。游戏中没有背包界面，铜哨是否持有由任务阶段表示。

| 任务 | 区域 | 发起人 | 状态 |
| --- | --- | --- | --- |
| [林间哨声](forest_whistle.md) | 暮松营地 | 斥候林岚 | 已实现，单结局 |

## 编写新任务

先写玩家想达成的目标，列出每一步的前置条件、行动、反馈和下一阶段。分支要说明能否反悔和再次交互时的反应。将任务放入上表，并为关键状态提供可重现的验收步骤。

待确认的设计问题包括是否允许提前取得任务物品，以及是否允许拒绝委托。现有任务的处理方式只适用于当前原型。
