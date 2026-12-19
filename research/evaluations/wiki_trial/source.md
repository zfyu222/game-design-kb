# 查阅与答卷原件

[主试验](README.md) · [新委托](tasks.txt) · [评分条件](protocol.md) · [定向复核](revision.md)

编号只用于关联稿件和访问记录。主试验逐题打散后再分配评审号。脚本保存工具名称、访问状态、直接读取文件的相对路径与摘要，不保存模型的内部推理。复核稿另记读取路径和原稿摘要。

[首次超时记录](timeouts.json)保留了 B 和 F 首次运行的查阅情况。二者都没有交稿。B 曾打开经验正文，不能将这次读取算给重试的作品。

| 作者 | 正文 | 访问摘要 |
| --- | --- | --- |
| A | [A 稿](A.txt) | [查阅](A.json) |
| B | [B 稿](B.txt) | [查阅](B.json) |
| C | [C 稿](C.txt) | [查阅](C.json) |
| D | [D 稿](D.txt) | [查阅](D.json) |
| E | [E 稿](E.txt) | [查阅](E.json) |
| F | [F 稿](F.txt) | [查阅](F.json) |
| G | [G 稿](G.txt) | [查阅](G.json) |
| H | [H 稿](H.txt) | [查阅](H.json) |
| J | [J 稿](J.txt) | [查阅](J.json) |
| K | [K 稿](K.txt) | [查阅](K.json) |
| L | [L 稿](L.txt) | [查阅](L.json) |
| M | [M 稿](M.txt) | [查阅](M.json) |

主试验有[材料指纹](manifest.json)、[匿名对照](key.json)、[主审](desk.tsv)和[独立复核](panel.tsv)。补测另存[匿名对照](second.key.json)和[评审](second.tsv)。

在本目录运行以下命令，只读存档，不重新调用模型。

```powershell
python -B -X utf8 capture.py
python -B -X utf8 replay.py
python -B -X utf8 revise.py
python -B -X utf8 grade.py
```

[生成副本与启动](run_trial.py)、[采集](capture.py)、[规则复算](replay.py)、[复核稿](revise.py)、[评分](grade.py)。主试验的四篇经验和三个原有检索脚本以当时指纹为准。新一轮若要调用本机模型，另建输出目录与评审号，先比对材料差异。旧目录只作复盘，直接重跑采集会拒绝覆盖。
