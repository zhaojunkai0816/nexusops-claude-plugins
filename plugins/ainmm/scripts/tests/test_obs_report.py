"""obs-report.py 注入预算降级的纯函数单测。

运行: python3 -m unittest discover plugins/ainmm/scripts/tests
"""

import argparse
import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "obs-report.py"
SPEC = importlib.util.spec_from_file_location("obs_report", SCRIPT)
assert SPEC and SPEC.loader
OBS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(OBS)


def make_args(budget):
    """构造 fmt_markdown 所需的最小 args（观测报告冒烟用）。"""
    return argparse.Namespace(min_sample=20, budget=budget, project=None)


class BudgetSplitTests(unittest.TestCase):
    """budget_split 切分语义。"""

    def test_over_budget_splits(self):
        """超预算条目切到压行侧。"""
        kept, rest = OBS.budget_split([0, 1, 2, 3, 4], 3)
        self.assertEqual(kept, [0, 1, 2])
        self.assertEqual(rest, [3, 4])

    def test_zero_means_full(self):
        """budget=0 表示全量不降级。"""
        kept, rest = OBS.budget_split([1, 2, 3], 0)
        self.assertEqual(kept, [1, 2, 3])
        self.assertEqual(rest, [])

    def test_within_budget_no_rest(self):
        """未超预算无压行侧。"""
        kept, rest = OBS.budget_split([1], 30)
        self.assertEqual(kept, [1])
        self.assertEqual(rest, [])


class RestHintTests(unittest.TestCase):
    """rest_hint 压行提示文案。"""

    def test_with_render_keeps_names(self):
        """给 render 时名称逗号连排保留线索。"""
        line = OBS.rest_hint(["a", "b"], lambda x: "`%s`" % x)
        self.assertIn("其余 2 项压行", line)
        self.assertIn("`a`、`b`", line)
        self.assertIn("--budget 0", line)

    def test_without_render_counts_only(self):
        """不给 render 时只报条数不泄漏长名。"""
        line = OBS.rest_hint(["a"])
        self.assertIn("其余 1 项压行", line)
        self.assertNotIn("`a`", line)

    def test_empty_rest_returns_none(self):
        """无超限条目返回 None（调用方 if 守卫）。"""
        self.assertIsNone(OBS.rest_hint([]))


class ReportSmokeTests(unittest.TestCase):
    """fmt_markdown 空数据冒烟：带 budget 参数全段渲染不抛错。"""

    def test_fmt_markdown_empty_smoke(self):
        """空会话/空任务下各段走空分支且口径备忘含注入预算条目。"""
        coverage = {
            "hosts": set(),
            "snap_sessions": 0,
            "dom_sessions": 0,
            "snap_plugins": set(),
            "mod_sessions": 0,
            "snap_pct": 0.0,
        }
        md = OBS.fmt_markdown({}, {}, make_args(30), "测试窗口", coverage, {"starts": [], "ends": []})
        self.assertIn("§6 口径备忘", md)
        self.assertIn("注入预算", md)


if __name__ == "__main__":
    unittest.main()
