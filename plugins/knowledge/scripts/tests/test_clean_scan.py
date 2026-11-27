"""clean-scan.py 的纯函数单测。

运行: python3 -m unittest discover plugins/knowledge/scripts/tests
"""

import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "clean-scan.py"
SPEC = importlib.util.spec_from_file_location("clean_scan", SCRIPT)
assert SPEC and SPEC.loader
CLEAN = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CLEAN)


class CleanScanTests(unittest.TestCase):
    """确定性扫描辅助函数。"""

    def test_parse_frontmatter_nested_status(self):
        """Frontmatter 解析应读取 metadata.status。"""
        text = "---\nname: x\ndescription: y\nmetadata:\n  type: adr\n  status: accepted\n---\n\n# X\n"
        self.assertEqual(CLEAN.parse_frontmatter(text)["status"], "accepted")

    def test_checkbox_counts(self):
        """Checklist 各状态计数。"""
        text = "- [x] a\n- [ ] b\n- [~] c\n- [-] d\n"
        self.assertEqual(
            CLEAN.checkbox_counts(text),
            {"done": 1, "open": 1, "wip": 1, "shelved": 1},
        )

    def test_stale_paths_ignores_url_and_absolute(self):
        """只报告 repo 相对路径，忽略 URL、绝对路径与普通代码。"""
        root = Path("/tmp/ainmm-clean-test-root")
        text = "`../missing-repo` `docs/missing.md` `https://x/y` `/tmp/x` `npm test`"
        self.assertEqual(
            CLEAN.stale_paths(root, text),
            ["../missing-repo", "docs/missing.md"],
        )

    def test_summarize_counts_actions(self):
        """动作汇总计数。"""
        items = [{"action": "keep"}, {"action": "review"}, {"action": "keep"}]
        self.assertEqual(
            CLEAN.summarize(items),
            {"keep": 2, "review": 1, "total": 3},
        )


if __name__ == "__main__":
    unittest.main()
