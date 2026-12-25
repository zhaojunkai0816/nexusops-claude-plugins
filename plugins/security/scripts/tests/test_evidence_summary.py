"""evidence_summary.py 的回归测试。

跑法：python3 -m unittest discover -s plugins/security/scripts/tests -p 'test_*.py'
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

import evidence_summary  # noqa: E402

HEADER = (
    "| ev_id | 阶段 | 操作/命令 | 结果摘要 | 等级 | 来源 | 局限性 | 原始引用 | 支撑 ev_id |\n"
    "| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
)


def make_workspace(rows, files=("runs/E001.txt",), testcase=None):
    """建一个临时工作区，写入 EVIDENCE.md 与原始引用文件。

    Args:
        rows: 表格数据行列表。
        files: 相对工作区创建的原始引用文件列表。
        testcase: unittest 用例；提供则自动清理临时目录。

    Returns:
        工作区目录路径。
    """
    directory = tempfile.mkdtemp(prefix="evidence-")
    if testcase is not None:
        testcase.addCleanup(shutil.rmtree, directory, True)
    os.makedirs(os.path.join(directory, "runs"), exist_ok=True)
    for file in files:
        with open(os.path.join(directory, file), "w", encoding="utf-8") as handle:
            handle.write("raw output\n")
    with open(os.path.join(directory, "EVIDENCE.md"), "w", encoding="utf-8") as handle:
        handle.write("# 证据台账\n\n" + HEADER + "\n".join(rows) + "\n")
    return directory


class EvidenceSummaryTest(unittest.TestCase):
    """evidence_summary 功能与 CLI 回归。"""

    def test_counts_levels_and_flags_unverified_claim(self):
        directory = make_workspace(
            [
                "| E001 | recon | subfinder | 12 子域 | observed | tool-output | 仅被动 | runs/E001.txt | - |",
                "| E002 | vuln | 子代理回报 | 待核实 | claimed | subagent-report | 未亲测 | subagent:worker | E001 |",
            ],
            testcase=self,
        )
        summary = evidence_summary.summarize(directory)
        self.assertTrue(summary["ok"])
        self.assertEqual(summary["counts"]["total"], 2)
        self.assertEqual(summary["counts"]["observed"], 1)
        self.assertEqual(summary["counts"]["claimed"], 1)
        self.assertTrue(any(item["kind"] == "unverified_claim" for item in summary["issues"]))

    def test_missing_raw_ref_and_missing_file_reported(self):
        directory = make_workspace(
            [
                "| E001 | recon | cmd | result | observed | tool-output | - | - | - |",
                "| E002 | vuln | cmd | result | observed | tool-output | - | runs/missing.txt | - |",
            ],
            testcase=self,
        )
        summary = evidence_summary.summarize(directory)
        self.assertTrue(
            any(item["ev_id"] == "E001" and item["kind"] == "missing_raw_ref" for item in summary["issues"])
        )
        self.assertTrue(
            any(item["ev_id"] == "E002" and item["kind"] == "raw_ref_not_found" for item in summary["issues"])
        )

    def test_invalid_level_rejected(self):
        directory = make_workspace(
            ["| E001 | recon | cmd | result | certain | tool-output | - | runs/E001.txt | - |"],
            testcase=self,
        )
        summary = evidence_summary.summarize(directory)
        self.assertEqual(summary["counts"]["total"], 1)
        self.assertTrue(any(item["kind"] == "invalid_level" for item in summary["issues"]))

    def test_strict_exits_2_when_issues_exist(self):
        directory = make_workspace(
            ["| E001 | recon | cmd | result | claimed | subagent-report | - | subagent:worker | - |"],
            testcase=self,
        )
        script = os.path.join(SCRIPTS, "evidence_summary.py")
        result = subprocess.run(
            [sys.executable, script, directory, "--strict", "--json"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 2)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["counts"]["claimed"], 1)


if __name__ == "__main__":
    unittest.main()
