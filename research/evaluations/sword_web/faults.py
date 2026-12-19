"""只在临时副本中逐次改坏一条规则，要求测试确实走到断言失败。"""
import subprocess,tempfile,os
from trial import prepare,Path
faults=[
    ('问完算泄密','"chat":\n\t\t\ttalk','"chat":\n\t\t\ttip=Tip.OFFER\n\t\t\ttalk'),
    ('阿石隔林知情','tip=Tip.OFFER','tip=Tip.OFFER\n\t\t\ttrust_lost=true'),
    ('换教法仍只教盯剑','tip=Tip.FEINT','tip=Tip.WATCH'),
    ('不捎话也能陪练','if reported:\n\t\titems.append','if fate!=Fate.OPEN:\n\t\titems.append'),
    ('退赛后练错了招','if fate==Fate.OUT:\n\t\treturn [','if false:\n\t\treturn ['),
    ('坦白后仍能看私招','if trust_lost:', 'if false:')
]
def check(name,old,new):
    with tempfile.TemporaryDirectory(prefix='pine-') as tmp:
        d=Path(tmp)
        prepare(d)
        p=d/'web.gd'
        s=p.read_text(encoding='utf8')
        assert s.count(old)==1
        p.write_text(s.replace(old,new),encoding='utf8')
        exe=os.environ.get('GODOT_BIN') or r'D:\Work\Godot\bin\Godot_v4.8-stable_win64_console.exe'
        proc=subprocess.run([exe,'--headless','--path',tmp,'--script','res://check.gd','--quit-after','150'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=30)
        s=proc.stdout.decode('utf8',errors='replace')
        assert 'Parse Error' not in s and 'Assertion failed' in s and 'PASS web' not in s,(name,s[:280])
        print('检出',name)
if __name__=='__main__':
    for f in faults: check(*f)
