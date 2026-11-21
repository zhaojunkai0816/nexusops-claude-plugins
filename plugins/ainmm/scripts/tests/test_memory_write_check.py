"""memory-write-check.py 近重复检查单测。

运行: python3 -m unittest discover plugins/ainmm/scripts/tests
"""

import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "memory-write-check.py"
SPEC = importlib.util.spec_from_file_location("memory_write_check", SCRIPT)
assert SPEC and SPEC.loader
MWC = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MWC)


class NormalizeTests(unittest.TestCase):
    """归一化：frontmatter 剥离与空白压缩。"""

    def test_strips_frontmatter(self):
        """Frontmatter 不参与相似度（正文才是事实）。"""
        text = "---\nname: a\ndescription: b\n---\n\n正文内容 完全不同。\n"
        self.assertNotIn("description", MWC.normalize(text))

    def test_collapses_whitespace(self):
        """空白差异不影响比较。"""
        self.assertEqual(MWC.normalize("a\n\n  b\tc"), "a b c")


class CheckTests(unittest.TestCase):
    """近重复命中与 fail-open 行为。"""

    def setUp(self):
        """临时项目根 + 两条既有记忆。"""
        self.root = Path(tempfile.mkdtemp())
        mem = self.root / ".claude" / "memory"
        mem.mkdir(parents=True)
        (mem / "old-rule.md").write_text(
            "---\nname: old-rule\ndescription: 老规则\n---\n\n发布前必须跑 docs check 与 repo-lint，缺一不可。\n",
            encoding="utf-8",
        )
        (mem / "unrelated.md").write_text("前端组件用函数式写法，避免 class 组件。\n", encoding="utf-8")

    def test_near_duplicate_detected(self):
        """高相似正文命中既有条目。"""
        hits = MWC.check(self.root, "发布前必须跑 docs check 与 repo-lint，缺一不可！", 0.85)
        self.assertEqual(hits[0]["name"], "old-rule")
        self.assertGreaterEqual(hits[0]["similarity"], 0.85)

    def test_dissimilar_passes(self):
        """无关正文无命中。"""
        self.assertEqual(MWC.check(self.root, "k6 负载阈值基线是 P95 小于 800ms。", 0.85), [])

    def test_no_memory_dir_returns_empty(self):
        """无 memory 目录（未初始化项目）不报错。"""
        empty = Path(tempfile.mkdtemp())
        self.assertEqual(MWC.check(empty, "任意正文", 0.85), [])

    def test_hits_sorted_desc(self):
        """命中按相似度降序。"""
        mem = self.root / ".claude" / "memory"
        (mem / "closer.md").write_text(
            "发布前必须跑 docs check 与 repo-lint，缺一不可，另加 changelog。\n", encoding="utf-8"
        )
        hits = MWC.check(self.root, "发布前必须跑 docs check 与 repo-lint，缺一不可。", 0.5)
        self.assertEqual(hits[0]["name"], "old-rule")
        self.assertGreaterEqual(hits[0]["similarity"], hits[-1]["similarity"])


if __name__ == "__main__":
    unittest.main()
