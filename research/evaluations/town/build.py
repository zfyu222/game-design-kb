import json
from audit import ALIASES, original, parse, P, base

def draft(c):
    return parse(original(ALIASES[c]))

books={c:draft(c) for c in ALIASES}
template=base.read(P/'play.src')
def publish(name,books):
    s=template.replace('ILLUSTRATION',base.read(P/'town.svg')).replace('STORIES',json.dumps(books,ensure_ascii=False).replace('<',r'\u003c'))
    (P/name).write_text(s,encoding='utf8')

publish('play.html', books)
# 试走后单独制作的对照。不改封稿，不参与评分。
versions={c+v:draft(c) for c in '兰梅' for v in '原改'}
versions['兰改']['inquiry']='B1'
versions['梅改']['options']['A3'][1]='告诉他陆昭看过借据了，劝他今晚去客栈谈谈'
publish('retry.html', versions)
