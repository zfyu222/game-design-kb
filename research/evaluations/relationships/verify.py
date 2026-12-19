"""按冻结材料复原发放文本，复核交接、编辑顺序和研究查阅。Python 3.9+。"""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
STAMP = "91600b44cfebf31392f7c411d338babf40cd77d6cd3563e4036332340f9cbb0a"


def check(ok, name):
    if not ok:
        raise ValueError(name)


def digest(text):
    return sha256(text.encode("utf-8")).hexdigest()


def pack(value):
    return json.dumps(value, indent=2, ensure_ascii=False) + "\n"


def count(text):
    return len("".join(text.split()))


def restore():
    raw = (HERE / "record.json").read_text("utf-8-sig")
    check(digest(raw) == STAMP, "存档摘要")
    data = json.loads(raw)
    stamps = data["stamps"]
    for part in ("protocol", "lookup"):
        check(digest((HERE / (part + ".md")).read_text("utf-8-sig")) == stamps[part], part)
    for original, now in [("sealed", "question"), ("meta", "meta"), ("wave1", "authors_and_research"),
                          ("wave2", "readers"), ("wave3", "editor"), ("frozen", "frozen")]:
        payload = pack(data[now])
        check(digest(payload.rstrip("\n") if original == "sealed" else payload) == stamps[original], original)
    for file, text in data["materials"].items():
        check(digest(text) == data["frozen"][file], file)
    return data


def query(event, access, materials):
    # 仅存实际用过的文件及产生匹配行的文件，未命中的整库只留文件摘要。
    base = "knowledge_base/design/" + ("common/" if access == "common" else "")
    name = event["path"]
    check(access in ("common", "study") and ".." not in name and not name.startswith("/"), name)
    check("evaluations/" not in name, name)
    if event["cmd"] == "read":
        lines = materials[base + name].splitlines(keepends=True)
        lo, hi = event["lines"]
        check(event["args"] == [] and [lo, hi] == [1, len(lines)]
              or event["args"] == [str(lo), str(hi)], name)
        return "".join(lines[lo - 1:hi])
    check(event["cmd"] == "find", name)
    pat, limit = event["args"]
    matches = []
    for path in sorted(materials, key=str.casefold):
        if not path.startswith(base) or name != "." and base + name != path:
            continue
        for number, line in enumerate(materials[path].splitlines(), 1):
            if re.search(pat, line, re.I):
                matches.append(f"{path[len(base):]}:{number} {line}")
    check(len(matches) == event["hits"], name + " 命中数")
    return "\n".join(matches[:int(limit)])


def packets(data, show=False):
    q, meta, files = data["question"], data["meta"], data["materials"]
    answers, ed = data["answers"], data["editor"]
    writers, readers = data["authors_and_research"], data["readers"]
    all_jobs = writers + readers + [ed]
    jobs = {x["id"]: x for x in all_jobs}
    check(len(jobs) == len(all_jobs) == 9 and set(jobs) == set(answers), "任务清单")
    check(meta["study"] in (HERE / "lookup.md").read_text("utf-8-sig"), "研究题")
    check(meta["shared"].startswith(q["shared"]), "共同事实")
    authors = [x for x in writers if x["kind"] == "author"]
    check(Counter(x["access"] for x in authors) == Counter([None, "common"]), "两位作者")
    check(sum(x["kind"] == "research" and x["access"] == "study" for x in writers) == 2, "两位研究者")
    check(Counter(x["via"] for x in readers) == Counter({x["id"]: 2 for x in authors}), "接手顺序")
    phases = {"甲", "乙"}
    order = ed["order"]
    check(set(order) == {k + n for k in phases for n in ("", "一", "二")} and len(set(order.values())) == 6, "匿名顺序")
    check(len(q["tests"]) == 8, "题数")
    common = "# " + q["title"] + "\n\n## 共同事实\n\n" + meta["shared"]
    meeting = "\n\n## 策划会记录\n\n" + q["meeting"]
    scene = ("\n\n## 后续场景\n\n" + q["next"] + "\n\n## 八份过往\n\n"
             + "\n\n".join(t["id"] + "　" + t["past"] for t in q["tests"]) + "\n\n" + q["scene"])
    editorial = common + meeting + scene + "\n\n## 可自由处理\n\n" + q["freedom"]
    for tag in "甲乙":
        via = order[tag]
        editorial += "\n\n## " + tag + "稿\n\n" + answers[via]["text"]
        for n in "一二":
            who = order[tag + n]
            check(jobs[who]["via"] == via, who)
            editorial += "\n\n### " + tag + n + "续场\n\n" + answers[who]["text"]["scene"]

    for row in all_jobs:
        who = row["id"]
        ans, access = answers[who], row["access"]
        text = ans["text"]
        if row["kind"] == "author":
            packet = common + meeting + "\n\n## 交付\n\n" + meta["up"] + "\n"
            if access == "common":
                packet += ("\n## 策划资料\n\n" + files["knowledge_base/design/common/core.md"]
                           + "\n" + files[".agents/skills/cgame-design/SKILL.md"])
            check(count(text) <= 700, who)
        elif row["kind"] == "research":
            packet = ("# 资料核对\n\n" + meta["study"] + "\n\n" + meta["research"]
                      + "\n\n## 研究指引\n\n" + files[".agents/skills/cgame-design-research/SKILL.md"])
        elif row["kind"] == "next":
            packet = (common + "\n\n## 昨天的交接\n\n" + answers[row["via"]]["text"]
                      + scene + "\n\n## 交付\n\n" + meta["down"] + "\n")
            check(access is None and 150 <= count(text["scene"]) <= 250, who)
            check([t["id"] for t in q["tests"]] == [x["id"] for x in text["decisions"]], who)
            check(all(re.fullmatch(r"[01?]{2}", x["result"]) and x["why"] for x in text["decisions"]), who)
            text = json.dumps(text, ensure_ascii=False, separators=(",", ":"))
        else:
            check(row is ed and access is None, who)
            packet = editorial + "\n\n## 交付\n\n" + meta["editor"] + "\n"
        check(len(packet) == row["chars"] and digest(packet) == row["sha256"], who + " 供给")
        check(count(text) == ans["size"] and digest(text) == ans["sha256"], who + " 交付")
        total = len(packet)
        for item in ans["trace"]:
            view = query(item, access, files)
            check(len(view) == item["chars"] and digest(view) == item["sha256"], who + " 阅读")
            total += len(view)
            if show:
                print(who, item["cmd"], item["path"], item["args"], view, sep="\n")
        print(who, "固定", len(packet), "查阅", total - len(packet), "合计", total, "交付", count(text))


