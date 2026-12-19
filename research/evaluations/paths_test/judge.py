"""生成匿名评审输入，显式传临时目录时才运行独立评审。"""
from audit import *
from trial import subprocess, shutil
def prompt():
    return ('你是独立审稿人。只看下列材料，不用工具、不写文件、不查其他资料。对每篇逐项核实，按编号一行，格式 编号|五位01判定|有或无|最关键的依据或疑点，最后一列不超50字。1代表达成，0代表缺失，第三列是是否有硬错。无前言、无表头。\n'
            +text('tasks.txt')+'\n'+text('protocol.md').split('每题五项')[1].split('主要看')[0]+
            '\n'.join(f'【{i}】\n{body}\n' for i,body in reversed(pack())))
def marks(body):
    items={}
    for line in body.strip().splitlines():
        num,bits,err,why=map(str.strip,line.split('|',3))
        key=int(num.strip('【】'))
        assert key not in items and len(bits)==5 and set(bits)<=set('01') and err in ('有','无') and why,line
        items[key]=bits,int(err=='有')
    assert sorted(items)==list(range(1,37))
    return items
def review(tmp):
    (tmp/'panel').mkdir()
    q=prompt()
    cmd=[shutil.which('agy'),'-p',q,'--print-timeout','900s','--model','gemini-4-hydrogen','--effort','medium','--output-format','stream-json']
    with (tmp/'review.jsonl').open('xb') as out,(tmp/'review.err').open('xb') as err:
        subprocess.run(cmd,cwd=tmp/'panel',stdout=out,stderr=err,stdin=subprocess.DEVNULL,timeout=960,check=True)
    rows=[json.loads(s) for s in (tmp/'review.jsonl').read_text(encoding='utf8').splitlines() if s.strip()]
    assert rows[0]['init']['model']=='gemini-4-hydrogen'
    assert not any(r.get('step_update',{}).get('step_type')=='tool' for r in rows)
    assert rows[-1]['result']['status']=='SUCCESS'
    body=rows[-1]['result']['response']
    save('panel.tsv',body)
    marks(body)
def report(name):
    values=marks(text(name+'.tsv'))
    results={}
    for i,(k,title) in enumerate(read('key.json'),1):
        results[k,title]=values[i]
    print(name)
    for keys,title in [(g,None) for g in seats]+[(TAGS,t) for t in TITLES+[None]]+[(g,None) for g in ['ABCGHI','DEFJKL']]:
        row=[]
        for c in 'cop':
            block=[v for (k,t),v in results.items() if k in keys and config(k)[2]==c and (not title or t==title)]
            row.append((sum(b.count('1') for b,e in block),sum(e for b,e in block)))
        print(keys,title,row)
    return values
if __name__=='__main__':
    if len(sys.argv)>1:
        review(Path(sys.argv[1]))
    else:
        a,b=map(report,['desk','panel'])
        print('逐项一致',sum(x==y for i in a for x,y in zip(a[i][0],b[i][0])),'/180')
        print('硬错一致',sum(a[i][1]==b[i][1] for i in a),'/36')
        print('分歧',[(i,a[i],b[i]) for i in a if a[i]!=b[i]])
