"""只用标准库检查查询入口，模型与进程由测试替身代替。"""
from contextlib import redirect_stderr
from io import StringIO
import subprocess
import unittest
from unittest.mock import patch

import desk


class Ask(unittest.TestCase):
    def test_direct(self):
        with patch.object(desk, 'local_results', side_effect=AssertionError):
            for task in desk.route.PRIORITY:
                for title,key,ref,_ in desk.route.lookup.entries():
                    self.assertEqual(desk.ask(key,3,task)[0][:2], (key,ref))
            self.assertEqual(desk.ask('36',3,'评审')[0][1], desk.find('36')[0][1])
            self.assertEqual(desk.ask('双骰点数和',3,'研究')[0][0], 'dice_sum')
            self.assertFalse(desk.ask('',3,'设计'))
            desk.summary('按下去没反应',3,task='设计',classic=True)
            desk.summary('按下去没反应',3)

    def test_fallback(self):
        """四种异常都要退回关键词查找；但「没装」和「装了却坏了」说的话不一样。

        本地语义重排是可选加装，绝大多数机器上根本没装，FileNotFoundError 是常态而非故障。
        原先不分情况一律往 stderr 打告警，第 2 轮 32 个作答者全都以为这个工具坏了，
        于是谁都没再用它。所以「没装时保持安静」是要守住的契约，和退回本身一样重要。
        """
        q='他把信带到之后改口了'
        for error in [subprocess.CalledProcessError(1,'test'),
                      subprocess.TimeoutExpired('test',1), ValueError()]:
            with patch.object(desk,'local_results',side_effect=error), redirect_stderr(StringIO()) as out:
                self.assertEqual(desk.ask(q,3,'设计'),list(desk.locate(q,3,'设计')))
                self.assertIn('退回', out.getvalue())
        with patch.object(desk,'local_results',side_effect=FileNotFoundError()), \
                patch.dict(desk.os.environ,{},clear=False) as env:
            env.pop('DESK_VERBOSE',None)
            with redirect_stderr(StringIO()) as out:
                self.assertEqual(desk.ask(q,3,'设计'),list(desk.locate(q,3,'设计')))
            self.assertEqual('', out.getvalue())          # 没装就别吓唬人
            env['DESK_VERBOSE']='1'
            with redirect_stderr(StringIO()) as out:
                desk.ask(q,3,'设计')
            self.assertIn('未安装', out.getvalue())       # 要问才说

    def test_research_reference(self):
        hits=[('threads.md','甲','a'),('topics/combat/model.md','乙','b'),('quick.md','丙','c')]
        ref=('term','../research/evidence.md#体验目标','依据',None)
        with patch.object(desk,'local_results',return_value=hits),patch.object(desk,'locate',return_value=[ref]):
            self.assertEqual(desk.ask('玩家为何会来',3,'研究')[-1],ref)

    def test_modes(self):
        hits=[('threads.md','甲','a'),('topics/combat/model.md','乙','b'),('quick.md','丙','c')]
        with patch.object(desk,'local_results',return_value=hits) as query,patch.object(desk,'locate',return_value=[]):
            for task in desk.route.PRIORITY:
                for n in range(1,4):
                    result=desk.ask('这里该怎么做',n,task)
                    query.assert_called_with('这里该怎么做',task)
                    self.assertEqual([r[1] for r in result],[r[0] for r in hits[:n]])
            self.assertIn('common/threads.md',desk.summary('台词读起来很别扭',3,'设计'))


if __name__=='__main__':
    unittest.main()
