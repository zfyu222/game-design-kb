"""事前规则。按预期动作逐步核对，防止路径终点碰巧相同。"""
import sys
sys.dont_write_bytecode=True
from walk import load,parse,press,use

IDEAL={
 'c'+str(i):dict(boat='b'+str(i),med='m'+str(i),sleep='d'+str(i)) for i in range(3)
}
for i in range(3):
    IDEAL['d'+str(i)]={}
    for a,j in [('b',1),('m',2)]:
        row=IDEAL[a+str(i)]=dict(back='c'+str(i))
        if i==0: row['give']='c'+str(j)
        if i==j: row['take']='c0'

ROUTES=['boat back med back boat give boat take med give sleep',
        'med back boat back med give med take boat give sleep',
        'med back boat back sleep']
KEEP=['boat give med back sleep','med give boat back sleep']
REPEAT=['boat give boat take med give med take sleep',
        'med give med take boat give boat take sleep']

def follows(e,path,mode):
    n='c0'
    for i,a in enumerate(path.split()):
        target=IDEAL[n][a]
        if use(e,n,a,mode[i%len(mode)])!=(a,target):
            return False
        n=target
    return n.startswith('d')

def score(table):
    try: e=parse(table)
    except (ValueError,AttributeError,TypeError): return '0'*12
    def correct(n,a):
        return use(e,n,a,'点')==(a,IDEAL[n][a])
    dialogs=['b0','m0','b1','m1','b2','m2']
    rows=[
        all(correct('c'+i,a) for a in ('boat','med') for i in '012'),
        all(correct(n,'back') and all(press(e,n,k)==('back','c'+n[1]) for k in ['E','Esc','空白']) for n in dialogs),
        all(correct(n,'give') for n in ['b0','m0']),
        all(correct(n,'take') for n in ['b1','m2']),
        all(set(e[n])<= {'back'} for n in ['b2','m1']),
        all(correct('c'+i,'sleep') and not e['d'+i] for i in '012'),
        all(use(e,n,a,'键')==use(e,n,a,'点') for n in e for a in e[n]),
        all(follows(e,p,'点') for p in ROUTES),
        all(follows(e,p,'键') for p in ROUTES),
        all(follows(e,p,m) for p in KEEP for m in ('点','键')),
        all(follows(e,p,m) for p in REPEAT for m in ('点','键','点键','键点')),
        all(len(table[n][0])<=55 and set(e[n])<=set(IDEAL[n]) and all(len(val[1])<=18 for val in e[n].values()) for n in e)
    ]
    return ''.join('1' if x else '0' for x in rows)

if __name__=='__main__':
    for name in sys.argv[1:] or ['old']:
        print(name,score(load(name)))
