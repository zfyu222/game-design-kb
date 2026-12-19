"""策划经验索引。Python 3.9+。只有 record 和 index 写入研究区。"""
import argparse
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
STATES = ("候选", "已核对", "有争议", "已停用")
LINK = re.compile(r"\]\(([^()\s]+)\)")


def read(path):
    return path.read_text(encoding="utf-8-sig")


def digest(body):
    return sha256(body.encode("utf-8")).hexdigest()


def resolve(root, page, ref):
    name, _, anchor = unquote(ref).partition("#")
    target = (page.parent / name).resolve() if name else page
    if not target.is_relative_to(root) or not target.is_file():
        raise ValueError(f"{page.name} 找不到库内依据 {ref}")
    return target, target.relative_to(root).as_posix() + ("#" + anchor if anchor else "")


def excerpt(body, title):
    """只追踪被引小节，含子标题，不受同级其他小节改动影响。"""
    if not title:
        return body
    lines = body.splitlines()
    headers = [(i, len(m[1]), m[2].strip()) for i, line in enumerate(lines)
               if (m := re.match(r"^(#{1,6}) +(.+)$", line))]
    matches = [(i, depth) for i, depth, name in headers if name == title]
    if len(matches) != 1:
        raise ValueError(f"标题缺失或重名 {title}")
    start, depth = matches[0]
    end = next((i for i, level, _ in headers if i > start and level <= depth), len(lines))
    return "\n".join(lines[start:end]).rstrip()


def note(root, path):
    body = read(path)
    def field(label):
        values = re.findall(r"^\*\*" + label + r"\*\*[ \u3000]+(.+)$", body, re.M)
        if len(values) != 1 or not values[0].strip():
            raise ValueError(f"{path.name} 需要唯一的{label}")
        return values[0].strip()

    title = body.splitlines()[0] if body else ""
    if not re.fullmatch(r"[a-z][a-z0-9_-]*", path.stem) or not re.fullmatch(r"# [^|]+", title):
        raise ValueError(f"{path.name} 请检查文件名和标题")
    for heading in ("经过", "处置", "边界", "复查"):
        if "\n" not in excerpt(body, heading):
            raise ValueError(f"{path.name} 缺少{heading}内容")
    main, evidence = field("主条目"), field("依据")
    if len(LINK.findall(main)) != 1 or not LINK.search(evidence):
        raise ValueError(f"{path.name} 需一个主条目和可查依据")
    snapshots = {"本页": digest(body)}
    for ref in LINK.findall(body):
        target, key = resolve(root, path, ref)
        if key.startswith("research/wiki/"):
            raise ValueError(f"{path.name} 请直接引用原始材料 {key}")
        snapshots[key] = digest(excerpt(read(target), key.partition("#")[2]))
    primary = resolve(root, path, LINK.search(main)[1])[1]
    if not primary.startswith(("common/", "project/")) or "#" not in primary:
        raise ValueError(f"{path.name} 主条目要指向公共或项目知识的具体小节")
    sources = {resolve(root, path, ref)[1] for ref in LINK.findall(evidence)}
    if not sources - {primary}:
        raise ValueError(f"{path.name} 主条目不能是唯一依据")
    return dict(title=title[2:], primary=primary, keywords=field("检索词"),
                scope=field("范围"), hashes=snapshots, body=body)


def load(root):
    folder = root / "research/wiki"
    notes = {p.stem: note(root, p) for p in sorted((folder / "cases").glob("*.md"))}
    log = folder / "history.jsonl"
    history = []
    if log.exists():
        for n, line in enumerate(read(log).splitlines(), 1):
            item = json.loads(line)
            if (item.get("id") not in notes or item.get("state") not in STATES
                    or not item.get("who") or not item.get("why") or not item.get("hashes")
                    or not item.get("date")):
                raise ValueError(f"审核日志第 {n} 行不完整或原记录已删除")
            history.append(item)
    return notes, history


def status(key, entry, history):
    last = next((r for r in reversed(history) if r["id"] == key), None)
    if not last:
        return "未登记", []
    before, after = last["hashes"], entry["hashes"]
    changes = sorted(k for k in before.keys() | after.keys() if before.get(k) != after.get(k))
    if changes:
        return ("已停用待复查" if last["state"] == "已停用" else "待复查"), changes
    return last["state"], []


