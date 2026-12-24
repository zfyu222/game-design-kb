"""本地研究对照。只读已下载模型和公共资料，不联网或写入正式索引。"""
from pathlib import Path
from hashlib import sha256
import csv
import sys
import argparse
import time
import re
import os

HOME=Path(__file__).resolve().parent
sys.path.insert(0,str(HOME.parent))
import desk
import lookup

MODEL='model_quantized.onnx'
TOK='tokenizer.json'
HASHES={MODEL:'15b717c382bcb518ba457b93ea6850ede7f4f1cd8937454aa06972366cd19bcc',
        TOK:'48cea5d44424912a6fd1ea647bf4fe50b55ab8b1e5879c3275f80e339e8fae26'}
PREFIX='为这个句子生成表示以用于检索相关文章：'

def materials():
    courses,pages=desk.data()
    titles={f:c['title'] for c in courses for f in c['pages']}
    for name,body in pages.items():
        if name not in titles and name in ('learn.md','guide.md','glossary.md','README.md',
                'topics/choices/README.md','topics/practice/README.md','topics/revisit/README.md'):
            continue
        headers=[titles.get(name,'')]
        current=''
        for line in body.splitlines()+['# ']:
            head=re.match(r'^(#+) (.*)',line)
            if head:
                if current:
                    yield name,' · '.join(dict.fromkeys(filter(None,headers))),current
                    current=''
                level=len(head[1])
                headers=headers[:level]+['']*max(0,level-len(headers))+[desk.plain(head[2])]
                continue
            line=line.strip()
            if not line or line.startswith('[') or re.fullmatch(r'[|:\- ]+',line):
                continue
            text=desk.plain(line)
            for idx in range(0,len(text),300):
                part=text[idx:idx+300]
                if current and len(current)+len(part)>300:
                    yield name,' · '.join(dict.fromkeys(filter(None,headers))),current
                    current=''
                current=(current+' '+part).strip()

class Encoder:
    def __init__(self,path):
        for name,want in HASHES.items():
            if sha256((path/name).read_bytes()).hexdigest()!=want:
                raise ValueError('文件指纹不符 '+name)
        from tokenizers import Tokenizer
        import onnxruntime as ort
        self.encoder=Tokenizer.from_file(str(path/TOK))
        self.encoder.enable_padding(pad_id=0,pad_token='[PAD]')
        opt=ort.SessionOptions()
        opt.intra_op_num_threads=min(4,os.cpu_count() or 1)
        self.session=ort.InferenceSession(str(path/MODEL),sess_options=opt,providers=['CPUExecutionProvider'])

    def encode(self,strings,batch=12):
        import numpy as np
        result=np.empty((len(strings),512),dtype=np.float32)
        ids=sorted(range(len(strings)),key=lambda i:len(strings[i]))
        for i in range(0,len(ids),batch):
            indices=ids[i:i+batch]
            encoded=self.encoder.encode_batch([strings[j] for j in indices])
            if len(encoded[0].ids)>512:
                raise ValueError('段落或查询太长')
            inputs={key:np.asarray([getattr(e,attr) for e in encoded],dtype=np.int64)
                    for key,attr in [('input_ids','ids'),('attention_mask','attention_mask'),('token_type_ids','type_ids')]}
            vec=self.session.run(['last_hidden_state'],inputs)[0][:,0,:]
            result[indices]=vec/np.linalg.norm(vec,axis=1,keepdims=True)
        return result

def questions():
    by_number={r['n']:set(r['pages']) for r in desk.data()[0]}
    files={key:ref.partition('#')[0] for _,key,ref,_ in lookup.entries()}
    for label,path in [('新题',HOME/'queries.tsv'),('旧改写',HOME.parent/'reader/probes.tsv')]:
        for i,line in enumerate(desk.read(path).splitlines(),1):
            key,q=line.split('\t')
            wanted=by_number[key] if key.isdigit() else {key} if key!='-' else set()
            assert all(f in desk.data()[1] for f in wanted)
            yield label if wanted else '库外',i,q,wanted
    for i,row in enumerate(csv.DictReader(desk.read(HOME.parent/'v1/queries.tsv').splitlines(),delimiter='\t'),1):
        yield '旧口语',i,row['口语问题'],{files[key] for key in row['可用入口'].split()}

