"""用术语表按需翻到主条目。只查 Markdown，不需要索引服务。Python 3.9+。"""
import argparse
from pathlib import Path
import re
from urllib.parse import unquote

DESIGN = Path(__file__).resolve().parents[1]
GLOSSARY = DESIGN / "common/glossary.md"


def normalize(value):
    return " ".join(value.casefold().split())


def _rows():
    for line in GLOSSARY.read_text(encoding="utf-8-sig").splitlines():
        found = re.match(r"^\| ([^|]+?) \| \[\x60([a-z_]+)\x60\]\(([^)]+)\) \| (.+?) \|", line)
        if found:
            title, key, ref, help_text = found.groups()
            short = re.match(r"^\*\*([^*]+)\*\* ", help_text)
            if short:
                help_text = help_text[short.end():]
            # 同义提醒可以带链接，链接的路径本身不参与命中。
            hint = re.sub(r"\[([^]]+)\]\([^)]+\)", r"\1", help_text)
            yield (title, key, ref, hint), short.group(1) if short else ""


def entries():
    for row, _ in _rows():
        yield row


def quick_answers():
    return {row[1]: answer for row, answer in _rows() if answer}


def section(ref):
    name, _, anchor = unquote(ref).partition("#")
    file = (GLOSSARY.parent / name).resolve()
    if not file.is_relative_to(DESIGN) or file.suffix != ".md":
        raise ValueError(ref)
    lines = file.read_text(encoding="utf-8-sig").splitlines()
    headings = [(i, match[2]) for i, line in enumerate(lines)
                if (match := re.match(r"^(#{1,6}) +(.+?)\s*$", line))]
    indexes = [n for n, (_, title) in enumerate(headings) if title == anchor] if anchor else [0]
    if len(indexes) != 1:
        raise ValueError("标题缺失或重名 " + ref)
    pos = indexes[0]
    start, _ = headings[pos]
    stop = headings[pos + 1][0] if pos + 1 < len(headings) else len(lines)
    while stop > start and not lines[stop - 1].strip():
        stop -= 1
    text = "\n".join(lines[start:stop])
    if not anchor and len(headings) > 1:
        text += "\n可继续看　" + " · ".join(f"{i+1} {title}" for i, title in headings[1:])
    return f"{file.relative_to(DESIGN).as_posix()} L{start+1}–{stop}", text


def match(row, term):
    title, key, _, hint = row
    names = [normalize(t) for t in title.split(" · ")]
    if key == term or term in names:
        return 0
    if term in normalize(title) or term in key:
        return 1
    return 2 if term in normalize(hint) else 3


def lookup(terms, expand=False, limit=1):
    table = list(entries())
    quick = quick_answers()
    seen, expanded, output = set(), set(), []
    for query in terms:
        word, marker, heading = query.partition("#")
        term = normalize(word)
        ranked = sorted((match(row, term), n) for n, row in enumerate(table) if term)
        hits = [table[n] for score, n in ranked if score < 3]
        if not hits:
            output.append(f"术语表未命中「{query}」，可换短词或在 knowledge_base/design/common/guide.md 按问题选课。")
            continue
        # 两个标题都含「关系」时，排在前面的「支配关系」不是更可靠的命中。
        if limit == 1 and len(hits) > 1 and ranked[0][0] == ranked[1][0]:
            tied = [table[n][0].split(" · ")[0] for score, n in ranked if score == ranked[0][0]]
            labels = "、".join(tied[:5]) + ("等" if len(tied) > 5 else "")
            output.append(f"「{word}」可能指{labels}。可用全称再查，或用 -n {len(hits)} 列出所有命中。")
            continue
        for title, key, ref, hint in hits[:limit]:
            if marker:
                if not heading.strip():
                    output.append(f"请在「{word}#」后填完整的小标题。")
                    break
                ref = ref.partition("#")[0] + "#" + heading.strip()
            try:
                start, text = section(ref)
            except ValueError:
                if not marker:
                    raise
                output.append(f"「{key}」没有唯一的「{heading}」标题。用 {key} --read 查原文定位。")
                continue
            if (key, start) in seen:
                continue
            seen.add((key, start))
            content = text if expand and start not in expanded else hint
            if not marker and key in quick:
                content = quick[key] + "\n" + content
            expanded.add(start)
            output.append(f"{key}　{title}　{start}\n" + content)
        if len(hits) > limit:
            output.append(f"「{query}」另有 {len(hits)-limit} 个词条。可用 -n {len(hits)} 查看。")
    return "\n\n".join(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="每个短词优先查概念 ID、标题、同义提醒。路径从 knowledge_base/design 起。")
    parser.add_argument("terms", metavar="词", nargs="+", help="短词、概念 ID，或用 ID#小标题 取同页的一节")
    parser.add_argument("-n", type=int, default=1, help="每词最多查几条，默认 1。首位并列时先列候选名")
    parser.add_argument("--read", action="store_true", help="展开定位段。指向整页时只取开头和小标题")
    options = parser.parse_args()
    if options.n < 1:
        parser.error("-n 至少为 1")
    print(lookup(options.terms, options.read, options.n))
