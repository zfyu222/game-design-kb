"""每轮内打散题序。两位评审看到相反的左右顺序。"""
from collect import HERE, split, digest, TITLES
import json, sys, random
def pack(tags):
    data={tag:split((HERE/f"{tag}.txt").read_text(encoding='utf-8')) for tag in tags}
    manifest=HERE/(tags+'.key.json')
    if manifest.is_file():
        key=json.loads(manifest.read_text(encoding='utf8'))
    else:
        rand=random.SystemRandom()
        key=[]
        for a,b in (tags[:2],tags[2:]):
            for title in TITLES:
                key.append([title, *rand.sample([a,b],2)])
        rand.shuffle(key)
        manifest.write_bytes(json.dumps(key,ensure_ascii=False,indent=1).encode())
    for panel in ('east','west'):
        lines=[]
        for i,(title,a,b) in enumerate(key,1):
            if panel=='west':a,b=b,a
            lines.extend([f"第{i}对", "甲稿\n"+data[a][title], "乙稿\n"+data[b][title]])
        doc=('\n\n'.join(lines)+'\n').encode()
        output=HERE/(panel+str('K' in tags)+'.txt')
        if output.exists():assert output.read_bytes()==doc
        else:output.write_bytes(doc)
        print(output.name,digest(output))
if __name__=='__main__':
    pack(sys.argv[1])
