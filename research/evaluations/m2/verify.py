"""复算 M2 两轮匿名对照、按需查阅记录和任务排演，使用 Python 标准库。"""
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
from statistics import mean
from collections import defaultdict

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
LABEL = {"design": "策划", "review": "设计评审", "research": "策划研究"}


def digest(value):
    return sha256(value.encode("utf-8")).hexdigest()


def source_digest(value):
    # 三位出题者以相同格式保存原题，末尾没有额外换行。
    return digest(json.dumps(value, ensure_ascii=False, indent=2))


def read(path):
    return path.read_text(encoding="utf-8-sig")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def get_text(name, manifest, version):
    record = manifest["files"][version][name]
    current = read(ROOT / record["path"])
    if digest(current) != record["sha256"]:
        for new, previous in record.get("restore", []):
            if current.count(new) != 1:
                return None
            current = current.replace(new, previous)
    if digest(current) != record["sha256"]:
        return None
    require(len(current) == record["chars"], name)
    return current


def packet(task, response, manifest):
    body = (manifest["prompt"] + "\n\n" + LABEL[task["role"]] + "　"
            + task["title"] + "\n" + task["brief"])
    for item in manifest["groups"][str(response["wave"])][response["group"]]:
        name = task["role"] if item == "role" else item
        text = get_text(name, manifest, response["v"])
        if text is None:
            return None
        body += "\n\n" + text.strip()
    return body + "\n"


def check_wave(wave, manifest):
    by_group = defaultdict(list)
    seen = set()
    mismatches = []
    agreement = []
    results = {}
    for task in wave["tasks"]:
        key = task["id"]
        expected = set(manifest["groups"][str(wave["wave"])])
        groups = set()
        results[key] = {}
        for row in task["responses"]:
            alias, group = row["alias"], row["group"]
            require(alias not in seen and group not in groups, alias)
            require(row["v"] == "v" + str(wave["wave"]), alias + " version")
            seen.add(alias)
            groups.add(group)
            require(row["id"] == key, alias)
            answer = row["answer"]
            require(0 < len(answer) == row["length"] <= 360, alias + " answer length")
            require(digest(answer) == row["answer_sha256"], alias + " answer hash")
            msg = packet(task, dict(row, wave=wave["wave"]), manifest)
            if msg is None:
                mismatches.append(alias)
            else:
                require(len(msg) == row["chars"] and digest(msg) == row["hash"], alias + " packet")
            judges = row["judges"]
            require(set(judges) == {"a", "b"}, alias)
            for grade in judges.values():
                require(len(grade["s"]) == len(grade["why"]) == 5, alias)
                require(all(x in (0, 1, 2) for x in grade["s"]), alias)
                require(all(s.strip() for s in grade["why"]), alias)
                require(len(grade["hit"]) == 3 and all(x in (0, 1) for x in grade["hit"]), alias)
                require(isinstance(grade["errors"], list), alias)
            agreement.extend(a == b for a, b in zip(judges["a"]["s"], judges["b"]["s"]))
            pts = [sum(judges[k]["s"]) for k in ("a", "b")]
            results[key][group] = mean(pts)
            if key != "Q0":
                by_group[group].append(row)
        require(groups == expected, key)
        print(key, "  ".join(f"{g}={score:.1f}" for g, score in results[key].items()))
    require(set(wave["readers"]) == {"a", "b"}, "reader ids")
    for ids in wave["readers"].values():
        require(len(ids) == len(seen) and set(ids) == seen, "reader order")
    for group, rows in by_group.items():
        scores = [j["s"] for r in rows for j in r["judges"].values()]
        print(f"{group} new={len(rows)} mean={mean(map(sum, scores)):.2f}",
              "dimensions", *(f"{mean(v):.2f}" for v in zip(*scores)),
              f"input={mean(r['chars'] for r in rows):.1f}",
              f"output={mean(r['length'] for r in rows):.1f}")
    print("identical dimension ratings", sum(agreement), "/", len(agreement))
    if mismatches:
        print("Sources changed. Historical packet verification skipped for", *mismatches)
    else:
        print("verified input packets", len(seen))
    return seen


def check_routes():
    data = json.loads(read(HERE / "routes.json"))
    require(data["source_sha256"] in read(HERE / "followup.md"), "retrieval source")
    keys = ["id", "role", "brief", "checks"]
    original = [{k: t[k] for k in keys} for t in data["tasks"]]
    require(source_digest(original) == data["source_sha256"], "retrieval problems")
    require([t["id"] for t in original] == ["T1", "T2", "T3"], "retrieval ids")
    require(len(data["repeats"]) == len(original), "retrieval repeat count")
    for spec, rerun in zip(original, data["repeats"]):
        require({k: rerun[k] for k in keys} == dict(spec, id=spec["id"] + "b"),
                spec["id"] + " repeat task")
    for task in data["tasks"] + data["repeats"]:
        calls = task["reads"]
        require(digest(task["answer"]) == task["answer_sha256"], task["id"] + " answer")
        require(calls and all(v["cmd"] in ("read", "find", "epub") and v["chars"] >= 0
                              for v in calls), task["id"] + " retrievals")
        totals = {kind: sum(v["chars"] for v in calls if v["cmd"] == kind)
                  for kind in ["read", "find", "epub"]}
        require(totals == task["totals"] and task["answer"].strip(), task["id"])
        print(task["id"], len(calls), "retrievals", sum(totals.values()), "characters")


