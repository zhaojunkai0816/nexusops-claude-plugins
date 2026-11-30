"""knowledge-scaffold.py 单测：init / add / template / list 与幂等语义。

运行: python3 -m unittest discover plugins/ainmm/scripts/tests
"""

import contextlib
import importlib.util
import io
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "knowledge-scaffold.py"
SPEC = importlib.util.spec_from_file_location("knowledge_scaffold", SCRIPT)
assert SPEC and SPEC.loader
KS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(KS)


def quiet(fn, *args):
    """吞掉脚本 stdout/stderr，返回退出码。"""
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return fn(*args)


class KnowledgeScaffoldTests(unittest.TestCase):
    """各子命令在临时目录的落盘与幂等行为。"""

    def setUp(self):
        """每个用例独立临时 docs 根。"""
        self.root = Path(tempfile.mkdtemp()) / "docs"

    def test_init_creates_single_root_readme(self):
        """Init 只建 docs/README.md，含目录表 / 索引 / 知识地图 / 全局约定。"""
        self.assertEqual(quiet(KS.cmd_init, str(self.root), False), 0)
        body = (self.root / "README.md").read_text(encoding="utf-8")
        self.assertIn("## 目录（按需创建）", body)
        self.assertIn("## 索引", body)
        self.assertIn("## 知识地图（按需查阅路径）", body)
        self.assertIn("## 全局约定（跨目录）", body)
        self.assertIn("| `decisions/` |", body)
        self.assertFalse((self.root / "decisions").exists())

    def test_init_idempotent_without_force(self):
        """已存在且未 force 时跳过，不覆盖既有内容。"""
        self.root.mkdir(parents=True)
        readme = self.root / "README.md"
        readme.write_text("既有内容\n", encoding="utf-8")
        self.assertEqual(quiet(KS.cmd_init, str(self.root), False), 0)
        self.assertEqual(readme.read_text(encoding="utf-8"), "既有内容\n")

    def test_init_force_overwrites(self):
        """--force 覆盖既有 README。"""
        self.root.mkdir(parents=True)
        readme = self.root / "README.md"
        readme.write_text("旧\n", encoding="utf-8")
        self.assertEqual(quiet(KS.cmd_init, str(self.root), True), 0)
        self.assertIn("# docs/", readme.read_text(encoding="utf-8"))

    def test_add_creates_dir_without_readme(self):
        """Add 只建目录，不建目录 README。"""
        self.assertEqual(quiet(KS.cmd_add, "decisions", str(self.root)), 0)
        self.assertTrue((self.root / "decisions").is_dir())
        self.assertFalse((self.root / "decisions" / "README.md").exists())

    def test_add_unknown_type(self):
        """未知类型退 2，不建目录。"""
        self.assertEqual(quiet(KS.cmd_add, "nope", str(self.root)), 2)
        self.assertFalse((self.root / "nope").exists())

    def test_add_idempotent(self):
        """目录已存在时跳过。"""
        self.assertEqual(quiet(KS.cmd_add, "debt", str(self.root)), 0)
        self.assertEqual(quiet(KS.cmd_add, "debt", str(self.root)), 0)

    def test_template_adr_copies_skeleton(self):
        """Template adr 复制 ADR 骨架到输出路径。"""
        out = Path(tempfile.mkdtemp()) / "adr-20261130-x.md"
        self.assertEqual(quiet(KS.cmd_template, "adr", str(out), False), 0)
        body = out.read_text(encoding="utf-8")
        self.assertIn("metadata:", body)
        self.assertIn("## 背景", body)
        self.assertIn("## 备选", body)

    def test_template_debt_copies_skeleton(self):
        """Template debt 复制技术债骨架，含四节。"""
        out = Path(tempfile.mkdtemp()) / "debt-x.md"
        self.assertEqual(quiet(KS.cmd_template, "debt", str(out), False), 0)
        body = out.read_text(encoding="utf-8")
        self.assertIn("## 成因与取舍", body)
        self.assertIn("## 偿还", body)
        self.assertIn("## 证据", body)

    def test_template_refuses_overwrite(self):
        """目标已存在且未 force 时退 1，不覆盖。"""
        out = Path(tempfile.mkdtemp()) / "adr.md"
        out.write_text("真实文档\n", encoding="utf-8")
        self.assertEqual(quiet(KS.cmd_template, "adr", str(out), False), 1)
        self.assertEqual(out.read_text(encoding="utf-8"), "真实文档\n")

    def test_list_covers_standard_dirs(self):
        """List 覆盖 decisions / debt / domain 等标准目录。"""
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(KS.cmd_list(), 0)
        output = buf.getvalue()
        for name in ("decisions/", "debt/", "domain/", "requirements/"):
            self.assertIn(name, output)


if __name__ == "__main__":
    unittest.main()
