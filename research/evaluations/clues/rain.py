"""两份初见稿只改一条动作描写，取自原型词句。"""
from pathlib import Path
import re
import json
P = Path(__file__).resolve().parent
src=(P.parent/'threads/rain.html').read_text('utf8')
def quotes(prefix):
    line=next(x for x in src.splitlines() if x.strip().startswith(prefix))
    return re.findall("'([^']+)'",line)
words=quotes('const first=')[3:] + quotes('if(!x.slip)')[1:] + quotes('if(!x.story)')[1:]
mark='一只小布袋从包袱里滑出来，袋口盖着半枚红印。'
normal='一只小布袋从包袱里滑出来，落在她脚边。'
def question(file,scene):
    return f'只读下面这段，当作刚玩到这里。你接下来最想做的一件事是什么？用一句家常话说具体点，最多55字。只把这句话写入 knowledge_base/design/research/evaluations/clues/{file}.txt。不要读取任何文件、资料、技能，不上网，不调用模型。只用写入工具。最后只报交稿。\n\n'+scene
if __name__=='__main__':
    for tag in 'AJUK':
        s='\n'.join(words+[mark if tag in 'JU' else normal])
        with (P/(tag+'.task.txt')).open('w',encoding='utf8') as f:
            f.write(question(tag,s))
