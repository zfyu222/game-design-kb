# 知识编写与维护

[建设纲领](../charter.md) · [常驻摘要](../common/core.md) · [研究计划](README.md)

[V1 收尾复查](v1/results.md#复查与保留问题)包含入口、算例及原稿复原。写测试结论时把资料能否定位、真人能否换题、Agent 自主查阅有没有改变决定分开记录。

## 一项新发现放哪里

要查旧错、登记新证据、处理相反意见或撤回一项判断，先看[经验索引](wiki/index.md)和[维护流程](wiki/README.md)。经验页只保存案例与核对结果，通用解释仍归原主条目。全库结构检查也会检查这些记录的审核依据是否变化。

先用原话、英文术语和常见异译查[术语表](../common/glossary.md)。已有条目能回答同一问题时，补充适用条件、分歧或案例。若一个词对应两个不同判断，保留区分它们的检验方法。

| 新发现 | 记录位置 |
| --- | --- |
| 某作者在特定条件下的判断 | [研究索引](README.md)中对应的研读记录，附原书定位。保留[首轮记录](evidence.md)以追溯修订 |
| 跨类型可用、有明确边界的解释 | [公共知识](../common/README.md)，评审前标为候选 |
| 某个游戏为什么作出一项决定 | [项目知识](../project/README.md)，注明目标、取舍、日期和重新评估的条件 |
| 试玩观察或与预期不同的结果 | 对应项目的测试记录，注明场景版本、参与者情况、任务和实际行为，分开记录解释 |

## 例子怎么写

先用日常话交代玩家要办的事、能点什么、做完会怎样。举例可以从「门票五块，进门后才发十块奖励，没钱的玩家怎么进门」开始。人名、地点、世界观设定只有影响选择时才展开。给策划解释规则和给玩家写有角色口吻的对白分开处理。直接看[六个例子](../common/quick.md)。

正文与案例编写统一遵循以下五条通俗写作规范（可参照样板：[表现变化](../common/topics/expertise/improvement.md)、[专长案例](../common/topics/expertise/case.md)、[换序案例](../common/topics/order/case.md)）：

1. **先给核心结论，再讲例子**：第一段用加粗的「**核心结论：……**」直接点明策划要解决什么实际设计问题，不搞故弄玄虚或反直觉猜谜。
2. **规则透明前置，绝不藏前提**：进入任何纸面模型或推演之前，先把全部已知规则、约束与目标用列表一次交代清楚，杜绝“先给反常结果、后文再抖出隐藏规则”。
3. **接通真实游戏/CRPG 语境并保留通行行业术语**：优先把模型映射到常见游戏开发情境（如软锁 Softlock、动态难度 DDA、A/B 测试与混杂变量、构筑 Build、行动经济、纳什均衡、信息不对称、UI 焦点与选中分离等），既便于人类阅读，也方便检索定位。
4. **使用自然过渡的人话，告别电报体**：不要为了压字数砍成密密麻麻的碎片短句；写清前因后果与“为什么策划要关心这一步”，并列明不同改法的收益与代价。
5. **不依赖交互网页也能独立读通**：配套 `lab.html` 互动练习的案例，必须在 Markdown 正文把完整场景与规则交代清楚，互动页只作附加动手验证入口。

## 阅读记录

以问题为主线。用原文核对作者或章节作者的主张、理由和前提，保留能反驳过度概括的段落。不同版次分别定位。目录定位见[章节索引](chapters/README.md)，只研究子段时保留小节标题、PDF 双页码或 EPUB 内部位置。

每次补读，先检查这条新证据会改变什么。可能是修正原来一句话、把一条主张拆成两种情形，或仅补足来源。同步章级阅读状态、去重后的统计与未解决问题。译本对照和重复引用不增加独立来源数量。

## 让查证停在合适的位置

- **作一项设计决定。** 从玩家的原话找到最接近的问题。先核对一条会约束做法的事实，再读能区分两个方案的段落。材料足以排除不合适的做法，先写出可行设计。
- **核对作者怎么用一个词。** 从术语表进入已定位的章或小节，在原文搜定义句及其前后限定。看清译文会不会改变判断。一章多次命中时，连续读这一段，避免把重叠结果反复带进上下文。
- **查有没有相反观点。** 先写出会被推翻的那句话。用相邻概念或例子再找一次，例如查谁决定剧情时也搜对话树与信息呈现。目录里的空缺值得检查。若只有段落证据就记节选，缺失的案例和不同版本明确记下。
- **核对项目行为。** 规格补足意图，实际脚本确定哪些输入会生效，测试说明哪些路径已经跑过。搜到状态名后读完改变它的分支，也要看同步出现的提示。找到行号就能定位时，不必再把整份文件发给下一位协作者。

这些取舍来自[三项实际工作的两次查阅](evaluations/m2/retrieval.md)。记录读过的文件、要找的判断和缺口，能区分资料本来缺失、没找到和找到后没用好。

在仓库根目录也可用 [lookup.py](lookup.py) 查短词、英文词组或概念 ID。它从术语表找主条目，依次找同名、标题片段和同义提示。默认每词取一条，首位并列先列候选名。例如「关系」会同时提示「支配关系」和「人物关系」，用全称或概念 ID 再选。多词合并重复条目。

```powershell
python knowledge_base/design/research/lookup.py 好感 离队 --read
python knowledge_base/design/research/lookup.py "Character Web" 角色 -n 4
python knowledge_base/design/research/lookup.py 续写 --read
python knowledge_base/design/research/lookup.py 重掷 队友代劳 --read
python knowledge_base/design/research/lookup.py 临界值 加点 --read
python knowledge_base/design/research/lookup.py "relationship_handoff#留给下一位编剧的几句话" --read
```

路径从 `knowledge_base/design/` 起。`--read` 读取目标标题到下个标题之前，若只定位到文件则读开头和小标题。已知同页的小标题，可以直接用 `ID#完整小标题` 取这一节。没有命中不表示库里没有，改用正文搜索。遇到数字先核查对应表格和作者限定，查新的证据时跳过已经看过的同一组转述。[实际两轮查阅](evaluations/relationships/README.md#能从会议口语查回原意吗)里，只缩短一次返回没能降低两份交付的总字符数。

## 公共条目最小样式

| 项目 | 内容 |
| --- | --- |
| 标题与检索入口 | 玩家或策划会遇到的问题、稳定的英文 ID、层级、中英文术语、评审状态 |
| 核心判断 | 在什么条件下，什么因素可能影响哪种体验？第一段应能单独读懂 |
| 原因与取舍 | 说明行动、信息或结果怎样改变。至少给出一种会导向不同建议的情形 |
| 观察与修正 | 写出如何检查和什么结果会改变判断。自拟例子注明假设，保留未决问题 |
| 依据与关联 | 指向作者依据、其他解释和实际相关的概念。可复用的内容只维护一份 |

抽象层级和证据强度分开记录。一个 L0 判断可以仍是候选。一条经过实测的 L4 案例也可能只适用于当时的版本。新证据推翻原判断时保留修订理由，更新所有指向该判断的摘要。

## 维护以后怎么查

在仓库根目录运行 `python knowledge_base/design/research/check_index.py`。[检查脚本](check_index.py)只读本地文件，核对策划目录、项目入口与三类 Skill 中的相对链接、标题、术语 ID、中英文词、常见异译、专题词与主条目是否对应、章节小计及总数，也查指向排演页的 HTML 锚点及页面直接引用的本地脚本、样式和图片。按本库的行内链接和表格写法识别，支持直接用小节原题定位。它不联网，也不验证原著是否支持条目中的判断。改了译名、图示或条件含义时，仍需回到原书。

检验策划结果时另选对应的检查。复算[能力评估](evaluations/m2/README.md)在其目录用 `python verify.py`。复算[换序排演](order/README.md#怎样复算)和[两项新题](order/transfer.md)在 `research/order/` 下分别用 `node check.cjs` 与 `node transfer.cjs`。复算[线索与发现](discovery/README.md#两种机会在哪一步分开)和[对应新题](discovery/transfer.md)在 `research/discovery/` 下用同名命令。收到初见记录后，另按[局号核对](discovery/README.md#收到几份试玩文件以后)。这些脚本仅依赖各自语言的标准库，版本改变时先确认哪些旧结果应当保留。

复算[资源专题与渡口](resources/README.md#怎样复算)在 `research/resources/` 下用 `node check.cjs`。复核[两道复杂任务与一次追加题](evaluations/resources/README.md)在 `research/evaluations/resources/` 下用 `python verify.py` 检查发放文本与原判定，再用 `python replay.py` 独立计算规则。评审一致也可能遗漏硬错误。把原判定和复算分别记，保留两者的差异及影响。少读了多少材料和解决了什么问题也分开报。

复算[角色与关系](relationships/README.md#怎样复算)在 `research/relationships/` 下用 `node check.cjs`。复查[两份交接稿与四份查证](evaluations/relationships/README.md)在 `research/evaluations/relationships/` 下分别用 `python verify.py` 和 `python replay.py`。原始题底与后来构造的错误规则分开报。

复算[专长、检定与失手](expertise/README.md#怎样复算)在 `research/expertise/` 下运行 `python math_check.py`，另运行 `node check.cjs` 复算[帮阿棠拓字](../project/tide.md)的前情、机会和行动。引擎随机数小实验按专题页从仓库根目录启动 Godot。核对[六份匿名评审](evaluations/expertise/README.md)时在 `research/evaluations/expertise/` 下分别运行 `python verify.py` 和 `python replay.py`。事前判项、补算的改选界限与后加的方法分开记录。

从知识库设计目录运行 `python -B research/practice/verify.py`，复算[第 50–60 课](practice/README.md#怎样复算)并交叉核对新增 51 章的章号、原题、定位和链接。

在 `knowledge_base/design` 下运行 `node research/foundation/range.cjs`，核对[武馆试弓](foundation/improvement.md#为什么要看四种组合)的五种风力和五种瞄点在四种条件下的落点、命中和左右对称性。这个检查只验算规则。

在 `knowledge_base/design` 下运行 `node research/foundation/register.cjs`，逐人核对[签到簿](foundation/return_reasons.md#复算签到簿)五种统计方式和正文表格。

在 `knowledge_base/design` 下运行 `node research/foundation/bridge.cjs`，核对[过桥和面馆](foundation/options.md#过桥与面馆怎样复算)的出招结果、各局面首选和两种时限下能赚多少钱。

在 `knowledge_base/design` 下运行 `node research/foundation/retry.cjs`，检查[武馆和渡口](foundation/failure.md#复算武馆与渡口)的按键结果、变拍和四块令牌在两个目标下的用处。

从 `knowledge_base/design` 运行 `python -X utf8 -B research/v1/audit.py`，检查[课程目录、问题指南和术语](v1/README.md)。公开问法用于复查，保留修改前记录。独立评估另用新题。

## 这组验收能发现什么

评估 Agent 日常使用效果时，默认让它自己从项目入口查资料，不指定去哪篇找答案。每次测试后都写[知识库的作用](evaluations/use.md)，从原稿和检索记录核对具体判断，给出没起作用或可能有害的反例。给定节选只用于单独诊断，不能替代日常使用对照。

有交互表时可以[按稿重走](rehearse.md)。先单独写预期，再拿表去试。特别留一次已经作过决定、回访却不改变决定的经过。操作结果与玩家眼前能知道什么分开检查。[一盏灯的漏测](evaluations/lamp/README.md#哪些错误是检查本身漏掉的)

先照新稿实际走一次。按钮已经删了、资源已经花完、人物还没到场，就修正用例。再找一种看起来合理、实际会写错的实现。若能列出有限的合法场景，用 [check_cases.py](check_cases.py) 的 `audit(candidates, expected, alternatives, selected, required)` 检查。参数依次是所有可行场景、预期结果函数、可能误写的名称到函数的映射、当前选中的场景和不能撤掉的场景。函数返回值要包含真正关心的结果，例如今天和明天两人的答复。

它会列出已能检出、漏掉、全部候选都不能区分的误写，以及能多查出问题又不丢失原检出项的单条替换。没有建议只说明这一步换不出来。未列入的要求可能被误伤，先标好必测项，再由人复查。试用见[借车题](evaluations/pilot/README.md#谁肯借我车)。运行 `python knowledge_base/design/research/evaluations/pilot/verify.py` 复算。原始稿和事后修订分开统计。

## 纳入常驻摘要前

1. 用两个体验目标不同的例子检查判断能否改变建议。若只能得到「加更多选项」一类固定答案，补充条件或降为具体做法。
2. 从中文名或英文词进入同一解释，沿链接回到作者依据。区分直接观点、综合归纳与项目假设。
3. 看摘要能否在不展开全文的情况下提醒策划注意关键差别。只对单一任务有用的细节保留在链接中。用评估结果决定后续增删。

参考[第一次抽查](evaluations/m1_review.md)、[第二轮判断检查](evaluations/l0_l1_review.md)与[第三轮抽查](round3/README.md#两条路径的验收)。这项检查验证条目是否可用，能否提升实际设计能力另做对照。
