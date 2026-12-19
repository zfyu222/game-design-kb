# 怎么读这次结果

[自主查阅约定](protocol.md) · [补测约定](diagnostic.md) · [方法原文](methods.md) · [第一组题](first.txt) · [第二组题](second.txt) · [总复盘](README.md)

## 这次改了什么

从已有材料抽出三种做法。经济沿用[进货时的余额](../../../common/topics/trade/model.md)与[额外货位的价值](../../../common/topics/trade/patterns.md#多一个货位值多少钱)。战斗沿用[出手时机](../../../common/topics/combat/model.md)，多让作者遮住提示、固定按法。叙事沿用[换序](../../../common/topics/order/patterns.md)和[角色知情](../../../common/topics/agency/patterns.md#谁知道这件事)，加上[上轮丢失旧约](../focus/revision.md#四稿一起漏掉的路线)的经验。它们是待验证的团队归纳，没新增原书通读或整章复核。

[运行脚本](run.py)给每个作者建立独立临时目录，各有 149 个公共 Markdown 和三个检索工具，无项目剧情、以往题库、评审记录或其他作者稿件。原版保持不动。实验版只在公共首页和选课指南首个标题后放入相同的三段方法。打开两份可能重复看到。两版是整组对照，没有把单个方法与另两段的影响拆开，也没有等字数的无关阅读组。两版的文件摘要见[清单](manifest.json)。实际比对十六个临时目录，仅两个入口有差异。

作者提示只交付题面和查阅权限，不附方法或例文。自主组可以不查。两次 Hydrogen 新版均未打开入口，于是另立补测，两款模型所有条件一起重做，要求作者自己打开首页，其余自由。补测在第一轮全部结束前启动，同一模型同一组题内两版提示完全相同。补测不充当自然使用证据。

## 怎样核对原稿

下表每格依次是原稿和查阅记录。每篇三道题。CodeBuddy 使用 DeepSeek V4.1 Flash max，Antigravity 使用 Gemini 4 Hydrogen medium。各会话独立，未继承研究对话，同组题的题序相同。不同模型用量不得直接比较。耗时包括服务端等待和工具往返，运行有重叠。

| 条件 | 第一组原版 | 第一组实验版 | 第二组原版 | 第二组实验版 |
| --- | --- | --- | --- | --- |
| Flash 自主 | [A](A.txt) [记录](A.json) | [B](B.txt) [记录](B.json) | [D](D.txt) [记录](D.json) | [C](C.txt) [记录](C.json) |
| Hydrogen 自主 | [E](E.txt) [记录](E.json) | [F](F.txt) [记录](F.json) | [H](H.txt) [记录](H.json) | [G](G.txt) [记录](G.json) |
| Flash 补测 | [I](I.txt) [记录](I.json) | [J](J.txt) [记录](J.json) | [L](L.txt) [记录](L.json) | [K](K.txt) [记录](K.json) |
| Hydrogen 补测 | [M](M.txt) [记录](M.json) | [N](N.txt) [记录](N.json) | [P](P.txt) [记录](P.json) | [O](O.txt) [记录](O.json) |

[提取程序](extract.py)从单次 CLI 输出保存原稿和可审查的访问摘要。Flash 用 Read 返回中的三个特征短语确认，Hydrogen 根据成功读取的文件、行范围和内容复原。方法可见只表示文字被返回，不能证明作者读懂或采用。另有命令被默认审批拦下、路径失误或查字数，均不计入成功阅读。记录不包含私有会话内容。

[匿名程序](blind.py)把同模型同题的四稿打散，两个方向阅读。两位 Codex medium 评审沿用上轮评审会话，各自独立，不给作者编号映射、工具记录或本文。先看一包再看另一包，未主张评审之间统计独立。评分是逐项是否具备可核查依据，硬错另记。每行依次为编号、五位判断、有无硬错误、依据。

- Hydrogen 的[北席稿](river-north.txt)、[南席稿](river-south.txt)、[北席意见](river-north.tsv)、[南席意见](river-south.tsv)、[还原表](river.key.json)。
- Flash 的[北席稿](lake-north.txt)、[南席稿](lake-south.txt)、[北席意见](lake-north.tsv)、[南席意见](lake-south.tsv)、[还原表](lake.key.json)。

从本目录运行以下两条，无需再次调用模型。

```text
python -B -X utf8 score.py
python -B -X utf8 replay.py
```

[计分](score.py)检查相同提示哈希、原稿哈希、题序、字数与匿名包能否复原。分领域列出原版得分、实验版得分、原版硬错篇数、实验版硬错篇数。星号表示评审另标硬错。缺项和误判不相互抵消。[复算](replay.py)只检查题面允许的动作、账和候选规则，见[六题演算](walkthrough.md)。
