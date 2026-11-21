"""doc-freshness.py 纯函数与临时 git 仓集成单测。

运行: python3 -m unittest discover plugins/ainmm/scripts/tests
"""

import datetime
import importlib.util
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "doc-freshness.py"
SPEC = importlib.util.spec_from_file_location("doc_freshness", SCRIPT)
assert SPEC and SPEC.loader
DF = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(DF)


class ExtractSourcePathsTests(unittest.TestCase):
    """正文路径 token 抽取。"""

    def test_extracts_and_strips_line_suffix(self):
        """抽路径并剥 :行号 后缀，去重保序。"""
        text = "见 `src/a/b.py:42` 与 src/a/b.py，另见 `docs/x.md`（文档互链不在扩展名表）。"
        self.assertEqual(DF.extract_source_paths(text), ["src/a/b.py"])

    def test_cap_limit(self):
        """单条目超过上限就停。"""
        text = "\n".join("src/f%d.py" % i for i in range(50))
        self.assertEqual(len(DF.extract_source_paths(text)), DF.MAX_SOURCES_PER_ITEM)


class ParseDateTests(unittest.TestCase):
    """日期锚点解析。"""

    def test_parse_confirmed_from_frontmatter(self):
        """metadata.confirmed 提取日期。"""
        fm = {"metadata": {"confirmed": "2026-10-01"}}
        date, origin = DF.pick_item_date(fm, "无日期正文", Path("."), "x.md", tracked=False, cache={})
        self.assertEqual((date, origin), (datetime.date(2026, 10, 1), "confirmed"))

    def test_body_date_fallback(self):
        """无协议无 git 时退正文日期。"""
        date, origin = DF.pick_item_date({}, "正文提到 2026-09-15 落地", Path("."), "x.md", tracked=False, cache={})
        self.assertEqual((date, origin), (datetime.date(2026, 9, 15), "body"))

    def test_no_anchor_returns_none(self):
        """三处都无日期 → None/none（调用方给 unknown）。"""
        date, origin = DF.pick_item_date({}, "没有日期", Path("."), "x.md", tracked=False, cache={})
        self.assertIsNone(date)
        self.assertEqual(origin, "none")


class VerdictTests(unittest.TestCase):
    """对象轴判定。"""

    def test_stale_when_source_after_item(self):
        """源文件提交晚于条目日期 + 缓冲 → possibly_stale。"""
        verdict, reason = DF.verdict_of(
            datetime.date(2026, 10, 1),
            ["src/a.py"],
            [datetime.date(2026, 10, 3)],
            1,
        )
        self.assertEqual(verdict, "possibly_stale")
        self.assertIn("2026-10-03", reason)

    def test_fresh_within_buffer(self):
        """缓冲天内不报警（当天噪声吸收）。"""
        verdict, _ = DF.verdict_of(
            datetime.date(2026, 10, 1),
            ["src/a.py"],
            [datetime.date(2026, 10, 2)],
            1,
        )
        self.assertEqual(verdict, "fresh")

    def test_unknown_without_sources(self):
        """未检出关联源文件 → unknown 不猜。"""
        verdict, reason = DF.verdict_of(datetime.date(2026, 10, 1), [], [], 1)
        self.assertEqual((verdict, reason), ("unknown", "未检出关联源文件"))

    def test_unknown_without_date(self):
        """条目无日期锚点 → unknown 不猜。"""
        verdict, reason = DF.verdict_of(None, ["src/a.py"], [datetime.date(2026, 10, 3)], 1)
        self.assertEqual((verdict, reason), ("unknown", "条目无日期锚点"))

    def test_unknown_when_git_history_missing(self):
        """源文件全无 git 历史（未跟踪）→ unknown。"""
        verdict, reason = DF.verdict_of(datetime.date(2026, 10, 1), ["src/a.py"], [None], 1)
        self.assertEqual((verdict, reason), ("unknown", "源文件无 git 历史"))


