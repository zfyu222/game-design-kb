# 复查这次试验

[结论](README.md) · [预先约定](protocol.md) · [完整委托](tasks.txt) · [候选例子](sample.md) · [上轮失分](losses.md)

## 稿件与查阅

每格为独立会话的正文和访问摘要。开卷先自行打开常驻摘要，作者自行决定是否继续查阅。闭卷不放入文件。各席无前一席的对话。正序为镖局、修琴、渡船，逆序把三题倒过来。两轮中的修琴均在中间。

| 模型与题序 | 闭卷 | 原库 | 改版 |
| --- | --- | --- | --- |
| CodeBuddy DeepSeek V4.1 Flash max 正序 | [C](C.txt) [记录](C.json) | [A](A.txt) [记录](A.json) | [B](B.txt) [记录](B.json) |
| Antigravity Gemini 4 Hydrogen medium 正序 | [E](E.txt) [记录](E.json) | [F](F.txt) [记录](F.json) | [D](D.txt) [记录](D.json) |
| Flash 逆序 | [G](G.txt) [记录](G.json) | [I](I.txt) [记录](I.json) | [H](H.txt) [记录](H.json) |
| Hydrogen 逆序 | [K](K.txt) [记录](K.json) | [J](J.txt) [记录](J.json) | [L](L.txt) [记录](L.json) |

Flash 逆序原库席 I 用时 825.8 秒。因等待较长，另建了一个相同设置的重试进程，原稿正常返回后即终止重试。只计入首次正常交稿。主审先看三个已齐组的 27 段匿名稿，再看余下同组 9 段，知道最后一组是 Flash 逆序，未见对应条件。外部评审一次接收所有匿名稿。

本次[运行脚本](trial.py)复用[上轮公共库复制程序](../methods/run.py)，在临时目录按席号建立资料副本。改版在常驻摘要 L1 之前增加一句“人物能说这句话吗？先想他怎么知道的，再看人物先走或没传到时怎么演。”链接到已有的[选择设计](../../../common/topics/agency/patterns.md#谁知道这件事)里的新例子。改版稿件没有收到指定段落。两版开卷提示在同组内相同。

[原版清单](../methods/manifest.json)中 old 为 152 份文件的摘要，另有[两处改动](edits.json)。[访问核对](verify.py)对照成功读取的文件哈希。Flash 以工具返回中是否同时出现开头与结尾特征短语来判断例子有没有被读到，Hydrogen 按工具成功状态和指定行号还原。未指定行号按全文计。此项不代表已理解或采用。计数按次，包含重复读取。保留正文、字数、耗时、读取路径和摘要，不保存服务端原始会话。

## 评分与复算

[采集与匿名编号](audit.py)将每篇拆成三段，混排 36 段。主审按匿名号核对[逐项判断](desk.tsv)，知道试验目的和题面，未在给分前查看[编号对照](key.json)。另用单独的 Hydrogen medium 会话从尾到头[评阅](panel.tsv)，未提供版本、原库、检索记录或主审判断。评审模型也参与过写稿，两份意见只能作交叉检查。每行依次为稿号、五个检查点是否达成、是否有硬错、依据。

本目录可离线复查以下四项。只运行下列命令不会再次调用模型。

```text
python -B -X utf8 audit.py
python -B -X utf8 verify.py
python -B -X utf8 judge.py
python -B -X utf8 counterexample.py
```

[计分脚本](judge.py)按闭卷、原库、改版的顺序列出每位评审的得分和硬错篇数。[反例脚本](counterexample.py)单独核对手写规则，不替代读稿。
