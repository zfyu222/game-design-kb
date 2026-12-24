# 游戏策划公共知识库

一份跨项目、跨品类的中文游戏策划知识库。内容来自 13 部策划读本的逐章研读、跨书归纳和可动手的练习页，按"手上遇到什么问题"组织，不绑定某个品类或某个项目。

**给谁用**

- **自学游戏策划的人**：从知识地图按顺序学 60 课，每课先试着做一个决定，再看依据和反例。
- **各项目的策划**：拿着自己项目的目标和限制，按问题查到一段方法，判断它在自己的条件下是否成立。
- **AI Agent**：先读常驻摘要，再按问题检索，只展开会改变决定的那一段。

## 怎么读

- **离线阅读**：用浏览器直接打开 [study.html](study.html)（策划阅览室），可以搜题、收藏、看练习与出处，不需要联网或安装任何东西。
- **按顺序学**：[游戏策划知识地图](common/learn.md)给出十六个领域的学习路线和[第 1–60 课目录](common/learn.md#按编号找课)。
- **按问题选课**：不知道术语时，在[按问题选课](common/guide.md)里挑最接近的一行，或先做[四道换题练习](common/guide.md#自己试一次)。
- **查概念**：[中英术语表](common/glossary.md)。想先看能拿来做什么，读[六个例子](common/quick.md)和[八种思路](common/thinking.md)。

## Agent 怎么用

1. 先读 [common/core.md](common/core.md)（常驻摘要：三条判断标准和十个原理的入口）。
2. 按问题查 [common/README.md](common/README.md) 的分层索引，或在仓库根目录运行：

   ```powershell
   python -B -X utf8 research/desk.py ask "问题原话" --task 设计 -n 3
   ```

   加 `--read` 直接给出命中小节的全文。`--task` 可选 `设计`、`评审`、`研究`。加 `--classic` 不启动本地模型。结果里的“也许更贴近”是备选标题，用 `research/desk.py read "位置"` 读其中一节。看到“把握不大”，说明库里可能没有专门的小节，别硬套。检索说明见[按任务找资料](research/routing.md)。
3. 只读命中的小节；需要核对依据时，沿条目里的出处链接回到 `research/` 的研读笔记。项目设定和数值以你自己项目的资料为准。

## 目录结构

| 路径 | 内容 |
| --- | --- |
| [common/](common/README.md) | 公共策划知识：L0 判断标准、L1 原理、二十多个专题的模型、做法与案例、练习页、术语表 |
| [research/](research/README.md) | 研究区：书目与章节索引、逐书研读笔记、编写规范、检索工具与测试 |
| [study.html](study.html) | 离线阅览室，数据由 `research/desk.py build` 从 common/ 生成 |
| [charter.md](charter.md) | 建设纲领：收录原则、资料分工与长期原则 |

## 在自己的项目里使用

本仓库只放跨项目成立的知识。项目自己的目标、规则事实、已定决策、试玩反馈和经验，放在各项目自己的仓库里，再叠加本库使用：

- 作为 Git submodule 挂载，例如 `git submodule add https://github.com/zfyu222/game-design-kb.git docs/design-kb`，更新时 `git submodule update --remote`。
- 在项目侧写一页项目目标与事实，并在项目的 Agent 指令里写明：先读项目目标，再读本库的 `common/core.md`，按问题检索本库，结论以项目事实为准。
- 项目里验证过、对别的游戏也成立的判断，可以按[编写规范](research/standards.md)提交回本库的公共条目。

## 维护

建设或修订条目前先读[建设纲领](charter.md)和[研究进度](research/README.md)。在仓库根目录运行：

```powershell
python -B -X utf8 research/check_index.py
python -B -X utf8 -m unittest discover -s research -p "test_*.py"
python -B -X utf8 research/desk.py build
```

第一条检查相对链接、标题锚点、入口可达性、术语表与章节统计；第二条运行检索工具的单元测试；改过 `common/` 后用第三条重建阅览室数据。脚本只用 Python 标准库。
