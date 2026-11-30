"""knowledge-docs.py 单测：index / check / drift 的核心行为。

运行: python3 -m unittest discover plugins/ainmm/scripts/tests
"""

import contextlib
import importlib.util
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "knowledge-docs.py"
SPEC = importlib.util.spec_from_file_location("knowledge_docs", SCRIPT)
assert SPEC and SPEC.loader
KD = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = KD
SPEC.loader.exec_module(KD)

SESSION = "123e4567-e89b-12d3-a456-426614174000"


def write(path: Path, body: str) -> None:
    """建父目录并写文件。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")


def frontmatter(name: str, kind: str, *, desc: str = "示例", status: str | None = None, extra: str = "") -> str:
    """构造测试用 YAML 文头。"""
    lines = ["---", f"name: {name}", f"description: {desc}", "metadata:", f"  type: {kind}"]
    if status is not None:
        lines.append(f"  status: {status}")
    if extra:
        lines.append(f"  {extra}")
    lines.append(f"  originSessionId: {SESSION}")
    lines.extend(["---", ""])
    return "\n".join(lines) + "\n"


def quiet(fn, *args):
    """吞掉 stdout/stderr 并返回退出码。"""
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return fn(*args)


class KnowledgeDocsTests(unittest.TestCase):
    """index / check / drift 在临时项目的行为。"""

    def setUp(self):
        """每个用例独立临时项目根。"""
        self.root = Path(tempfile.mkdtemp())
        self.old = Path.cwd()
        os.chdir(self.root)

    def tearDown(self):
        """恢复工作目录。"""
        os.chdir(self.old)

    def test_index_writes_root_section(self):
        """Index 把 docs 文件写进根 README 的 ## 索引 段。"""
        write(self.root / "docs" / "README.md", "# docs\n\n## 索引\n\n## 约定\n")
        adr = frontmatter("adr-20261130-x", "adr", desc="示例决策", status="accepted")
        write(self.root / "docs" / "decisions" / "adr-20261130-x.md", adr + "# ADR：x\n")
        args = type("Args", (), {"docs_root": "docs", "check": False, "format": "text"})()
        self.assertEqual(quiet(KD.cmd_index, args), 0)
        body = (self.root / "docs" / "README.md").read_text(encoding="utf-8")
        self.assertIn("[ADR：x](decisions/adr-20261130-x.md)", body)
        self.assertIn("示例决策", body)

    def test_index_check_detects_drift(self):
        """索引与文档不一致时 --check 退 1。"""
        write(self.root / "docs" / "README.md", "# docs\n\n## 索引\n")
        write(self.root / "docs" / "topics" / "a.md", frontmatter("a", "topic", status="active") + "# a\n")
        args = type("Args", (), {"docs_root": "docs", "check": True, "format": "text"})()
        self.assertEqual(quiet(KD.cmd_index, args), 1)

    def test_check_reports_broken_link_and_missing_header(self):
        """Check 命中坏链与缺文头。"""
        write(self.root / "docs" / "README.md", "# docs\n")
        write(self.root / "docs" / "domain" / "bad.md", "# bad\n\n[缺失](nope.md)\n")
        report = KD.build_check_report(self.root, "docs", [], None, [])
        rule_ids = {finding["ruleId"] for finding in report["findings"]}
        self.assertIn("docs-links", rule_ids)
        self.assertIn("docs-header-schema", rule_ids)

    def test_check_does_not_require_dir_readme(self):
        """Debt / flows 不再要求目录 README。"""
        write(self.root / "docs" / "README.md", "# docs\n")
        debt = frontmatter("debt-20261130-pay-001-x", "debt", extra="confirmed: 2026-11-30")
        write(self.root / "docs" / "debt" / "debt-20261130-pay-001-x.md", debt + "# 技术债：x\n")
        write(self.root / "docs" / "flows" / "a.md", frontmatter("a", "flow", status="draft") + "# a\n")
        report = KD.build_check_report(self.root, "docs", [], None, [])
        messages = [finding["message"] for finding in report["findings"]]
        self.assertFalse(any("README" in message for message in messages), messages)

    def test_drift_non_git_returns_one(self):
        """非 git 仓 drift 退 1。"""
        write(self.root / "docs" / "README.md", "# docs\n")
        args = type(
            "Args",
            (),
            {"base": None, "docs_root": "docs", "report_unmanaged": False, "exclude": [], "format": "text"},
        )()
        self.assertEqual(quiet(KD.cmd_drift, args), 1)


if __name__ == "__main__":
    unittest.main()
