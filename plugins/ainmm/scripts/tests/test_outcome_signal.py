"""obs-capture.py outcome 子命令与 obs-report.py outcome 聚合的单测。

运行: python3 -m unittest discover plugins/ainmm/scripts/tests
"""

import argparse
import datetime
import importlib.util
import os
import tempfile
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


CAP = _load("obs_capture", BASE / "obs-capture.py")
OBS = _load("obs_report", BASE / "obs-report.py")


class CaptureOutcomeTests(unittest.TestCase):
    """outcome 直调写入（_prepare_log 重定向到临时目录）。"""

    def setUp(self):
        """重定向台账到临时目录并固定 sid。"""
        self.tmp = tempfile.mkdtemp()
        self.log = os.path.join(self.tmp, "events.log")
        self._orig_prepare = CAP._prepare_log
        CAP._prepare_log = lambda: self.log
        os.environ["CLAUDE_CODE_SESSION_ID"] = "abcdef1234567890"

    def tearDown(self):
        """恢复 _prepare_log 与环境变量。"""
        CAP._prepare_log = self._orig_prepare
        os.environ.pop("CLAUDE_CODE_SESSION_ID", None)

    def test_writes_outcome_line(self):
        """合法 outcome 落一行聚合台账（sid 取前 8 位）。"""
        CAP.capture_outcome(
            ["success", "--skills", "knowledge:knowledge-layout,java:java-coding-style", "--memo", "覆盖判据对了"]
        )
        line = open(self.log, encoding="utf-8").read().strip()
        self.assertIn(" | outcome | abcdef12 | ", line)
        self.assertIn("result=success", line)
        self.assertIn("skills=knowledge:knowledge-layout,java:java-coding-style", line)
        self.assertIn("memo=覆盖判据对了", line)

    def test_invalid_result_rejected(self):
        """非法结果值 argparse 拒绝（双值纪律）。"""
        with self.assertRaises(SystemExit) as ctx:
            CAP.capture_outcome(["partial"])
        self.assertEqual(ctx.exception.code, 2)

    def test_disabled_switch_skips(self):
        """AINMM_OBS_ENABLED=false 时静默不写。"""
        os.environ["CLAUDE_PLUGIN_OPTION_AINMM_OBS_ENABLED"] = "false"
        try:
            CAP.capture_outcome(["success"])
            self.assertFalse(os.path.exists(self.log))
        finally:
            os.environ.pop("CLAUDE_PLUGIN_OPTION_AINMM_OBS_ENABLED", None)


class ReportOutcomeTests(unittest.TestCase):
    """obs-report 对 outcome 事件的聚合与 disputed 判据。"""

    def _ts(self, day, hour=10):
        return datetime.datetime(2026, 11, day, hour, 0, 0)

    def _events(self):
        out = [
            (self._ts(1), "session-start", "s1", "/p", ["plugins=x@1", "host=h", "harness=-", "head=-"]),
        ]
        for i, (sid, skills) in enumerate([("s1", "a:b"), ("s2", "a:b"), ("s3", "c:d")]):
            out.append((self._ts(2 + i), "outcome", sid, "/p", ["result=failure", "skills=" + skills, "memo=m%d" % i]))
        out.append((self._ts(5), "outcome", "s3", "/p", ["result=success", "skills=c:d", "memo=ok"]))
        return out

    def test_build_sessions_parses_outcome(self):
        """Outcome 行按 sid 归并进会话槽位。"""
        since, until = self._ts(1), self._ts(9, 23)
        sessions, _tasks = OBS.build_sessions(self._events(), since, until)
        self.assertEqual(len(sessions["s1"].outcomes), 1)
        self.assertEqual(sessions["s1"].outcomes[0]["result"], "failure")
        self.assertEqual(sessions["s3"].outcomes[0]["skills"], "c:d")

    def test_disputed_predicate(self):
        """Disputed 判据：failure≥2 且 success=0 且跨≥2 会话。"""
        self.assertTrue(OBS.is_disputed(0, 2, 2))
        self.assertFalse(OBS.is_disputed(1, 2, 2))  # 有成功不算
        self.assertFalse(OBS.is_disputed(0, 2, 1))  # 单会话不算
        self.assertFalse(OBS.is_disputed(0, 1, 1))  # 单次失败不算

    def test_fmt_markdown_with_outcomes(self):
        """带 outcome 数据的报告含 §4B 与存疑候选标注。"""
        since, until = self._ts(1), self._ts(9, 23)
        sessions, _tasks = OBS.build_sessions(self._events(), since, until)
        coverage = {
            "hosts": set(),
            "snap_sessions": 1,
            "dom_sessions": 0,
            "snap_plugins": {"x"},
            "mod_sessions": 0,
            "snap_pct": 100.0,
        }
        args = argparse.Namespace(min_sample=20, budget=30, project=None)
        md = OBS.fmt_markdown(sessions, {}, args, "窗口", coverage, {"starts": [], "ends": []})
        self.assertIn("§4B outcome 信号", md)
        self.assertIn("存疑候选", md)
        self.assertIn("`a:b`", md)


if __name__ == "__main__":
    unittest.main()
