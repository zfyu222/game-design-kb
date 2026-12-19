"""离线检查，无需安装模型。"""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from replay import archive, evaluate
from service import ordered, server
from trial import select


class LocalRanking(unittest.TestCase):
    def test_cutoff_and_protection(self):
        files = list('甲乙丙丁')
        scores = [.1, .5, .4, .2]
        self.assertEqual(select(files, scores, '甲', .5), [1, 2, 0])
        self.assertEqual(select(files, scores, '乙'), [1, 2, 3])
        self.assertEqual(select(files, scores, '甲', .51), [])

    def test_order(self):
        def reply(pairs):
            return dict(results=[dict(index=k, relevance_score=s) for k, s in pairs])
        self.assertEqual(ordered(reply([(1, .9), (0, .2)]), 2), [.2, .9])
        for bad in [[(1, .9)], [(0, .1), (0, .2)], [(2, .1), (1, .2)],
                    [(0, float('nan')), (1, .2)], [(False, .1), (1, .9)]]:
            with self.assertRaises(ValueError):
                ordered(reply(bad), 2)

    def test_invalid_model(self):
        with TemporaryDirectory() as root, patch('service.subprocess.Popen') as launch:
            (Path(root) / 'rerank.gguf').write_bytes(b'bad')
            with self.assertRaises(ValueError), server(Path(root)):
                self.fail()
            launch.assert_not_called()

    def test_replay(self):
        with patch('service.subprocess.Popen', side_effect=AssertionError):
            data = archive()
            self.assertEqual(len(list(evaluate(data))), 88)
            data['rows']['A01']['scores']['all']['digest'] = 'changed'
            with self.assertRaises(AssertionError):
                next(evaluate(data))


if __name__ == '__main__':
    unittest.main()
