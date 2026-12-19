"""匿名逐项复核与计分。传入 review 和采集目录时才调用外部评审。"""
from capture import HERE, SEATS, TITLES, config, pack, read, text, save, check, Path, sys, json
import subprocess, shutil

def review(tmp,second=False):
    if second:
        from revise import mix
    papers=mix() if second else pack()
    prompt=('你是独立评审。只用本单资料，不用工具、不写文件，不查外部。逐篇核实，每篇一行无表头，'
            '格式 编号|六位01|有或无|简短依据。1代表达成，0代表缺失或有错。第三列表示有无硬错，'
            '最后一列说明最关键的失分或通过依据，最多50字。不要自行增加要求。按给出的倒序逐篇评。\n'
            +text('tasks.txt')+'\n有明确可执行依据才给1。硬错指直接违反规则、虚构人物知情、没有条件却声称可用、超预算或错误判定能达标。漏写本身只扣对应项。\n'
            +text('protocol.md').split('## 判据')[1].split('## 停止')[0]+'\n'
            +'\n'.join(f'【{i}】\n{body}\n' for i,body in reversed(papers)))
    (tmp/'panel').mkdir()
    cmd=[shutil.which('agy'),'-p',prompt,'--print-timeout','900s','--model','gemini-4-hydrogen',
         '--effort','medium','--output-format','stream-json']
    with (tmp/'panel.jsonl').open('xb') as out,(tmp/'panel.err').open('xb') as err:
        subprocess.run(cmd,cwd=tmp/'panel',stdout=out,stderr=err,stdin=subprocess.DEVNULL,timeout=960,check=True)
    lines=[json.loads(s) for s in (tmp/'panel.jsonl').read_text(encoding='utf8').splitlines() if s.strip()]
    assert lines[0]['init']['model']=='gemini-4-hydrogen'
    assert not any(r.get('step_update',{}).get('step_type')=='tool' for r in lines)
    assert lines[-1]['result']['status']=='SUCCESS'
    label='second' if second else 'panel'
    save(label+'.tsv',lines[-1]['result']['response'])
    marks(label)

def marks(name):
    m={}
    ids=read('second.key.json' if name=='second' else 'key.json')
    for line in text(name+'.tsv').strip().splitlines():
        if not line.strip():continue
        num,bits,err,why=map(str.strip,line.split('|',3))
        i=int(num.strip('【】'))
        assert 1<=i<=len(ids) and len(bits)==6 and set(bits)<=set('01') and err in ('有','无') and why,line
        key=tuple(ids[i-1])
        assert key not in m
        m[key]=(bits,int(err=='有'))
    assert len(m)==len(ids)
    return m

def stats(m,group=SEATS,titles=TITLES):
    rows=[]
    for extra in (False,True):
        sub=[m[k,t] for k in group for t in titles if config(k)[2]==extra]
        rows.append((sum(b.count('1') for b,e in sub),sum(e for b,e in sub)))
    return rows

def report():
    check()
    both=[marks(j) for j in ('desk','panel')]
    for t in [TITLES]+[[x] for x in TITLES]:
        print('、'.join(t))
        for g in [SEATS,'ABEF','CDGH','ABCD','EFGH','AB','CD','EF','GH']:
            print(g,*[stats(m,g,t) for m in both])
    for j,m in enumerate(both):
        for extra in (False,True):
            night=[m[k,'夜渡'][0] for k in SEATS if config(k)[2]==extra]
            print(j,extra,'修对',sum(b[:4].count('1') for b in night),
                  '正确项成对保留',sum(b[4:].count('1') for b in night),
                  '表达',sum(m[k,'茶棚'][0][-1]=='1' for k in SEATS if config(k)[2]==extra))
    a,b=both
    print('判项相同',sum(x==y for k in a for x,y in zip(a[k][0],b[k][0])),'/192',
          '硬错相同',sum(a[k][1]==b[k][1] for k in a),'/32')
    for i,(k,t) in enumerate(read('key.json'),1):
        if a[k,t]!=b[k,t] or a[k,t][1]:
            print(i,k,t,a[k,t],b[k,t])

def revision():
    from revise import PAIR,mix
    mix()
    before,after=marks('panel'),marks('second')
    for k,src in PAIR.items():
        fixed=lost=total=0
        for t in TITLES:
            a,old=before[src,t]
            b,new=after[k,t]
            fixed+=sum(x<y for x,y in zip(a,b))
            lost+=sum(x>y for x,y in zip(a,b))
            total+=b.count('1')
            if (a,old)!=(b,new):print(src,k,t,a,old,b,new)
        print(k,'终稿',total,'修对',fixed,'改坏',lost)

if __name__=='__main__':
    if sys.argv[1:2]==['review']:
        review(Path(sys.argv[2]).resolve(),len(sys.argv)>3)
    else:
        report()
        if (HERE/'second.tsv').exists():revision()
