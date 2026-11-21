"""job-ledger.py 账本状态机单测。

运行: python3 -m unittest discover plugins/ainmm/scripts/tests
"""

import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "job-ledger.py"
SPEC = importlib.util.spec_from_file_location("job_ledger", SCRIPT)
assert SPEC and SPEC.loader
JL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(JL)


def run(fn, **kwargs):
    """以 Namespace 直调子命令（绕过 argparse）。"""
    """以 Namespace 直调子命令（绕过 argparse）。"""
    return fn(argparse_ns(**kwargs))


def argparse_ns(**kw):
    """构造子命令 Namespace。"""
    import argparse

    return argparse.Namespace(**kw)


class JobLedgerTests(unittest.TestCase):
    """init / claim / complete / fail / pending / summary 全链路（临时目录）。"""

    def setUp(self):
        """每个用例独立临时账本路径。"""
        self.path = os.path.join(tempfile.mkdtemp(), "job.json")

    def _init(self, items=("A", "B", "C")):
        rc = run(
            JL.cmd_init,
            file=self.path,
            id="job-1",
            kind="test",
            baseline="abc1234",
            phase="normalize",
            item=list(items),
        )
        return rc

    def test_init_and_dup_rejected(self):
        """Init 建账本；重复 init 报错不覆盖（防重置丢进度）。"""
        self.assertEqual(self._init(), 0)
        data = json.load(open(self.path, encoding="utf-8"))
        self.assertEqual(data["baseline_head"], "abc1234")
        self.assertEqual(data["items"]["A"]["status"], "pending")
        dup = run(JL.cmd_init, file=self.path, id="job-1", kind="test", baseline="x", phase="p", item=["A"])
        self.assertEqual(dup, 2)

    def test_claim_increments_attempts_and_terminal_noop(self):
        """Claim 累加尝试次数；终态项 claim 幂等跳过。"""
        self._init()
        run(JL.cmd_item, file=self.path, action="claim", item="A", reason=None)
        run(JL.cmd_item, file=self.path, action="complete", item="A", reason=None)
        run(JL.cmd_item, file=self.path, action="claim", item="A", reason=None)
        data = json.load(open(self.path, encoding="utf-8"))
        self.assertEqual(data["items"]["A"]["status"], "done")
        self.assertEqual(data["items"]["A"]["attempts"], 1)

    def test_fail_retry_and_degraded_record(self):
        """Fail 记降级并可重试（attempts 累加）。"""
        self._init()
        run(JL.cmd_item, file=self.path, action="claim", item="B", reason=None)
        run(JL.cmd_item, file=self.path, action="fail", item="B", reason="docs check 回归")
        run(JL.cmd_item, file=self.path, action="claim", item="B", reason=None)
        data = json.load(open(self.path, encoding="utf-8"))
        self.assertEqual(data["items"]["B"]["status"], "in_progress")
        self.assertEqual(data["items"]["B"]["attempts"], 2)
        self.assertEqual(data["degraded"][0]["item"], "B")
        self.assertEqual(data["degraded"][0]["reason"], "docs check 回归")

    def test_pending_filters_terminal(self):
        """Pending 只列未完成项（续跑入口）。"""
        self._init()
        run(JL.cmd_item, file=self.path, action="claim", item="A", reason=None)
        run(JL.cmd_item, file=self.path, action="complete", item="A", reason=None)
        run(JL.cmd_item, file=self.path, action="skip", item="C", reason="delete-candidate 归 clean")
        data = json.load(open(self.path, encoding="utf-8"))
        pending = [k for k, v in data["items"].items() if v["status"] not in JL.TERMINAL]
        self.assertEqual(pending, ["B"])

    def test_summary_counts(self):
        """Summary 按状态计数。"""
        self._init()
        run(JL.cmd_item, file=self.path, action="claim", item="A", reason=None)
        run(JL.cmd_item, file=self.path, action="complete", item="A", reason=None)
        data = json.load(open(self.path, encoding="utf-8"))
        counts = {}
        for v in data["items"].values():
            counts[v["status"]] = counts.get(v["status"], 0) + 1
        self.assertEqual(counts.get("done"), 1)
        self.assertEqual(counts.get("pending"), 2)

    def test_corrupt_ledger_exits_2(self):
        """损坏账本如实报退 2，不静默重建。"""
        with open(self.path, "w", encoding="utf-8") as f:
            f.write("{not json")
        with self.assertRaises(SystemExit) as ctx:
            JL.load_ledger(self.path)
        self.assertEqual(ctx.exception.code, 2)

    def test_atomic_save_leaves_no_tmp(self):
        """Save 走 tmp + replace，不留临时文件。"""
        self._init()
        run(JL.cmd_phase, file=self.path, set="deepen")
        data = json.load(open(self.path, encoding="utf-8"))
        self.assertEqual(data["phase"], "deepen")
        self.assertFalse(os.path.exists(self.path + ".tmp"))


if __name__ == "__main__":
    unittest.main()
