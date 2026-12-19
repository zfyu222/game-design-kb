"""隔离运行。默认回放，--play 试玩。"""
import os,sys,shutil,subprocess,tempfile
from pathlib import Path
P=Path(__file__).resolve().parent
ROOT=P.parents[4]
FAULTS={
    "未交先播完成句":("line = CLUE",'line = "就是它！听，山谷那边也回了两声。"'),
    "先捡就知道失主":("quest = EARLY if quest == Quest.NEW else Quest.FOUND","quest = Quest.FOUND"),
    "开口自动交还":("line = CLUE","line = CLUE\n\t\tquest = Quest.COMPLETE"),
    "交还只有鼠标能用":("event.keycode == KEY_F","event.keycode == KEY_G"),
    "面板截走关闭点击":("dialogue.mouse_filter = Control.MOUSE_FILTER_IGNORE","dialogue.mouse_filter = Control.MOUSE_FILTER_STOP"),
    "交完又能捡":("quest in [Quest.NEW, Quest.SEARCHING]","quest in [Quest.NEW, Quest.SEARCHING, Quest.COMPLETE]"),
}

def run(play=False,fault=None):
    exe=os.environ.get("GODOT_BIN") or shutil.which("godot") or r"D:\Work\Godot\bin\Godot_v4.8-stable_win64_console.exe"
    with tempfile.TemporaryDirectory(prefix="early-whistle-") as tmp:
        dest=Path(tmp)
        shutil.copytree(ROOT/"game",dest/"game")
        config=(ROOT/"project.godot").read_text(encoding="utf8")
        (dest/"project.godot").write_text(config.replace('config/name="CGame"','config/name="CGame Whistle Trial"'),encoding="utf8")
        scene=dest/"game/areas/camp/camp.tscn"
        text=scene.read_text(encoding="utf8")
        path="res://game/areas/camp/camp.gd"
        assert text.count(path)==1
        scene.write_text(text.replace(path,"res://trial.gd"),encoding="utf8")
        for key in ["trial","check"]:
            shutil.copyfile(P/(key+".gd.txt"),dest/(key+".gd"))
        if fault:
            target=dest/"trial.gd"
            text=target.read_text(encoding="utf8")
            old,new=FAULTS[fault]
            assert text.count(old)==1
            target.write_text(text.replace(old,new),encoding="utf8")
        cmd=[exe,"--path",tmp]
        if play:
            subprocess.run(cmd,check=True)
            return
        result=subprocess.run(cmd+["--headless","--script","res://check.gd","--quit-after","100"],
            stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=25)
        out=result.stdout.decode("utf8",errors="replace")
        if fault and "Assertion failed" in out and "Parse Error" not in out and "PASS early:" not in out:
            print("检出",fault)
            return
        print(out)
        if fault or result.returncode or "ERROR:" in out or "PASS early:" not in out:
            sys.exit(1)
if __name__=="__main__":
    run("--play" in sys.argv)
    if "--faults" in sys.argv:
        for fault in FAULTS:
            run(fault=fault)
