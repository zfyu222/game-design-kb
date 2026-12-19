"""原对照结束后单独生成可试玩的变体，不改原版和初见页。"""
from pathlib import Path
P=Path(__file__).resolve().parent
s=(P.parent/'threads/rain.html').read_text('utf8')
def once(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
once('雨停之前 · 江湖两件事','袋口的红印 · 客栈改稿')
once('<h1>雨停之前</h1>','<h1>袋口的红印</h1>')
once('武侠短篇　／　客栈','武侠短篇　／　客栈改稿')
once('“百姓的钱我都带着。得想办法还给人家。”','“百姓的钱我都带着。得想办法还给人家。”一只小布袋从包袱里滑出来，落在她脚边。')
once(' if(x.slip&&x.story&&!x.match)add',""" if(x.story&&!x.checked&&!x.match)add('捡起小布袋，翻面看看',{checked:true,...scene('袋口','布袋一翻，系绳下面露出半枚红印。旁边写着一个“陆”字。','燕青接过布袋，轻声说：“这袋钱的主人，我还没找着。”')});
 if(x.checked&&x.slip&&!x.privateCheck&&!x.match)add('自己拿收条比一比，先不叫小满',{privateCheck:true,...scene('屏风后','你从桌上拿了收条，绕到屏风后。燕青托起小布袋，让你把纸贴上去。','两半红印合成一个“顺”字。','“你认识这人？”燕青把声音压得更低了。')});
 if(x.privateCheck&&!x.match)add('请燕青把钱交给你，你单独还给小满',end('燕青解开袋口，倒出银子，拿帕子包好递给你。你回到柜台，把钱和收条一起递给小满。','小满背着灯数了三遍。“一文没少！是谁帮我找回来的？”','你笑了笑，没提燕青的名字。',x.bar?'小满把钱贴身收好，仍守着门。“可这一车的银子，总得有个交代。”':'雨停了，燕青拎着包袱出了门。'));
 if(x.slip&&x.story&&!x.match)add""")
once('你问：“燕青，有没有姓陆的？”她从包袱底翻出一个小布袋。小满把收条往袋口一贴，两半红印合成一个“顺”字。',"""小满接过布袋，把收条往袋口一贴，两半红印合成一个“顺”字。""")
once("...scene('两半红印','小满接过布袋", """...scene('两半红印',x.privateCheck?'你把收条递还给小满，请燕青拿出刚才那只布袋。':'你请燕青找找姓陆的那袋钱。她从包袱里挑出一个小布袋。','小满接过布袋""")
once("if(x.bar)add('帮小满守住门，等衙门来人',end(x.match?", """if(x.bar)add('帮小满守住门，等衙门来人',end(x.privateCheck&&!x.match?'你把收条放回桌上，守在小满旁边。':x.match?""")
once("end(x.bar?'你拉开门闩。", """end(x.privateCheck&&!x.match?'你把收条放回原处。':'雨渐渐小了。',x.bar?'你拉开门闩。""")
s=s.replace("if(!x.match&&","if(!x.privateCheck&&!x.match&&")
(P/'bag.html').write_text(s,encoding='utf8')
