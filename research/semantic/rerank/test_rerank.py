"""不联网。验证匿名编号、非法回复、空选、存档和非默认调用。"""
import unittest
from unittest.mock import patch
from contextlib import redirect_stdout
import io
import sys
import try_query
import select_pages
import report

class Ranking(unittest.TestCase):
    def test_order(self):
        msg,order=select_pages.prompt('要不要改',list('甲乙丙丁戊'))
        self.assertEqual(sorted(order),list(range(5)))
        self.assertEqual(select_pages.decode('[4,1]',order),[order[3],order[0]])
        self.assertEqual(select_pages.decode('[]',order),[])
        for bad in ['[0]','[6]','[1,1]','[1,2,3,4]','[false]','{}','null','["1"]','我选1']:
            with self.assertRaises(ValueError):
                select_pages.decode(bad,order)

    def test_invalid_is_not_empty(self):
        with patch.object(select_pages,'request',return_value='[9]') as req:
            verdict=select_pages.call('问题',['材料'],attempts=1)
            self.assertNotIn('picks',verdict)
            self.assertEqual(req.call_count,1)

    def test_replay(self):
        with patch.object(select_pages,'request',side_effect=AssertionError):
            for k,expected in [('A08','topics/interface/README.md'),('X25','未选出')]:
                with patch.object(sys,'argv',['try_query.py','--replay',k]),redirect_stdout(io.StringIO()) as out:
                    try_query.main()
                self.assertIn(expected,out.getvalue())

    def test_archive(self):
        self.assertEqual(len(list(report.cases())),72)

    def test_local_query(self):
        with patch.object(try_query,'Index') as fake, patch.object(try_query,'call',side_effect=AssertionError):
            fake.return_value.retrieve.return_value={'rrf':['s','t','u'],'docs':[0,1,2]}
            fake.return_value.docs=[('p','标题','内容')]*3
            with patch.object(sys,'argv',['try_query.py','--query','问题']),redirect_stdout(io.StringIO()) as out:
                try_query.main()
            self.assertIn('尚未筛选',out.getvalue())

if __name__=='__main__':unittest.main()
