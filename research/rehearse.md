# 只拿稿子，能走到玩家想去的地方吗

[研究进度](README.md) · [自检工具](rehearse.py) · [一盏灯的试验](evaluations/lamp/README.md) · [验收怎么挑](standards.md#这组验收能发现什么)

## 只做一轮时

1. 留住初稿。先从玩家意图写下应该发生的事，避免直接把表里的去处抄作预期。比如「我只去问问郎中，早船还得给我留着」。
2. 用一种输入从开头走到底，再换一种重走。第一次碰见不能做、做错或说早了的地方就记下来。**找到一个已经做过决定的人，让他回来问一句，什么都不改就走。** 另一条只改这次操作，看他真取回东西后会怎样。
3. 挡住明天的结局，只看今天屏幕上的话。让没看过需求的人说说哪些事还能改、哪一刻以后不能改、留给自己会怎样。他答不上来时，先查是不是只在结局里写出了代价。别为了好答就泄露刻意保密的剧情。
4. 修正文或规则，保留原失败经过重跑。再跑一条原来正确的路。留下改前、改后、仍不确定的事。没有错就不用硬改。

普通文字稿照着走就够。已经有分支表、输入映射或反复调整去向时，可用下面的脚本。移动距离、界面截走输入、按住不放等问题要回到[实际引擎](evaluations/early/README.md)复验。

## 用一盏灯复现

从项目根目录运行。第一条应报错，第二条应通过。脚本只读两个文件，不执行稿件里的程序。

```text
python knowledge_base/design/research/rehearse.py knowledge_base/design/research/evaluations/lamp/old.json knowledge_base/design/research/evaluations/lamp/extended.json
python knowledge_base/design/research/rehearse.py knowledge_base/design/research/evaluations/lamp/release.json knowledge_base/design/research/evaluations/lamp/extended.json
```

旧稿按 B 去渡口，再按标着「借灯」的 E，窗口却关了。因为对话里 E 已经用来返回。稿里把借灯换成 G，保留 E 的旧习惯。另一个错误要经过两个地方才能看出来。灯已给船工，去问郎中，回营时灯自己回来了。只改郎中这个窗口的返回去处，到回营时灯仍在渡口的那一行。

## 换成自己的需求

准备两份 UTF-8 JSON。第一份是[交付表](evaluations/lamp/release.json)，每个地点或状态一行。数组第一项是正文，其余依次为「动作名|键名|按钮文字|下一行」。动作名同一行内唯一，按键不分大小写，冲突时前面的按钮优先。只有正文就是结尾。同一地点若持有物或知情程度不同会改变操作，分两行表达。

第二份是[独立预期](evaluations/lamp/extended.json)。例如下面这一小段可直接配试玩稿。先写玩家能做什么，再决定要不要检查某句关键文字。

```json
{
  "start": "c0",
  "reserved": {"E":"back","Esc":"back"},
  "forbid": {"m1":["take"]},
  "cases": {
    "只去问问，船位还在": [
      ["boat","b0"], ["give","c1"], ["med","m1"],
      ["back","c1"], ["sleep","d1","船工"]
    ]
  }
}
```

- `start` 指定初始行。只写起点也能查两种输入各自到不了的行、撞键和引用错误。检查假定所有行都应从这个起点可达。
- `reserved` 指定优先按键，仅在该行存在对应动作时生效。`forbid` 列出该行根本不该提供的动作。它们都可以省略。
- `cases` 每步用动作名和期望到达的行，第三项可选，精确匹配到达后的正文片段。每条都分别用点击和键盘试一次。每条路线只报第一处偏差。退出码 0 表示列出的检查通过，1 表示行为有差异，2 表示输入有误。

工具无法判断作者是不是把规则和期望一起写错了。它也不懂台词含义。只核对需要稳定保留的关键措辞，避免因普通润色误报。
