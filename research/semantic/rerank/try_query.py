"""研究用单次检索。默认本机查找，只有显式加 --hydrogen 才发送问题和匿名短摘。"""
import argparse
import os
from pathlib import Path
from pool import Index, loaded, read, snippets, content_hash
from select_pages import call, prompt, decode

def display(docs,row,record=None):
    texts=snippets(docs,row)
    if record is None:
        picked=range(3)
        label='本地融合，尚未筛选'
    else:
        msg,order=prompt(row['query'],texts)
        if record['prompt']!=content_hash(msg):raise ValueError('问题或候选不一致')
        if 'reply' not in record:
            raise RuntimeError('模型调用失败或返回格式错误，未作相关性判断。')
        picked=decode(record['reply'],order)
        label='独立模型筛选'
    print(label,'·',row['query'])
    if not picked:
        print('这批候选中未选出可用资料。')
    for n in picked:
        print('common/'+row['rrf'][n])
        print(texts[n])

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--replay',help='回看匿名选稿，如 A08')
    mode.add_argument('--query',help='试查一个短问题')
    parser.add_argument('--model',type=Path,default=Path(os.getenv('LOCALAPPDATA',Path.home()))/'game-design-kb/design-research/bge-zh-small')
    parser.add_argument('--hydrogen',action='store_true',help='向本机 agy 配置的外部模型提交本次问题和公共候选摘录')
    args=parser.parse_args()
    if args.replay:
        if args.hydrogen:parser.error('回放不需要调用模型')
        docs,rows=loaded()
        key=args.replay
        if key not in rows or key[0] not in 'ABXY':parser.error('请用已存档的 A、B、X 或 Y 组编号')
        display(docs,rows[key],read('replies/'+key+'.json'))
        return
    if not args.query or not 0<len(args.query.strip())<=160:parser.error('请用一句短问题，至多160字符')
    index=Index(args.model)
    row=dict(query=args.query,**index.retrieve(args.query))
    verdict=call(args.query,snippets(index.docs,row),attempts=1) if args.hydrogen else None
    display(index.docs,row,verdict)
if __name__=='__main__':main()
