"""复制到临时项目运行原版，不修改游戏。"""
import subprocess, os, shutil, tempfile
from pathlib import Path
from prep import REPO, P, read

def run():
    exe=os.environ.get("GODOT_BIN") or shutil.which("godot") or r"D:\Work\Godot\bin\Godot_v4.8-stable_win64_console.exe"
    assert read(REPO/"game/areas/camp/camp.gd").startswith(read(P/"camp.gd.txt")), "营地逻辑已变，先复查题面"
    with tempfile.TemporaryDirectory(prefix="cg-camp-check-") as tmp:
        dest=Path(tmp)
        shutil.copytree(REPO/"game",dest/"game")
        shutil.copyfile(REPO/"project.godot",dest/"project.godot")
        shutil.copyfile(P/"verify_camp.gd.txt",dest/"check.gd")
        out=subprocess.run([exe,"--headless","--path",tmp,"--script","res://check.gd","--quit-after","120"],
            stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=30)
        text=out.stdout.decode("utf8",errors="replace")
        print(text)
        assert out.returncode==0 and "PASS camp:" in text and "ERROR:" not in text


if __name__=="__main__":
    run()