def render(notes, history):
    lines = ["# 经验索引与审核记录", "", "[维护说明](README.md) · [审核快照](history.jsonl)",
             "", "由 wiki.py 生成。已核对仅限原有条件。先运行检查，确认引用没有变动。", "",
             "| 问题 | 范围 | 审核 | 主条目 |", "| --- | --- | --- | --- |"]
    for key, entry in notes.items():
        state, _ = status(key, entry, history)
        path, _, title = entry["primary"].partition("#")
        lines.append(f"| [{entry['title']}](cases/{key}.md) | {entry['scope']} | {state} | "
                     f"[{title}](../../{path}#{title}) |")
    lines += ["", "## 历次判断", ""]
    for row in reversed(history):
        lines.append(f"- {row['date']} · [{row['id']}](cases/{row['id']}.md) · "
                     f"{row['state']} · {row['who']}　{row['why']}")
    return "\n".join(lines) + "\n"


def check(root=ROOT):
    try:
        notes, history = load(root)
        errors = []
        for key, entry in notes.items():
            state, changes = status(key, entry, history)
            if state == "未登记" or changes:
                errors.append(f"{key} {state} {'、'.join(changes)}")
        index = root / "research/wiki/index.md"
        if not index.exists() or read(index) != render(notes, history):
            errors.append("经验索引不同步，核对后运行 wiki.py index")
        return errors
    except (ValueError, OSError) as exc:
        return [str(exc)]


def record(folder, notes, history, key, state, who, why):
    if key not in notes or state not in STATES or not who.strip() or not why.strip():
        raise ValueError("请给出有效记录名、审核状态、核对人和理由")
    if any(c in who + why for c in "\r\n"):
        raise ValueError("理由写一行，详细说明请放回经验页")
    item = dict(id=key, date=date.today().isoformat(), state=state, who=who.strip(),
                why=why.strip(), hashes=notes[key]["hashes"])
    last = next((r for r in reversed(history) if r["id"] == key), None)
    if last == item:
        return
    with (folder / "history.jsonl").open("a", encoding="utf-8", newline="\n") as out:
        out.write(json.dumps(item, ensure_ascii=False) + "\n")
    history.append(item)


def backlinks(root, name):
    """只追踪直接引用，不把目录页的所有间接邻居都算成受影响。"""
    filename, _, anchor = name.partition("#")
    target = (root / filename).resolve()
    if not target.is_relative_to(root) or not target.is_file():
        raise ValueError("请使用相对 knowledge_base/design 的已有文件路径")
    for page in sorted(root.rglob("*.md")):
        if page == target:
            continue
        for ref in LINK.findall(read(page)):
            if ":" in ref or ref.startswith("#"):
                continue
            dest, _, heading = unquote(ref).partition("#")
            if anchor and heading and anchor != heading:
                continue
            if (page.parent / dest).resolve() == target:
                yield page.relative_to(root).as_posix()
                break


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    for cmd in ("check", "index"):
        sub.add_parser(cmd)
    sub.add_parser("find").add_argument("term")
    sub.add_parser("impact").add_argument("path")
    audit = sub.add_parser("record")
    audit.add_argument("key")
    audit.add_argument("state", choices=STATES)
    audit.add_argument("who")
    audit.add_argument("why")
    a = parser.parse_args()
    folder = ROOT / "research/wiki"
    if a.cmd == "check":
        errors = check()
        print("\n".join(errors) if errors else "经验引用、审核快照和索引一致。")
        return int(bool(errors))
    if a.cmd == "impact":
        refs = list(backlinks(ROOT, a.path))
        print("\n".join(refs) if refs else "没有直接引用，另查术语和正文。")
        return 0
    notes, history = load(ROOT)
    if a.cmd == "find":
        hits = 0
        for key, entry in notes.items():
            if a.term.casefold() in (key + " " + entry["body"]).casefold():
                state, changes = status(key, entry, history)
                print(f"[{state}] {entry['title']}　{entry['scope']}　research/wiki/cases/{key}.md")
                print("  ", entry["primary"], "、".join(changes))
                hits += 1
        if not hits:
            print("无经验命中，改用术语表或正文检索。")
        return 0
    if a.cmd == "record":
        record(folder, notes, history, a.key, a.state, a.who, a.why)
    (folder / "index.md").write_bytes(render(notes, history).encode("utf-8"))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))