class ResolveSourcesTests(unittest.TestCase):
    """关联源文件解析。"""

    def test_declared_source_files_win(self):
        """协议 source_files 优先于正文抽取。"""
        sources, origin = DF.resolve_sources(["src/declared.py"], "src/inline.py", Path("."), Path("docs"))
        self.assertEqual((sources, origin), (["src/declared.py"], "source_files"))

    def test_extracted_filters_docs_and_claude(self):
        """抽取过滤 docs/ 与 .claude/ 与不存在路径。"""
        root = Path(tempfile.mkdtemp())
        (root / "src").mkdir()
        (root / "src" / "real.py").write_text("x", encoding="utf-8")
        (root / "docs").mkdir()
        text = "看 src/real.py、docs/guide.md、.claude/rules/a.md、src/ghost.py"
        sources, origin = DF.resolve_sources([], text, root, root / "docs")
        self.assertEqual((sources, origin), (["src/real.py"], "extracted"))


class TempRepoIntegrationTests(unittest.TestCase):
    """临时 git 仓集成：git 提交时间驱动的判定。"""

    def _git(self, *args: str) -> None:
        subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True)

    def setUp(self):
        """搭临时 git 仓与三时点提交（源码 → 条目 → 源码再改）。"""
        self.root = Path(tempfile.mkdtemp())
        d0 = "2026-09-01T10:00:00+08:00"
        env = dict(os.environ, GIT_AUTHOR_DATE=d0, GIT_COMMITTER_DATE=d0)
        self._git("init", "-q")
        self._git("config", "user.email", "t@t")
        self._git("config", "user.name", "t")
        (self.root / "src").mkdir()
        (self.root / "src" / "app.py").write_text("print(1)\n", encoding="utf-8")
        (self.root / "docs").mkdir()
        subprocess.run(
            ["git", "-C", str(self.root), "add", "."],
            check=True,
            capture_output=True,
            env=env,
        )
        subprocess.run(["git", "-C", str(self.root), "commit", "-qm", "init"], check=True, capture_output=True, env=env)
        # 条目在源码之后落定（2026-10-01）：fresh
        (self.root / "docs" / "later.md").write_text("见 src/app.py\n", encoding="utf-8")
        d1 = "2026-10-01T10:00:00+08:00"
        env_late = dict(os.environ, GIT_AUTHOR_DATE=d1, GIT_COMMITTER_DATE=d1)
        self._git("add", ".")
        subprocess.run(
            ["git", "-C", str(self.root), "commit", "-qm", "doc"],
            check=True,
            capture_output=True,
            env=env_late,
        )
        # 源码其后又改（2026-10-05）：相对条目 possibly_stale
        d2 = "2026-10-05T10:00:00+08:00"
        env_src = dict(os.environ, GIT_AUTHOR_DATE=d2, GIT_COMMITTER_DATE=d2)
        (self.root / "src" / "app.py").write_text("print(2)\n", encoding="utf-8")
        self._git("add", ".")
        subprocess.run(
            ["git", "-C", str(self.root), "commit", "-qm", "src change"],
            check=True,
            capture_output=True,
            env=env_src,
        )

    def test_git_axis_report(self):
        """Doc 落定后源码再改 → possibly_stale；报告汇总正确。"""
        report = DF.audit_items(self.root, [("docs/later.md", "doc")], self.root / "docs", 1)
        item = report["items"][0]
        self.assertEqual(item["verdict"], "possibly_stale")
        self.assertEqual(item["date_origin"], "git")
        self.assertEqual(item["date"], "2026-10-01")
        self.assertEqual(report["summary"]["possibly_stale"], 1)

    def test_filter_ignored_keeps_memory(self):
        """Gitignore 命中的 docs 条目剔除，memory 条目保留。"""
        (self.root / ".gitignore").write_text("docs/local-note.md\n.claude/memory/\n", encoding="utf-8")
        (self.root / "docs" / "local-note.md").write_text("本地草稿\n", encoding="utf-8")
        mem = self.root / ".claude" / "memory"
        mem.mkdir(parents=True, exist_ok=True)
        (mem / "m1.md").write_text("2026-10-01 记忆条目 src/app.py\n", encoding="utf-8")
        items = DF.collect_items(self.root, self.root / "docs", with_memory=True)
        kept = DF.filter_ignored(self.root, items)
        rels = [rel for rel, _kind in kept]
        self.assertNotIn("docs/local-note.md", rels)
        self.assertIn(".claude/memory/m1.md", rels)
        self.assertIn("docs/later.md", rels)


if __name__ == "__main__":
    unittest.main()