def supplement(before,semantic):
    if not semantic or semantic[0] in before:
        return before
    return before[:2]+semantic[:1]

def rank(wanted,refs):
    return next((i for i,ref in enumerate(refs,1) if ref in wanted),0)

def run(path,query=None):
    import numpy as np
    start=time.perf_counter()
    encoder=Encoder(path)
    docs=list(materials())
    items=list(questions()) if query is None else [('试查',1,query,set())]
    t1=time.perf_counter()
    vectors=encoder.encode([title+'\n'+s for _,title,s in docs])
    t2=time.perf_counter()
    results=[]
    elapsed=[]
    for group,i,q,wanted in items:
        now=time.perf_counter()
        scores=vectors @ encoder.encode([PREFIX+q])[0]
        indices=np.argsort(-scores,kind='stable')
        semantic=list(dict.fromkeys(docs[j][0] for j in indices))[:3]
        elapsed.append(time.perf_counter()-now)
        first=int(indices[0])
        before=[ref.partition('#')[0] for _,ref,_,_ in desk.locate_by_course(q,3,'设计')]
        mixed=supplement(before,semantic)
        assert mixed[:min(2,len(before))]==before[:2]
        if query is not None:
            print('统一入口',before,'\n混合候选',mixed)
            print('以下是模型认为最相近的三页，可能完全无关。')
            for name in semantic:
                j=next(j for j in indices if docs[j][0]==name)
                print(f'common/{name}  {scores[j]:.4f}',docs[j][1])
                print(docs[j][2][:128])
            return
        row=[group,str(i),q,','.join(sorted(wanted))]
        for refs in (before,semantic,mixed):
            row.extend([str(rank(wanted,refs)),','.join(refs)])
        row.extend([f'{scores[first]:.5f}',docs[first][1],docs[first][2][:60]])
        results.append(row)
    print('页数、段数、矩阵字节',len(set(d[0] for d in docs)),len(docs),vectors.nbytes)
    print('加载、建向量秒和单问毫秒中位数',round(t1-start,2),round(t2-t1,2),round(np.median(elapsed)*1000,1))
    return results

FIELDS='组 编号 提问 目标 入口排名 入口文件 语义排名 语义文件 混合排名 混合文件 首项相似度 首项小节 首项开头'.split()
def report(rows):
    for group,count in [('新题',24),('旧改写',12),('旧口语',16),('库外',4)]:
        part=[r for r in rows if r[0]==group]
        assert len(part)==count
        for r in part:
            wanted=set(r[3].split(',')) if r[3] else set()
            lists=[r[j].split(',') if r[j] else [] for j in (5,7,9)]
            assert lists[2]==supplement(*lists[:2])
            assert [rank(wanted,z) for z in lists]==[int(r[j]) for j in (4,6,8)]
        for j in (4,6,8):
            values=[int(r[j]) for r in part]
            print(group,FIELDS[j],values.count(1),sum(bool(i) for i in values),
                  '新找回',[r[1] for r in part if r[4]=='0' and r[j]!='0'],
                  '丢失',[r[1] for r in part if r[4]!='0' and r[j]=='0'],
                  '非空',sum(bool(r[j+1]) for r in part))
        print('最高相似度范围',min(r[10] for r in part),max(r[10] for r in part))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model',type=Path,help='含本地量化模型与分词器的目录')
    parser.add_argument('--query',help='只试查一个新问题，不写文件')
    parser.add_argument('--save',type=Path,help='另存新结果，不覆盖已有文件')
    args=parser.parse_args()
    if args.query is not None:
        if not args.model or args.save or not args.query.strip():
            parser.error('试查需要非空问题及 --model，不能同时使用 --save')
        run(args.model,args.query)
        sys.exit(0)
    if args.model:
        rows=run(args.model)
        if args.save:
            with args.save.open('x',encoding='utf8',newline='') as f:
                writer=csv.writer(f,delimiter='\t',lineterminator='\n')
                writer.writerows([FIELDS]+rows)
    else:
        if args.save:parser.error('生成新结果需要提供 --model')
        with (HOME/'results.tsv').open(encoding='utf8',newline='') as f:
            header,*rows=csv.reader(f,delimiter='\t')
        assert header==FIELDS
        assert [r[:4] for r in rows]==[[g,str(i),q,','.join(sorted(w))] for g,i,q,w in questions()]
    report(rows)