def check_field(manifest):
    data = json.loads(read(HERE / "field.json"))
    require(digest(read(HERE / "field_protocol.md")) == data["protocol_sha256"], "field protocol")
    spec = {k: data[k] for k in ("brief", "checks", "feasibility")}
    require(source_digest(spec) == data["source_sha256"], "field problem")
    keys = [item["id"] for item in data["checks"]]
    require(keys == [f"K{i}" for i in range(1, 9)], "field criteria")
    require(set(data["reader_order"]) == {"a", "b"}, "field reviewers")
    aliases = set()
    groups = defaultdict(int)
    for row in data["answers"]:
        alias, g = row["alias"], row["group"]
        require(alias not in aliases and g in ("A", "C", "D", "E"), alias)
        groups[g] += 1
        aliases.add(alias)
        require(digest(row["answer"]) == row["answer_hash"], alias + " answer hash")
        require(0 < len(row["answer"]) == row["length"] <= 900, alias + " answer length")
        instructions = (data["extra"].replace(" ID ", " " + alias + " ")
                        if g == "E" else data["default"])
        message = data["prompt"] + "\n" + instructions + "\n\n" + data["brief"] + "\n"
        kinds = manifest["groups"]["2"]["D" if g == "E" else g]
        require(row["files"] == ["design" if k == "role" else k for k in kinds], alias)
        for name in row["files"]:
            body = get_text(name, manifest, "v2")
            if body is None:
                print("Source changed. Historical packet verification skipped for", alias)
                break
            message += "\n" + body.strip() + "\n"
        else:
            require(digest(message) == row["hash"] and len(message) == row["chars"], alias)
        require(sum(v["chars"] for v in row["lookups"]) == row["lookup_chars"], alias)
        require(g == "E" or not row["lookups"], alias + " lookup condition")
        require(set(row["judges"]) == {"a", "b"}, alias + " judges")
        for reader in ("a", "b"):
            grades = row["judges"][reader]
            require(set(grades) == set(keys), alias)
            require(all(s in {"P", "X", "U"} and why.strip() for s, why in grades.values()), alias)
        pairs = ["".join(row["judges"][k][q][0] for k in ("a", "b")) for q in keys]
        print("field", g, alias, "agreed pass", pairs.count("PP"), "/", len(keys),
              "agreed conflict", pairs.count("XX"), "disputed", sum(x != y for x, y in pairs),
              "non-space answer", len("".join(row["answer"].split())),
              "characters", row["chars"] + row["lookup_chars"])
    require(groups == dict.fromkeys("ACDE", 2), "field sample sizes")
    for order in data["reader_order"].values():
        require(len(order) == len(aliases) and set(order) == aliases, "field reader order")


def check_probe(manifest):
    data = json.loads(read(HERE / "probe.json"))
    setup = data["setup"]
    require(digest(json.dumps(setup, ensure_ascii=False, indent=2) + "\n")
            == "0f0464e35a37dc3ae1aca8994584e4188c826c61f46a503e12df84b5d83131cf",
            "targeted test setup")
    require(source_digest(data["source"]) == setup["source_sha256"], "targeted problem")
    require(len(data["source"]["checks"]) == 3, "targeted criteria")
    versions = {"after": setup["after"], "before": setup["after"].replace(setup["added"], "")}
    for name, skill in versions.items():
        require(digest(skill) == setup[name + "_sha256"], name + " review skill")
    core = get_text("core", manifest, "v2")
    if core is not None:
        require(digest(core) == setup["core_sha256"], "targeted core")
    aliases = set()
    counts = defaultdict(int)
    for row in data["answers"]:
        alias, version = row["alias"], row["version"]
        require(alias not in aliases and version in versions, alias)
        aliases.add(alias)
        counts[version] += 1
        require(digest(row["answer"]) == row["answer_sha256"], alias + " answer")
        require(0 < len(row["answer"]) == row["length"] <= 650, alias + " length")
        if core is not None:
            parts = [setup["prompt"], data["source"]["brief"], core.strip(), versions[version].strip()]
            packet_text = "\n\n".join(parts) + "\n"
            require(len(packet_text) == row["chars"] and digest(packet_text) == row["hash"], alias)
        else:
            print("Source changed. Historical packet verification skipped for", alias)
        require(set(row["judges"]) == {"a", "b"}, alias + " judges")
        for grades in row["judges"].values():
            require(len(grades) == 3 and all(s in {"P", "X", "U"} and why.strip()
                                             for s, why in grades), alias)
        print("probe", version, alias, *["".join(item[0] for item in row["judges"][key])
                                         for key in ("a", "b")])
    require(counts == {"before": 2, "after": 2}, "probe sample sizes")
    require(set(data["reader_order"]) == {"a", "b"}, "probe reviewers")
    for order in data["reader_order"].values():
        require(len(order) == len(aliases) and set(order) == aliases, "probe reader order")


