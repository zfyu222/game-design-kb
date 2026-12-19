"""作者选读工具。只读取所属快照内的公共 Markdown。"""
import sys,json
from pathlib import Path
root=Path(__file__).resolve().parent
src=root.parent/(root/"where").read_text(encoding="utf8")
log=root/"log.jsonl"
key=" ".join(sys.argv[1:]).strip()
if log.exists() and len(log.read_text(encoding="utf8").splitlines())>=3:
    raise SystemExit("选读次数用完")
files={p.relative_to(src).as_posix():p.read_text(encoding="utf8-sig") for p in sorted(src.rglob("*.md"))}
if key=="list":
    result="\n".join(files)
elif key in files:
    result=files[key]
else:
    result="\n".join(f"{f} {line}" for f,s in files.items() for line in s.splitlines() if key and key in line) or "未命中，可换短词"
result=result[:1800]
with log.open("a",encoding="utf8") as f:
    f.write(json.dumps([key,result],ensure_ascii=False)+"\n")
print(result)
