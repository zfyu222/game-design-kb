"""复查实测目录或存档哈希，按模型和题序核查查阅摘要。"""
from audit import *
base=read('../methods/manifest.json')['old']
def snapshot(tmp,k):
    folder=tmp/k/'knowledge_base/design'
    return {p.relative_to(folder).as_posix():digest(p) for p in folder.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
def verify(tmp=None):
    edits=read('edits.json') if (HERE/'edits.json').exists() else None
    if tmp:
        changed={n:h for n,h in snapshot(tmp,'B').items() if base.get(n)!=h}
        assert set(changed)=={'common/core.md','common/topics/agency/patterns.md'}
        store('edits.json',changed)
        edits=changed
    assert edits
    for k in TAGS:
        mode=config(k)[2]
        library={} if mode=='c' else base|edits if mode=='p' else base
        if tmp:
            files=snapshot(tmp,k)
            assert files==library,(k,set(files.items())^set(library.items()))
        r=read(k+'.json')
        seen=[]
        for t in r['tools']:
            if 'sha256' in t:
                n=t['path'].removeprefix('knowledge_base/design/')
                assert library[n]==t['sha256']
                seen.append(n)
        print(k,mode,'常驻摘要', 'common/core.md' in seen,'成功读取',len(seen),'例子',any(t['example'] for t in r['tools']))
if __name__=='__main__':
    verify(Path(sys.argv[1]) if len(sys.argv)>1 else None)
