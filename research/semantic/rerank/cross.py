"""对与生成模型相同的候选逐一算分。仅本地 CPU。"""
from pool import Path,sha256,loaded,save,snippets,sys,time,content_hash
import os

HASHES={'model_quantized.onnx':'dd98f3e67837d23210a6b7550c08cced4f61845b940ac45be3565840a10f3244',
        'tokenizer.json':'48564c5c7d3fa64d85d95e65414a542385f88b0f128fd8d4163fd7a57f2be05c'}

class Cross:
    def __init__(self,path):
        from tokenizers import Tokenizer
        import onnxruntime as ort
        for name,want in HASHES.items():
            with (path/name).open('rb') as f:
                digest=sha256()
                for data in iter(lambda:f.read(1024**2),b''):digest.update(data)
                if digest.hexdigest()!=want:raise ValueError(name)
        self.tokens=Tokenizer.from_file(str(path/'tokenizer.json'))
        self.tokens.enable_padding(pad_id=self.tokens.token_to_id('<pad>'),pad_token='<pad>')
        opts=ort.SessionOptions()
        opts.intra_op_num_threads=min(os.cpu_count() or 1,4)
        self.session=ort.InferenceSession(str(path/'model_quantized.onnx'),sess_options=opts,
                                           providers=['CPUExecutionProvider'])

    def scores(self,q,passages):
        import numpy as np
        ids=sorted(range(len(passages)),key=lambda i:len(passages[i]))
        values=[None]*len(ids)
        for i in range(0,len(ids),6):
            group=ids[i:i+6]
            batch=self.tokens.encode_batch([(q,passages[k]) for k in group])
            if len(batch[0].ids)>512:raise ValueError('超过模型长度')
            inputs={k:np.asarray([getattr(e,field) for e in batch],dtype=np.int64)
                    for k,field in [('input_ids','ids'),('attention_mask','attention_mask')]}
            logits=self.session.run(['logits'],inputs)[0][:,0]
            assert np.isfinite(logits).all()
            for k,val in zip(group,logits):values[k]=round(float(val),5)
        return values

def run(folder,dest):
    docs,rows=loaded()
    t=time.perf_counter()
    model=Cross(folder)
    print('加载秒',time.perf_counter()-t,flush=True)
    out={}
    for key,row in rows.items():
        pages=snippets(docs,row)
        start=time.perf_counter()
        scores=model.scores(row['query'],pages)
        elapsed=round(1000*(time.perf_counter()-start),2)
        out[key]=dict(materials=content_hash([row['query'],pages]),scores=scores,ms=elapsed)
        if len(out)%12==0:print(key,elapsed,flush=True)
    save(dest,out)
if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
