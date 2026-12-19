"""对照 Python 规则和网页实现，另用单处错误检查穷举工具。"""
from audit import ALIASES, P, original, parse, buttons, morning, audit, walk
from copy import deepcopy
import json
import subprocess
import re

def mistakes():
    data=parse(original('H'))
    # 不依赖作者选择了什么具体的编号组合。
    data['options']={p+str(i):[[],p,p] for p in 'ABCDEF' for i in (1,2)}
    data['ends']=[([a,b],a+b) for a in ['A1','!A1'] for b in ['B1','!B1']]
    r=audit(data)
    assert r['states']==3**6 and r['full']==64 and not r['effects'] and not r['blank']
    for fault in ('hole','blocked','self','order','both'):
        case=deepcopy(data)
        if fault=='hole':
            case['ends'].pop()
            assert audit(case)['blank']==324
        elif fault=='blocked':
            for k in ('A1','A2'):case['options'][k][0]=['!F1']
            assert audit(case)['blocked']['A']['count']==81
        elif fault=='self':
            case['options']['C2'][0]=['C1']
            assert audit(case)['unused']==['C2']
        elif fault=='order':
            case['options']['D2'][0]=['!E1']
            assert list(audit(case)['asymmetric'])==['E→D']
        elif fault=='both':
            case['options']['D2'][0]=['!E1']
            case['options']['E1'][0]=['!D2']
            r=audit(case)
            assert len(r['effects'])==2 and not r['asymmetric']

def examples():
    for file in ['paths.md','README.md']:
        text=(P/file).read_text(encoding='utf8')
        routes=re.findall(r'\x60([松竹梅兰]) ((?:[A-F][1-4] *)+)\x60',text)
        assert routes
        for c,s in routes:
            assert walk(parse(original(ALIASES[c])),s)
        print(file,len(routes),'条路线均可走')
    # 夜渡这个例子只删掉重复的晨行会留下空结尾。
    lane=parse(original('D'))
    assert walk(lane,'A1 B2 F2')==(2,)
    lane['ends'][1][0].append('!F2')
    assert not walk(lane,'A1 B2 F2') and audit(lane)['blank']
    lane['ends'].append([['F2'],'阿秀摇回空船。'])
    assert walk(lane,'A1 B2 F2')==(11,) and not audit(lane)['blank']

def check(page,editions):
    html=(P/page).read_text(encoding='utf8')
    code=html.split('<script>')[1].split('</script>')[0]
    # 从网页嵌入的资料自行展开，逐个局面比对按钮与晨报，包含未办完的状态。
    script=code.split('const slot=')[0]+code[code.index('const fits='):code.index('function render()')]+"""
    let all={};
    for(const [key,book] of Object.entries(books)){
      const visits=all[key]={};
      function walk(list){
        const hash=[...list].sort().join(' ');
        if(Object.hasOwn(visits,hash))return;
        const buttons=available(book,list);
        visits[hash]=[buttons,dawn(book,list)];
        for(const k of buttons)walk([...list,k]);
      }
      walk([]);
    }
    process.stdout.write(JSON.stringify(all))
    """
    out=subprocess.run(['node','-'],input=script.encode('utf8'),check=True,capture_output=True)
    results=json.loads(out.stdout)
    assert results.keys()==editions.keys()
    for code,t in editions.items():
        book=parse(original(t))
        expected=audit(book)['states']
        inquiry=code=='兰改'
        if inquiry:
            # B1 开局就能问，其他动作都不依赖 B1。选过 B2/3/4 的局面各多一份曾问过的版本。
            assert not book['options']['B1'][0]
            assert not any(x.lstrip('!')=='B1' for cond,*_ in [*book['options'].values(),*book['ends']] for x in cond)
            expected+=sum(any(k in s.split() for k in ['B2','B3','B4']) for s in results['兰原'])
        assert len(results[code])==expected
        for ids,(options,news) in results[code].items():
            s=frozenset(ids.split())
            permitted=buttons(book,s-{'B1'})-s if inquiry else buttons(book,s)
            assert set(options)==permitted,(code,s)
            assert news==[book['ends'][i-1][1] for i in morning(book,s)],(code,s)
        print(code,len(results[code]),'局面一致')
if __name__=='__main__':
    mistakes()
    examples()
    check('play.html',ALIASES)
    check('retry.html',{c+v:ALIASES[c] for c in '兰梅' for v in '原改'})
