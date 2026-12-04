"""progress.py 进度状态机单测——走真实 CLI 入口（parse_args + 子命令分发）。

断言走公共输出（pending / summary 的 stdout JSON），不摸内部文件结构；
CLI 契约（子命令、choices、必填项）由 parse_args 用例钉住。

运行: python3 -m unittest discover plugins/ainmm/scripts/tests
"""

import contextlib
import importlib.util
import io
import json
import os
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "progress.py"
SPEC = importlib.util.spec_from_file_location("nexusops_ainmm_progress", SCRIPT)
assert SPEC and SPEC.loader
PROG = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PROG)


def run(*argv):
    """按真实命令行参数解析并执行子命令，返回退出码。"""
    args = PROG.parse_args(list(argv))
    return args.fn(args)


def run_json(*argv):
    """执行子命令并解析其 stdout JSON（退出码非 0 即失败）。"""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = run(*argv)
    assert rc == 0, "子命令失败：%s（rc=%d）" % (argv, rc)
    return json.loads(buf.getvalue())


class ProgressTests(unittest.TestCase):
    """init / start / complete / fail / skip / pending / summary 全链路（临时目录）。"""

    def setUp(self):
        """每个用例独立临时进度文件。"""
        self.path = os.path.join(tempfile.mkdtemp(), "progress.json")

    def _init(self, items=("A", "B", "C")):
        """建进度，登记 items。"""
        argv = ["init", "--file", self.path, "--id", "run-1", "--kind", "test"]
        argv += ["--baseline", "abc1234", "--phase", "normalize"]
        for i in items:
            argv += ["--item", i]
        return run(*argv)

    def test_init_and_dup_rejected(self):
        """Init 建进度；重复 init 报错退 2 不覆盖（防重置丢进度）。"""
        self.assertEqual(self._init(), 0)
        payload = run_json("pending", "--file", self.path, "--format", "json")
        self.assertEqual(len(payload["pending"]), 3)
        dup = run("init", "--file", self.path, "--id", "run-1", "--item", "A")
        self.assertEqual(dup, 2)

    def test_start_terminal_noop(self):
        """Start 置进行中；done 项再 start 幂等跳过。"""
        self._init()
        run("start", "--file", self.path, "A")
        run("complete", "--file", self.path, "A")
        run("start", "--file", self.path, "A")
        payload = run_json("summary", "--file", self.path, "--format", "json")
        self.assertEqual(payload["summary"]["done"], 1)
        self.assertEqual(payload["summary"]["pending"], 2)

    def test_fail_retry_and_failures_record(self):
        """Fail 记失败原因并可 start 重试（attempts 累加，经 pending 输出验证）。"""
        self._init()
        run("start", "--file", self.path, "B")
        run("fail", "--file", self.path, "B", "--reason", "docs check 回归")
        run("start", "--file", self.path, "B")
        payload = run_json("pending", "--file", self.path, "--format", "json")
        rows = {k: v for k, v in payload["pending"]}
        self.assertEqual(rows["B"]["status"], "in_progress")
        self.assertEqual(rows["B"]["attempts"], 2)
        summary = run_json("summary", "--file", self.path, "--format", "json")
        self.assertEqual(summary["failures"][0]["item"], "B")
        self.assertEqual(summary["failures"][0]["reason"], "docs check 回归")

    def test_pending_filters_terminal(self):
        """Pending 只列未完成项（续跑入口）。"""
        self._init()
        run("start", "--file", self.path, "A")
        run("complete", "--file", self.path, "A")
        run("skip", "--file", self.path, "C", "--reason", "范围外")
        payload = run_json("pending", "--file", self.path, "--format", "json")
        self.assertEqual([k for k, _ in payload["pending"]], ["B"])

    def test_summary_counts_and_text(self):
        """Summary JSON 按状态计数；text 格式含计数与任务 ID。"""
        self._init()
        run("start", "--file", self.path, "A")
        run("complete", "--file", self.path, "A")
        summary = run_json("summary", "--file", self.path, "--format", "json")
        self.assertEqual(summary["summary"]["done"], 1)
        self.assertEqual(summary["summary"]["pending"], 2)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            run("summary", "--file", self.path)
        self.assertIn("done 1", buf.getvalue())
        self.assertIn("run-1", buf.getvalue())

    def test_corrupt_progress_exits_2(self):
        """损坏进度文件如实报退 2，不静默重建。"""
        with open(self.path, "w", encoding="utf-8") as f:
            f.write("{not json")
        with self.assertRaises(SystemExit) as ctx:
            run("summary", "--file", self.path)
        self.assertEqual(ctx.exception.code, 2)

    def test_atomic_save_leaves_no_tmp(self):
        """写盘走 tmp + replace，不留临时文件；phase 经 pending 输出验证。"""
        self._init()
        run("phase", "--file", self.path, "deepen")
        payload = run_json("pending", "--file", self.path, "--format", "json")
        self.assertEqual(payload["phase"], "deepen")
        self.assertFalse(os.path.exists(self.path + ".tmp"))

    def test_cli_contract(self):
        """CLI 契约：未知子命令 / 缺项 ID 被 argparse 拒绝（SystemExit）。"""
        with self.assertRaises(SystemExit):
            run("bogus", "--file", self.path)
        with self.assertRaises(SystemExit):
            run("start", "--file", self.path)


if __name__ == "__main__":
    unittest.main()
