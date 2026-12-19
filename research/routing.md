# 用需求中的原话找资料

[八题对照](evaluations/hybrid/README.md)显示，改写问题时容易漏掉关键限制。比如问“翻滚到第 8 帧才接收按键，第 9 帧挨打，举盾要两帧，怎么改”，比只说“飞刀预警机制”多保留了决定能否挡住的条件。[Hydrogen 新八题对照](evaluations/hydrogen_rewrite/README.md)进一步表明，放任自主判断是否查阅时强模型会在 6/8 题里跳过查库，而查库后 8/8 命中核心条目且相对闭卷取得 5 胜 3 平；同时只读 1 页会漏掉同在前三的互补条目。因此三个 Skill 现已调整为**鼓励先做一次低成本查库而非强制**：涉及多分支顺序、知情边界、定价/本金门槛、波次/生成验收、试玩归因或选项取舍时建议先查再写（纯措辞微调或已有明确定案时可跳过），命中互补角度时按需打开 1–2 篇原文，确认够用或无关即停。

游戏策划、设计评审、策划研究统一使用 [desk.py](desk.py) 的 ask 命令。从项目根目录运行 `python -B -X utf8 knowledge_base/design/research/desk.py ask "问题原话" --task 设计 -n 3 --cases`。按工作选择 `设计`、`评审` 或 `研究`。如果已有足够依据，无需重复查。

**默认使用本地混合检索。** 用术语、课程、正文用词和 BGE-small-zh-v1.5 的段落及页面简介相似度选出十二页，再用 Qwen3-Reranker-0.6B 比较摘录。采用[本地对照](semantic/local/README.md)中的 expanded 加首项保护。原查找第一条若没进前三，替换第三条。默认展示三条，`-n 1` 或 `-n 2` 截取靠前结果，可能看不到保护项。没有设固定拒答门槛，先看问题是否相关，再打开原文核对。输入确切课号、术语 ID 或完整术语时直接定位。

