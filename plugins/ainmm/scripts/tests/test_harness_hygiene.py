"""harness-hygiene.py 的确定性扫描单测。

运行: python3 -m unittest discover plugins/ainmm/scripts/tests
"""

import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "harness-hygiene.py"
SPEC = importlib.util.spec_from_file_location("harness_hygiene", SCRIPT)
assert SPEC and SPEC.loader
HYGIENE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(HYGIENE)

SHARED = "同一条规范事实在两个常驻载体里重复出现时应当被扫描出来，因为两处都会自动加载。"


class HarnessHygieneTests(unittest.TestCase):
    """六类载体卫生扫描的命中与干净项目。"""

    def setUp(self):
        """创建临时项目根。"""
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        """清理临时项目根。"""
        self._tmp.cleanup()

    def write(self, rel, text):
        """写入项目内文件。"""
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def rules(self, result):
        """返回命中的规则 ID 集合。"""
        return {f["rule"] for f in result["findings"]}

    def test_clean_project(self):
        """没有问题时 findings 为空。"""
        self.write("AGENTS.md", "# 项目\n\n一句话定位。\n")
        result = HYGIENE.collect(self.root)
        self.assertEqual(result["findings"], [])

    def test_always_loaded_duplicate(self):
        """AGENTS.md 与 rules 重复长行应命中。"""
        self.write("AGENTS.md", f"# 项目\n\n{SHARED}\n")
        self.write(".claude/rules/x.md", f"# 规则\n\n{SHARED}\n")
        self.assertIn("always-loaded-duplicate", self.rules(HYGIENE.collect(self.root)))

    def test_rule_path_noise(self):
        """以 rules 路径为准的复述应命中。"""
        self.write("AGENTS.md", "# 项目\n\n以 `.claude/rules/verification-gates.md` 为准。\n")
        self.assertIn("rule-path-noise", self.rules(HYGIENE.collect(self.root)))

    def test_auto_load_restatement(self):
        """对规则自动加载事实的复述应命中。"""
        self.write(".claude/commands/x.md", "# X\n\n项目规则已自动加载，缺项不凭记忆。\n")
        self.assertIn("auto-load-restatement", self.rules(HYGIENE.collect(self.root)))

    def test_load_process_narration(self):
        """长篇描述上下文/rules 加载过程应命中。"""
        self.write(".claude/commands/x.md", "# X\n\n执行前读 `AGENTS.md`/`MEMORY.md` 拿上下文。\n")
        self.assertIn("load-process-narration", self.rules(HYGIENE.collect(self.root)))

    def test_memory_rule(self):
        """记忆专用规则文件应命中。"""
        self.write(".claude/rules/memory-convention.md", "# 记忆\n\n约定。\n")
        self.assertIn("memory-rule", self.rules(HYGIENE.collect(self.root)))

    def test_prose_date(self):
        """正文变更史日期应命中。"""
        self.write(".claude/rules/x.md", "# 规则\n\n2026-11-05 起入口退役。\n")
        self.assertIn("prose-date", self.rules(HYGIENE.collect(self.root)))

    def test_monster_table_cell(self):
        """超长表格单元格应命中。"""
        self.write("README.md", f"# 项目\n\n| 项 | 说明 |\n| --- | --- |\n| x | {'y' * 301} |\n")
        self.assertIn("monster-table-cell", self.rules(HYGIENE.collect(self.root)))

    def test_summary_duplication(self):
        """SKILL.md 与自家 reference 重复长行应命中。"""
        line = "同一条摘要不应同时写在 SKILL.md 正文和 references 里，否则两处会漂移。"
        self.write(".claude/skills/demo/SKILL.md", f"# Demo\n\n{line}\n")
        self.write(".claude/skills/demo/references/x.md", f"# X\n\n{line}\n")
        self.assertIn("summary-duplication", self.rules(HYGIENE.collect(self.root)))

    def test_date_exceptions(self):
        """ADR/debt ID 与格式示例不命中。"""
        self.write(".claude/rules/x.md", "# 规则\n\n- adr-20261117-foo.md\n- `<YYYY-MM-DD>`\n")
        self.assertNotIn("prose-date", self.rules(HYGIENE.collect(self.root)))


if __name__ == "__main__":
    unittest.main()
