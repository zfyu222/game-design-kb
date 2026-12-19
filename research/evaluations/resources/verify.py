"""复原实际题包、已显示的公共材料和盲评输入，分别统计两轮。Python 3.9+，标准库。"""
import hashlib
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SNAPSHOT = "e62f391ca92fd9a2dce24ed52e023ca3e9bb555d56ab13925f7ccf76b6450dfa"


def require(condition, at):
    if not condition:
        raise ValueError(at)


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def fingerprint(obj):
    return digest(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


def without(row, *fields):
    return {k: v for k, v in row.items() if k not in fields}


def verify_inputs(data):
    stamps = data["stamps"]
    main, late, sources = data["main"], data["followup"], data["materials"]
    for key in ("protocol", "followup"):
        require(digest((HERE / (key + ".md")).read_text("utf-8-sig")) == stamps[key], key)
    old = sources["original"]
    new = {**old, **sources["changes"]}
    require(len(old) == len(new) == 32 and len(sources["changes"]) == 4, "供给范围")
    require(fingerprint(old) == stamps["frozen"] and fingerprint(new) == stamps["after"], "公共材料")
    issued = sources["issued"]
    for name, content in issued.items():
        require(digest(content) == old[name], name)
    for name, content in sources["updated"].items():
        require(digest(content) == new[name], name)

    def headers(block):
        return [without(x, "text", "trace") for x in block["answers"]]

    def tasks(block):
        return [without(x, "size", "answer_sha256") for x in headers(block)]

    conditions = main["conditions"]
    originals = {
        "fresh": main["questions"],
        "unified": without(conditions, "footnote", "judge_instruction"),
        "assign": tasks(main),
        "final": dict(answers=headers(main), conditions=conditions),
        "late": late["question"],
        "later": [dict(id=x["id"], group=x["group"]) for x in late["answers"]],
        "packets": dict(instruction=late["instruction"], scope=late["scope"], assign=tasks(late)),
        "late_final": dict(instruction=late["instruction"], scope=late["scope"], assign=headers(late)),
    }
    for label, obj in originals.items():
        require(fingerprint(obj) == stamps[label], label)
    qs = {x["id"]: x for x in main["questions"]}
    qs["追加"] = late["question"]
    require([len(qs[k]["checks"]) for k in ("Q1", "Q2", "追加")] == [6, 6, 4], "核对项")
    seen = Counter()
    rows = {}
    for row in main["answers"] + late["answers"]:
        key, group, q = row["id"], row["group"], row.get("question", "追加")
        require(key not in rows, key)
        rows[key] = row
        seen[q, group] += 1
        item = qs[q]
        extra = q == "追加"
        instruction = late["instruction"] if extra else conditions["instruction"]
        packet = "# " + item["title"] + "\n\n" + item["brief"] + "\n\n" + instruction + "\n"
        role = "cgame-design-review" if q == "Q2" else "cgame-design"
        if group == "B":
            require(row["role"] is None and not row["trace"], key)
        else:
            require(row["role"] == role, key)
            actual = {**issued, **sources["updated"]} if group == "new" else issued
            packet += ("\n## 策划资料\n\n" + actual["knowledge_base/design/common/core.md"]
                       + "\n" + actual[".agents/skills/" + role + "/SKILL.md"])
        require(len(packet) == row["chars"] and digest(packet) == row["packet_sha256"], key + " 供给")
        for event in row["trace"]:
            require(event["cmd"] == "read", key)
            start, end = map(int, event["args"])
            name = event["path"]
            text = sources["reads"][name]
            piece = "".join(text.splitlines(keepends=True)[start - 1:end])
            require(event["lines"] == [start, start + len(piece.splitlines()) - 1], key)
            require(len(piece) == event["chars"] and digest(piece) == event["sha256"], key + " 查阅")
            if end > event["lines"][1]:
                require(digest(text) == old["knowledge_base/design/common/" + name], name)
        require(digest(row["text"]) == row["answer_sha256"], key + " 正文")
        require(len("".join(row["text"].split())) == row["size"] <= (1000 if extra else 1200), key + " 篇幅")
    expected = {(q, g): 2 for q in ("Q1", "Q2") for g in ("B", "K")}
    expected.update({("追加", "old"): 1, ("追加", "new"): 1})
    require(dict(seen) == expected, seen)
    return qs, rows


def verify_blind(data, qs, rows):
    main, late = data["main"], data["followup"]
    scores = {k: [] for k in rows}

    def texts(order):
        return [dict(id=k, text=rows[k]["text"]) for k in order]

    def read_ratings(order, ratings, width):
        require([r["id"] for r in ratings] == order, "评审顺序")
        for r in ratings:
            key = r["id"]
            require(len(r["scores"]) == len(r["reasons"]) == width, key)
            require(all(type(v) is int and v in (0, 1) for v in r["scores"]), key)
            require(all(r["reasons"]) and isinstance(r["violations"], list), key)
            scores[key].append(r["scores"])

    require(set(main["judges"]) == {"J1", "J2"}, "盲评份数")
    for judge, record in main["judges"].items():
        order = []
        for p in record["packets"]:
            q, ids = p["question"], p["order"]
            require(sorted(ids) == sorted(k for k, r in rows.items() if r.get("question") == q), q)
            view = dict(assignment=qs[q], unified=main["conditions"], answers=texts(ids))
            require(fingerprint(view) == p["sha256"], (judge, q))
            order.extend(ids)
        require(sorted(order) == sorted(x["id"] for x in main["answers"]), judge)
        read_ratings(order, record["ratings"], 6)
        print(judge, "额外列有硬错", [v["id"] for v in record["ratings"] if v["violations"]])
    p = late["judge"]
    require(sorted(p["order"]) == sorted(r["id"] for r in late["answers"]), "追加顺序")
    view = dict(assignment=late["question"], instruction=late["instruction"], scope=late["scope"],
                answers=texts(p["order"]))
    require(fingerprint(view) == p["sha256"], "追加盲评")
    read_ratings(p["order"], p["ratings"], 4)
    return scores


def summarize(rows, scores):
    tally = {}
    print("题　组　编号　发放　另查　输入合计　答卷非空白　各评审通过项")
    for key, r in sorted(rows.items(), key=lambda x: (x[1].get("question", "追加"), x[1]["group"], x[0])):
        q, group = r.get("question", "追加"), r["group"]
        n = r["chars"]
        only = sum(t["chars"] for t in r["trace"])
        print(q, group, key, n, only, n + only, r["size"],
              " ".join("".join(map(str, ss)) for ss in scores[key]))
        if q == "追加":
            continue
        a, b = scores[key]
        good = [v and w for v, w in zip(a, b)]
        tally.setdefault((q, group), Counter()).update(
            rules=sum(good[:4]), design=sum(good[4:]), complete=int(all(good[:4])),
            same=sum(v == w for v, w in zip(a, b)), data=n + only)
    print("主对照　共同通过的规则项 / 8，四项全过的份数 / 2，判断项 / 4，判定相同 / 12，平均输入")
    for label, counts in tally.items():
        print(*label, counts["rules"], counts["complete"], counts["design"], counts["same"], counts["data"]/2)
    require([(v["rules"], v["complete"], v["design"]) for v in tally.values()] ==
            [(8, 2, 2), (7, 1, 4), (8, 2, 4), (8, 2, 4)], "与报告不符")
    require(sum(v["same"] for v in tally.values()) == 48, "判定分歧")


if __name__ == "__main__":
    raw = (HERE / "record.json").read_text("utf-8-sig")
    require(digest(raw) == SNAPSHOT, "存档内容改变")
    record = json.loads(raw)
    questions, answers = verify_inputs(record)
    summarize(answers, verify_blind(record, questions, answers))