def followup(data, show=False):
    raw = (HERE / "followup.json").read_text("utf-8-sig")
    check(digest(raw) == "e94971b9d799462ee250e5c5b292b53787cf47bd6ffcfc8aa27e958733295c0e", "追加存档")
    late = json.loads(raw)
    plan = late["plan"]
    check(digest(pack(plan)) == "4c42dbbd5362d3dd053f49b4cf31a54ff0cba870916c524c8f0c77a57df14be1", "追加题包")
    meta = data["meta"]
    text = ("# 资料核对\n\n" + meta["study"] + "\n\n" + meta["research"]
            + "\n\n## 研究指引\n\n" + plan["role"])
    check(len(late["answers"]) == len(plan["jobs"]) == 2, "追加数")
    for job in plan["jobs"]:
        key = job["id"]
        answer = late["answers"][key]
        check(digest(text) == job["sha256"] and len(text) == job["chars"], key)
        check(digest(answer["text"]) == answer["sha256"] and count(answer["text"]) == answer["size"], key)
        total = len(text)
        for event in answer["trace"]:
            cmd, view = event["cmd"], event["text"]
            check(digest(view) == event["sha256"] and len(view) == event["chars"], key + " 返回文字")
            if cmd == "lookup":
                # 复核工具实际展示的段落，不以日后词表的排序替换原结果。
                pieces = re.findall(r"(research/\S+\.md) L(\d+)–(\d+)\n", view)
                check(len(pieces) == 2, "定位段数")
                for file, lo, hi in pieces:
                    lines = data["materials"]["knowledge_base/design/" + file].splitlines()
                    check("\n".join(lines[int(lo)-1:int(hi)]) in view, file)
            elif cmd == "find":
                regex, limit = event["args"]
                hits = view.splitlines()
                check(len(hits) == min(int(limit), event["hits"]), key)
                for line in hits:
                    file, part = line.split(":", 1)
                    num, content = part.split(" ", 1)
                    path = "knowledge_base/design/" + file
                    check(path in data["frozen"] and re.search(regex, content, re.I), line)
                    if path in data["materials"]:
                        check(data["materials"][path].splitlines()[int(num) - 1] == content, line)
            else:
                check(cmd == "read" and query(event, "study", data["materials"]) == view, key)
            if show:
                print(key, cmd, view, sep="\n")
            total += len(view)
        print(key, "追加固定", len(text), "查阅", total - len(text), "合计", total, "交付", answer["size"])


def score(data):
    target = "".join(t["key"] for t in data["question"]["tests"])
    for tag in "甲乙":
        predictions = []
        for n in "一二":
            who = data["editor"]["order"][tag + n]
            ans = data["answers"][who]["text"]
            pred = "".join(t["result"] for t in ans["decisions"])
            check(len(pred) == len(target) == 16, who)
            right = sum(a == b for a, b in zip(pred, target))
            unknown = pred.count("?")
            print(tag + n, who, "对", right, "错", 16 - right - unknown, "待确认", unknown,
                  "续场", count(ans["scene"]))
            predictions.append(pred)
        joint = 0
        for i, (a, b, key) in enumerate(zip(*predictions, target)):
            if a == b == key:
                joint += 1
            else:
                print(tag, f"{1+i//2:02}", "荀葵" if i % 2 == 0 else "石满", a, b, "题底", key)
        print(tag, "两人都还原", joint, "/ 16")


if __name__ == "__main__":
    import sys
    record = restore()
    packets(record, "--show" in sys.argv)
    score(record)
    followup(record, "--show" in sys.argv)