模型和公共向量缓存在本机，按[本地环境说明](semantic/local/README.md#如何在本机试查)安装。十二页方案需要 BGE 环境和 Qwen 重排模型两者。命令不自动下载模型、安装依赖或上传查询。环境不可用或运行失败时会在标准错误说明退回原因，继续按术语和课程查找。加 `--classic` 可直接用旧入口。另有[在线研究工具](semantic/rerank/README.md#怎样试查)，日常不调用。

遇到类似的争议或失误，给同一命令加 `--cases`，额外列出[经验](wiki/index.md)的标题、状态和路径。直接命中关键词的经验优先展示，关联条目附在结果后面。只打开需要核对的原文，不自动把案例内容放入上下文。

想从课程目录直接找到一段解释，试用[按课查找](reader/README.md)。例如在根目录运行 `python -B -X utf8 knowledge_base/design/research/desk.py find "客栈老板怎么知道密谈内容" -n 1`。加 `--cases` 才列相关经验和审核状态。课号也可以直接查。只记得局部细节时保留全文搜索，已知术语时优先按术语定位。

[公共知识](../common/README.md) · [八种切入点](../common/thinking.md) · [术语匹配规则](route.py) · [术语查询](lookup.py)

从项目根目录运行。若只需要项目目标与常驻摘要，可只取[游戏设计目标](../README.md#游戏设计目标)这一节和[常驻摘要](../common/core.md)。在 PowerShell 里可按标题读取，省去首页的历史记录。

```powershell
$designHome = Get-Content -Raw -Encoding utf8 knowledge_base/design/README.md
[regex]::Match($designHome, '(?ms)^## 游戏设计目标\r?$.*?(?=^## |\z)').Value
Get-Content -Encoding utf8 knowledge_base/design/common/core.md
```

[术语表](../common/glossary.md)部分词条的粗体首句区分相近概念。按词查先读该句，需要出处再展开。

用一句话问清眼前需要决定的事。两件不相关的工作分开查，避免一件的关键词占掉另一件的名额。

```text
python -B -X utf8 knowledge_base/design/research/desk.py ask "反复刷怪像上班，缩短等待就行吗？" --task 设计 -n 3
python knowledge_base/design/research/lookup.py "Core Loop" 学习迁移 --read
python -B -X utf8 knowledge_base/design/research/desk.py ask "玩家都看懂了，怎么还是来不及按" --task 设计 -n 3
python knowledge_base/design/research/lookup.py 单循环赛 双骰点数和 --read
python -B -X utf8 knowledge_base/design/research/desk.py ask "重锤有预警，按了格挡还是挡不住" --task 评审 -n 1 --cases
python -B -X utf8 knowledge_base/design/research/desk.py ask "玩家找到近路，抱上电池却回不去" --task 设计 -n 1
python knowledge_base/design/research/lookup.py 单向阀 "Cyclic Generation" --read
python -B -X utf8 knowledge_base/design/research/desk.py ask "这条支线没意思，能不能换个玩法" --task 设计 -n 1
python -B -X utf8 knowledge_base/design/research/desk.py ask "同伴不在场，回来后能不能因秘密改变立场" --task 设计 -n 3
python -B -X utf8 knowledge_base/design/research/desk.py ask "问一句就自动提交，现在想反悔" --task 评审 -n 3
python -B -X utf8 knowledge_base/design/research/desk.py ask "新版成功率提高，是不是终于找对原因了" --task 研究 -n 1
python knowledge_base/design/research/lookup.py 最后一格 交集 大箭头 --read
```

## 三种取法

1. 先读[常驻摘要](../common/core.md)和当前项目目标。确认任务事实，已有材料够用就停。
2. 把任务类型与需求交给 ask。术语匹配优先看命中词个数，同分用任务类型排序。课程按标题、练习和正文中的词查找，避开已命中术语所属的课程。返回位置和短摘。默认在本地运行，没有后台自动注入。
3. 还缺一个反例时，用返回的 ID 和小标题展开一段。比如运行 `python knowledge_base/design/research/lookup.py "choice_patterns#摆摊的最后一小时" --read`。不确定这个例子的依据再追查研究出处。示例物品和人物不属于当前任务事实。

输入中英文术语全称或 ID 时，优先返回对应条目。原话没有匹配，或者第一段看起来不像同一个问题时，先从[按问题选课](../common/guide.md)挑一行，用左边的链接文字查一次。只有右边的情况成立才改查另一条。无需读完整张知识地图。找不到相关内容时保留缺口，别把相邻材料硬套进来。

普通词可能误命中。「角色」未必涉及信息传递，「新版」也可能只有界面换色。没有相关决策就舍弃。返回为空时，用[目录](../common/README.md)或术语表换一个词，不假定问题不存在。今后加入口应同时留一条不该推荐的反例。

## 只记得例子时

只想搜某个例子的原句时，另用下方全文搜索命令。`--search` 属于 route.py，ask 不接收这个参数。

```text
python knowledge_base/design/research/route.py 设计 "一间小饭馆，给睡前独玩的人还是给两个室友" --search -n 2
```

它在公共教材正文和小标题中找相近用词，排除目录、术语表、导航、链接、研究记录和项目区。按中文的连续两三字、英文词查找，少见的片段权重较高。只返回路径和节选，任务类型不参与这次排序。片段能带你回到原文，单凭相似用词无法判断策划建议是否适用。日常问题没必要每次执行两种查找。若根本没有共同用词，直接看[问题指南](../common/guide.md)。

## 新旧入口

[师弟想退赛](evaluations/sword_web/evidence.md)收稿后补了两类问法。「两件事彼此影响」「先找谁都行」推荐检查任务顺序。「互相看不见」「不想让林岚知道」推荐核实人物得到消息的经过。[重放原话](evaluations/sword_web/replay.py)保留旧命中与现在的区别，不能说明作者看到新推荐就会写得更好。

[送行与风筝](evaluations/options/evidence.md)里，A 的两次原话查询都没拿到推荐。封稿后修正了两种问法。想让昨晚的选择留到明天、结局照旧，推荐分支汇合（`branch_convergence`）。想让人路过时自愿停下来，推荐检查奖励和玩家想做的事（`rewards_alignment`）。回放只检验现在能否找到资料，不能算进当时的成绩。

[守夜和点歌](evaluations/gesture/README.md)后补入[人物相处](../common/topics/relationships/patterns.md#一个相处的小动作)。只有「对话」这个弱线索时，明确的人物相处或玩家做主问题优先。写明自动提交、反悔或不在场的秘密，仍保留对应建议。「让玩家记住路线」不当成人物写作。[回放当时的四次请求](evaluations/gesture/replay.py)

[画像与赛船](evaluations/retake/README.md)中，一位作者直接沿链接找资料，另一位两次用原话都没找到。收稿后将「玩家自己拿主意」「选哪边都有戏」等选择意图引到[选择与能动性](../common/principles/agency.md)。只写「帮我拿主意选哪个字体」不推荐。明确问消息来源或换序时仍保留相应条目。这里能提示先确定玩家究竟在决定什么，判断人物是否可信还要看实际场景。[两条原话回放](evaluations/retake/replay.py)

在[自主查库试验](evaluations/openbook/README.md)中，路上玩法只因「同伴」「改道」触发知情和时限，人物续场还有一次空结果。收稿后加入自愿重玩与人物交接意图。只提「同伴」且明确想让人多玩一会儿，优先查动机。明确出现秘密或期限时仍查消息来源或最后机会。用旧查询回放只能检查定位变化，不能算进旧稿效果。

任务顺序变化时，试用 `python knowledge_base/design/research/route.py 设计 "玩家先捡东西，后接任务" -n 1`。这种口语在[营地改稿](evaluations/early/README.md)后才补上。单写「先捡树枝再生火」不会触发换序推荐。

按[工作思路](../common/thinking.md)展开时，L3 的短例用于说明一种做法。要看完整案例、测试或来源，沿原有 L4 链接展开。用工具查到一小段后，仍可从标题回到整篇核对前提。

「反悔」「期限」「大箭头」「最后一格」「交集」「凭据」在[旧复盘](evaluations/why.md)中都没有直接命中。当前分别可查确认、边界、线索、人数或证据来源。只保证这些词能去到相应的入口。是否读了、有没有用对另查[新旧版对照](evaluations/transfer/README.md)。
