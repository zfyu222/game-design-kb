"""重读三次评估的逐项记录。只比较同模型同题，不能由此得出因果关系。"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(key):
    return json.loads((HERE / (key + ".json")).read_text(encoding="utf-8-sig"))


def passed(bits, names):
    assert len(bits) == len(names) and set(bits) <= {"0", "1"}
    return {k for k, b in zip(names, bits) if b == "1"}


def compare(label, results, groups, names):
    print("\n" + label, "每份", len(names), "项")
    shared = set(names)
    for model, tags in groups.items():
        baseline, target = results[tags[0]], results[tags[-1]]
        assert all(results[t] <= set(names) for t in tags)
        print(model, " ".join(f"{t}={len(results[t])}" for t in tags))
        for control in tags[:-1]:
            a = results[control]
            better, worse = target - a, a - target
            shared &= better
            print(" ", control, "→", tags[-1], "对照尚漏", len(names) - len(a),
                  "仅后稿通过", sorted(better), "仅前稿通过", sorted(worse),
                  "都没过", sorted(set(names) - a - target))
    print("每个模型里，节选通过而全部对照均未通过", sorted(shared))


def main():
    names = [t + str(i) for t in ("棋盘", "印章") for i in range(1, 5)]
    rows = read("systems/scores")
    compare("玩法", {k: passed(v["grid"] + v["stamp"], names) for k, v in rows.items()},
            {"Codex1":"BE", "Codex2":"FD", "Flash1":"GA", "Flash2":"CH"}, names)

    # 相册为防止过度设计的保留题，按事前约定与诊断分开。
    for source in ("final", "second"):
        rows = read("diagnosis/" + source)
        if source == "second":
            rows = {k: v["bits"] for k, v in rows.items()}
        for title, topics, start, end in [("诊断", ("戏院","拼车"),0,2), ("简单题", ("相册",),2,3)]:
            names = [t + str(i) for t in topics for i in range(1, 5)]
            compare(title+" "+source, {k:passed("".join(v[start:end]),names) for k,v in rows.items()},
                    {"Codex":"JRP", "Flash":"TFK"}, names)

    names = "A1 A2 A4 B1 B3 B5 C1 C2 C4".split()
    for source in ("final", "editor"):
        rows = read("correction/" + source)
        compare("纠错 "+source, {k:set(names)-set(v["miss"]) for k,v in rows.items()},
                {"Codex":"HCS", "Flash":"NBR"}, names)
        print("误删、新错另计", {k:(v["lost"], v["new"]) for k,v in rows.items()
                                  if v["lost"] or v["new"]})


if __name__ == "__main__":
    main()
