"""在临时目录里用现行营地资源跑原版或候选。正式场景与全局配置不变。"""
from pathlib import Path
import os,sys,subprocess,tempfile,shutil
P=Path(__file__).resolve().parent
ROOT=P.parents[4]
def run(mode):
    engine=os.environ.get('GODOT_BIN') or r'D:\Work\Godot\bin\Godot_v4.8-stable_win64_console.exe'
    with tempfile.TemporaryDirectory(prefix='camp-return-') as tmp:
        dest=Path(tmp)
        shutil.copytree(ROOT/'game',dest/'game')
        shutil.copyfile(ROOT/'project.godot',dest/'project.godot')
        if mode!='base':
            scene=dest/'game/areas/camp/camp.tscn'
            source=scene.read_text(encoding='utf8')
            path='res://game/areas/camp/camp.gd'
            assert source.count(path)==1
            scene.write_text(source.replace(path,'res://trial.gd'),encoding='utf8')
            shutil.copyfile(P/'trial.gd.txt',dest/'trial.gd')
            shutil.copyfile(P/'drafts.json',dest/'drafts.json')
        cmd=[engine,'--path',tmp]
        if mode=='play':
            version=next((s for s in sys.argv if s in ('P','O','B','X','F','N')),'P')
            subprocess.run(cmd+['--',version],check=True)
            return
        shutil.copyfile(P/(mode+'.gd.txt'),dest/'check.gd')
        result=subprocess.run(cmd+['--headless','--script','res://check.gd','--quit-after','500'],
            stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=40)
        s=result.stdout.decode('utf8',errors='replace')
        print(s)
        if result.returncode or 'ERROR:' in s or 'PASS '+mode not in s:
            raise SystemExit(1)
if __name__=='__main__':
    if '--play' in sys.argv:run('play')
    else:
        run('base')
        if '--base' not in sys.argv:run('check')
