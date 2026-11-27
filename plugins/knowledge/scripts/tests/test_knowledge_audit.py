"""knowledge-audit.py 的纯函数与扫描单测。

运行: python3 -m unittest discover plugins/knowledge/scripts/tests
"""

import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "knowledge-audit.py"
SPEC = importlib.util.spec_from_file_location("knowledge_audit", SCRIPT)
assert SPEC and SPEC.loader
AUDIT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDIT)


class KnowledgeAuditTests(unittest.TestCase):
    """确定性审计辅助函数。"""

    def test_parse_frontmatter_nested_and_list(self):
        """Frontmatter 应读取 metadata 嵌套键与 source_files 列表。"""
        text = (
            "---\nname: x\ndescription: y\nmetadata:\n  type: domain\n  status: active\n"
            "  confirmed: 2026-11-18\n  source_files:\n    - src/a.py\n    - src/b.py\n"
            "  anchor_commit: abc123\n---\n\n# X\n"
        )
        meta = AUDIT.parse_frontmatter(text)["metadata"]
        self.assertEqual(meta["type"], "domain")
        self.assertEqual(meta["source_files"], ["src/a.py", "src/b.py"])
        self.assertEqual(meta["anchor_commit"], "abc123")

    def test_doc_type(self):
        """按 docs 相对路径推断文档类型。"""
        self.assertEqual(AUDIT.doc_type(Path("README.md")), "root-readme")
        self.assertEqual(AUDIT.doc_type(Path("domain/README.md")), "dir-readme")
        self.assertEqual(AUDIT.doc_type(Path("domain/concept.md")), "domain")
        self.assertEqual(AUDIT.doc_type(Path("architecture/scheduling/dispatch.md")), "architecture")

    def test_missing_sections(self):
        """深度契约关键词缺失应被列出。"""
        missing = AUDIT.missing_sections("# 只有背景和结论", "decisions")
        self.assertIn("备选", missing)
        self.assertNotIn("背景", missing)

    def test_depth_score_thin(self):
        """一句话占位文档深度分应低于阈值。"""
        score = AUDIT.depth_score("# 目录\n\n一句话。\n", "dir-readme", 3, 1, 0)
        self.assertLess(score, 0.7)

    def test_process_refs_and_absolute_paths(self):
        """过程产物引用与本机绝对路径应被识别。"""
        text = "见 .claude/specs/x.md 与 /Users/foo/bar.md"
        self.assertTrue(AUDIT.PROCESS_REF_RE.search(text))
        self.assertTrue(AUDIT.ABS_PATH_RE.search(text))

    def test_tombstone(self):
        """墓碑句应被识别。"""
        self.assertTrue(AUDIT.TOMBSTONE_RE.search("该机制已退役。"))

    def test_scope_matching(self):
        """--only 同时接受项目根相对与 docs 根相对。"""
        self.assertTrue(AUDIT.matches_scope("docs/domain/x.md", "domain/x.md", ["domain"]))
        self.assertTrue(AUDIT.matches_scope("docs/domain/x.md", "domain/x.md", ["docs/domain"]))
        self.assertFalse(AUDIT.matches_scope("docs/ui/x.md", "ui/x.md", ["domain"]))

    def test_prose_metrics_long_block_and_nesting(self):
        """超长块与嵌套全角括号应被识别。"""
        text = "# 标题\n\n- " + "长" * 301 + "\n- 条件（外层（内层））\n"
        metrics = AUDIT.prose_metrics(text)
        self.assertEqual(len(metrics["long_blocks"]), 1)
        self.assertEqual(metrics["long_blocks"][0]["chars"], 302)
        self.assertTrue(metrics["nested_paren_lines"])

    def test_prose_metrics_ignores_code_and_tables(self):
        """代码块、表格与行内代码不计入长块和嵌套括号。"""
        text = "# 标题\n\n```text\n" + "长" * 400 + "\n```\n\n| a | b |\n| --- | --- |\n| `（x（y））` | z |\n"
        metrics = AUDIT.prose_metrics(text)
        self.assertEqual(metrics["long_blocks"], [])
        self.assertEqual(metrics["nested_paren_lines"], [])

    def test_prose_metrics_heading_jump(self):
        """标题跳级应被识别。"""
        metrics = AUDIT.prose_metrics("# A\n\n## B\n\n#### D\n")
        self.assertEqual(metrics["heading_jumps"], [{"line": 5, "from": 2, "to": 4}])

    def test_build_report_smoke(self):
        """临时 docs 目录应产出文件与目录指标。"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            docs = root / "docs"
            (docs / "domain").mkdir(parents=True)
            (docs / "domain" / "README.md").write_text(
                "---\nname: README\ndescription: d\nmetadata:\n  type: domain\n"
                "  source_files:\n    - src/a.py\n---\n\n# 域\n\n## 定位\n\n## 放什么\n\n## 命名\n\n## 索引\n",
                encoding="utf-8",
            )
            report = AUDIT.build_report(root, docs, 0.7, [], [])
            self.assertEqual(report["summary"]["files"], 1)
            domain_dir = next(item for item in report["directories"] if item["path"].endswith("docs/domain"))
            self.assertTrue(domain_dir["readme"])


if __name__ == "__main__":
    unittest.main()
