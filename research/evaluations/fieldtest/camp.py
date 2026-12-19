"""将营地场景副本交给 Godot。使用 --play 试玩，默认逐条重放。"""
import argparse
from pathlib import Path
import shutil
import os
import json
import subprocess
import sys
import tempfile
sys.dont_write_bytecode = True
from replay import HERE, State, entry, audit, ARMS, FIXES

ROOT = HERE.parents[4]
EXTRA = ["PTETCTQTDH"] + [new for _,new in FIXES.values()]
# 只导出通过前置条件的完整路径，逐步生成预期结果。
def build_rows():
    paths = {tag: entry(tag)[1] for tags in ARMS.values() for tag in tags}
    paths["extra"] = EXTRA
    rows = []
    for tag, strings in paths.items():
        for seq in strings:
            if audit(seq)[1]:
                print("跳过",tag,audit(seq)[1])
                continue
            s = State()
            frames = [s.view()]
            for key in seq:
                s = s.step(key)
                frames.append(s.view())
            rows.append(dict(tag=tag, seq=seq, frames=frames))
    return rows


def launch():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play",action="store_true")
    parser.add_argument("--short",action="store_true",help="用更短的交哨提示进行首次试玩")
    parser.add_argument("--godot", default=os.environ.get("GODOT_BIN") or shutil.which("godot") or
                        r"D:\Work\Godot\bin\Godot_v4.8-stable_win64_console.exe")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="camp-letter-") as tmp:
        dest = Path(tmp)
        shutil.copytree(ROOT/"game",dest/"game")
        config = (ROOT/"project.godot").read_text(encoding="utf8")
        (dest/"project.godot").write_text(config.replace('config/name="CGame"','config/name="CGame Letter Trial"'),encoding="utf8")
        scene = dest/"game/areas/camp/camp.tscn"
        original = scene.read_text(encoding="utf8")
        assert original.count("res://game/areas/camp/camp.gd")==1
        scene.write_text(original.replace("res://game/areas/camp/camp.gd","res://letter.gd"),encoding="utf8")
        for script in ("letter.gd","exercise.gd"):
            shutil.copy2(HERE/script,dest/script)
        cmd = [args.godot,"--path",tmp]
        if args.play:
            subprocess.run(cmd+(["--","short"] if args.short else []),check=True)
            return
        (dest/"cases.json").write_text(json.dumps(build_rows()),encoding="utf8")
        run = subprocess.run(cmd+["--headless","--script","res://exercise.gd","--quit-after","600"]+(["--","short"] if args.short else []),
                             stderr=subprocess.STDOUT,stdout=subprocess.PIPE,timeout=40)
        output = run.stdout.decode("utf8",errors="replace")
        print(output)
        if run.returncode or "ERROR:" in output or "PASS letter" not in output:
            sys.exit(1)


if __name__ == "__main__":
    launch()