def check_sugar():
    """只计最终实际落盘序列，每盘恰收两颗。"""
    def score(colors, plates):
        regular = sum(2 if len({c for c, p in zip(colors, plates) if p == side}) == 1 else 1
                      for side in "左右")
        bonuses = sum(colors[i] == colors[i + 1] and plates[i] == plates[i + 1]
                      for i in (1, 2))
        return regular + bonuses

    all_colors = set(permutations("红红蓝蓝"))
    all_plates = set(permutations("左左右右"))
    best = []
    tray = defaultdict(set)
    for colors in all_colors:
        for i in (1, 2):
            tray[colors[:i + 1]].add(colors[i] == colors[i + 1])
        high = max(score(colors, plates) for plates in all_plates)
        simple = tuple("左" if c == "红" else "右" for c in colors)
        require(score(colors, simple) == high, "single-player allocation")
        best.append(high)
    require({k for k, choices in tray.items() if len(choices) > 1}
            == {tuple("红蓝"), tuple("蓝红")}, "ambiguous tray")
    require(sorted(best) == [4, 4, 5, 5, 5, 5], "maximum points")
    print("sugar", len(all_colors) * len(all_plates), "allocations, maxima", sorted(best))


def check_rehearsal():
    """只演算《替她走两步》的开摊组合。数字为录音编号，0 代表昨夜的①。"""
    page = read(HERE / "rehearsal.md")
    text = page.split("## 交付正文")[1].split("## 先演这几条")[0].strip()
    length = len("".join(text.split()))
    require(length <= 900 and f"正文共 {length} 个非空白字符" in page, "rehearsal length")
    voices = {s for s in text if "①" <= s <= "⑳"}
    require(voices == set("①②③④⑤⑥⑦⑧⑨⑩⑪"), "rehearsal voices")
    states = set()
    pending = [(0, "未问", False)]
    while pending:
        current = pending.pop()
        voice, stove, acted = current
        if current in states:
            continue
        states.add(current)
        if not voice:
            pending.extend((choice, stove, acted) for choice in (1, 2))
            if stove in ("白", "梅"):
                pending.append((9 if stove == "白" else 10, stove, acted))
        if stove == "未问":
            pending.append((voice, "待答", acted))
        if stove == "待答":
            pending.extend((voice, choice, acted) for choice in ("白", "梅"))
            if voice in (1, 2) and not acted:
                pending.append((voice, stove, True))
    # 已办处的回访不改变状态。开摊前已确认的表演会收尾。
    incorrect = {(v, s, a) for v, s, a in states if (v in (2, 10)) != (s == "梅")}
    tickets = sum(s == "梅" for v, s, a in states)
    looks = sum(a for v, s, a in incorrect)
    require((len(states), len(incorrect), tickets, looks) == (20, 8, 6, 3), "rehearsal")
    print("rehearsal", len(states), "openings,", len(incorrect), "first table free,",
          tickets, "voucher spent,", looks, "looks into fog")


def main():
    manifest = json.loads(read(HERE / "materials.json"))
    require(digest(read(HERE / "protocol.md")) == manifest["protocol_sha256"], "protocol changed")
    require(digest(read(HERE / "followup.md")) == manifest["followup_sha256"], "followup changed")
    used = set()
    original = []
    scores = []
    for number, keys in [(1, ["Q0", "N1", "N2", "N3", "N4", "N5"]), (2, ["N6", "N7", "N8"])]:
        wave = json.loads(read(HERE / f"round{number}.json"))
        print("Round", number)
        require([t["id"] for t in wave["tasks"]] == keys and wave["wave"] == number, "task ids")
        aliases = check_wave(wave, manifest)
        require(used.isdisjoint(aliases), "alias repeated across rounds")
        used.update(aliases)
        for task in wave["tasks"]:
            if task["id"] != "Q0":
                original.append({k: task[k] for k in ("id", "role", "title", "brief", "checks", "pitfall")})
            scores.extend(sum(g["s"]) for r in task["responses"] for g in r["judges"].values())
    require(source_digest(original) == manifest["bank_sha256"] and
            manifest["bank_sha256"] in read(HERE / "protocol.md"), "original question bank")
    print("full marks", scores.count(10), "/", len(scores))
    print("verified answers", len(used))
    check_routes()
    check_field(manifest)
    check_probe(manifest)
    check_rehearsal()
    check_sugar()


if __name__ == "__main__":
    main()
