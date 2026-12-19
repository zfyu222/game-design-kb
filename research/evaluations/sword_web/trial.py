"""在临时副本复用《师妹的木剑》，不改 CGame 的启动配置。"""
from pathlib import Path
import os,shutil,subprocess,sys,tempfile
P=Path(__file__).resolve().parent
BASE=P.parent/'camp_return'
ROOT=P.parents[4]
def prepare(d):
    shutil.copytree(ROOT/'game',d/'game')
    shutil.copyfile(ROOT/'project.godot',d/'project.godot')
    scene=d/'game/areas/camp/camp.tscn'
    s=scene.read_text(encoding='utf8')
    old='res://game/areas/camp/camp.gd'
    assert s.count(old)==1
    scene.write_text(s.replace(old,'res://web.gd'),encoding='utf8')
    shutil.copyfile(BASE/'drafts.json',d/'drafts.json')
    shutil.copyfile(BASE/'trial.gd.txt',d/'sword.gd')
    for key in ['web','check']:
        shutil.copyfile(P/(key+'.gd.txt'),d/(key+'.gd'))
def run(play=False):
    engine=os.environ.get('GODOT_BIN') or r'D:\Work\Godot\bin\Godot_v4.8-stable_win64_console.exe'
    with tempfile.TemporaryDirectory(prefix='pine-school-') as tmp:
        prepare(Path(tmp))
        cmd=[engine,'--path',tmp]
        if play:
            subprocess.run(cmd,check=True)
            return
        proc=subprocess.run(cmd+['--headless','--script','res://check.gd','--quit-after','900'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=55)
        s=proc.stdout.decode('utf8',errors='replace')
        print(s)
        if proc.returncode or 'ERROR:' in s or 'PASS web' not in s:
            raise SystemExit(1)
if __name__=='__main__':run('--play' in sys.argv)
