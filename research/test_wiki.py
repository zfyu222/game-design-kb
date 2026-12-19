"""只在临时目录模拟证据变化、审核与停用。"""
from pathlib import Path
import tempfile
import unittest

if __package__:
    from . import wiki
else:
    import wiki


class WikiTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.folder = self.root / "research/wiki"
        (self.folder / "cases").mkdir(parents=True)
        (self.root / "common").mkdir()
        self.topic = self.root / "common/topic.md"
        self.topic.write_bytes(b"# X\n## A\nold\n### detail\nexample\n## B\nother\n")
        self.source = self.root / "research/proof.txt"
        self.source.write_bytes(b"before\n")
        self.page = self.folder / "cases/example.md"
        self.page.write_bytes(("# 例子\n**主条目**　[例](../../../common/topic.md#A)\n"
                               "**范围**　研究\n**检索词**　试\n**依据**　[原稿](../../proof.txt)\n"
                               "## 经过\n甲\n## 处置\n乙\n## 边界\n丙\n## 复查\n丁\n").encode())
        self.assertIn("未登记", wiki.check(self.root)[0])
        self.submit("已核对")

    def submit(self, state):
        notes, logs = wiki.load(self.root)
        wiki.record(self.folder, notes, logs, "example", state, "测试", "复查")
        (self.folder / "index.md").write_bytes(wiki.render(notes, logs).encode())
        self.assertEqual(wiki.check(self.root), [])

    def test_section(self):
        self.topic.write_bytes(self.topic.read_bytes().replace(b"other", b"independent"))
        self.assertEqual(wiki.check(self.root), [])
        self.topic.write_bytes(self.topic.read_bytes().replace(b"example", b"new"))
        self.assertIn("common/topic.md#A", wiki.check(self.root)[0])
        self.assertEqual(list(wiki.backlinks(self.root, "common/topic.md#B")), [])
        self.assertIn("research/wiki/cases/example.md", wiki.backlinks(self.root, "common/topic.md#A"))

    def test_review(self):
        self.source.write_bytes(b"after\n")
        self.assertIn("research/proof.txt", wiki.check(self.root)[0])
        self.submit("有争议")
        self.submit("已停用")
        self.submit("已停用")
        _, log = wiki.load(self.root)
        self.assertEqual([r["state"] for r in log], ["已核对", "有争议", "已停用"])
        self.source.write_bytes(b"before\n")
        self.assertIn("已停用待复查", wiki.check(self.root)[0])

    def test_missing_source(self):
        self.source.unlink()
        self.assertIn("找不到库内依据", wiki.check(self.root)[0])

    def test_ambiguous_source(self):
        self.topic.write_bytes(b"## A\n1\n## A\n2\n")
        self.assertIn("标题缺失或重名", wiki.check(self.root)[0])

    def test_changed_case(self):
        self.page.write_bytes(self.page.read_bytes() + b"edited\n")
        self.assertIn("本页", wiki.check(self.root)[0])

    def test_missing_case(self):
        self.page.unlink()
        self.assertIn("原记录已删除", wiki.check(self.root)[0])

    def test_edited_index(self):
        (self.folder / "index.md").write_bytes(b"stale")
        self.assertIn("不同步", wiki.check(self.root)[0])

    def test_line_endings(self):
        self.source.write_bytes(b"before\r\n")
        self.assertEqual(wiki.check(self.root), [])


if __name__ == "__main__":
    unittest.main()
