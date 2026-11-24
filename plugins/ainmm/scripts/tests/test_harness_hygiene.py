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
    """载体卫生扫描的命中、豁免与指标。"""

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

    def test_always_loaded_near_duplicate(self):
        """归一化后近似重复的长行应命中。"""
        a = "发布插件时版本号与 CHANGELOG 必须在同一个提交里完成，不得拆成两次提交。"
        b = "发布插件时版本号与 CHANGELOG 必须在同一个提交完成，不能拆成两次提交。"
        self.write("AGENTS.md", f"# 项目\n\n{a}\n")
        self.write(".claude/rules/x.md", f"# 规则\n\n{b}\n")
        self.assertIn("always-loaded-near-duplicate", self.rules(HYGIENE.collect(self.root)))

    def test_always_loaded_concept_duplicate(self):
        """同一概念簇在多个常驻文件各有实质段落应命中。"""
        self.write(
            "AGENTS.md",
            "# 项目\n\n"
            "- 共享配置放 project.yaml，机器私有放 project.local.yaml。\n"
            "- 入库模板用 project.example.yaml，只放占位符。\n",
        )
        self.write(
            ".claude/rules/x.md",
            "# 规则\n\n"
            "- 团队配置写 project.yaml，个人机器值写 project.local.yaml。\n"
            "- 模板 project.example.yaml 不写真实值。\n",
        )
        self.assertIn("always-loaded-concept-duplicate", self.rules(HYGIENE.collect(self.root)))

    def test_pointer_orphan(self):
        """没有入链的 docs 知识文档应命中。"""
        self.write("docs/README.md", "# docs\n\n- [已链接](topics/linked.md)\n")
        self.write("docs/topics/linked.md", "# 已链接\n\n正文。\n")
        self.write("docs/topics/orphan.md", "# 孤岛\n\n正文。\n")
        result = HYGIENE.collect(self.root)
        orphans = [f for f in result["findings"] if f["rule"] == "pointer-orphan"]
        self.assertEqual([f["file"] for f in orphans], ["docs/topics/orphan.md"])

    def test_cross_skill_duplicate(self):
        """同一长行出现在三个 skill 应命中，canonical 指针句豁免。"""
        line = (
            "执行前必须核对项目真实 Gate 命令与验证门，缺失时如实标注待确认并且不阻塞主流程，"
            "也不凭记忆臆造命令，必须记录证据来源与执行结果。"
        )
        for name in ("a", "b", "c"):
            self.write(f".claude/skills/{name}/SKILL.md", f"# {name}\n\n{line}\n")
        self.assertIn("cross-skill-duplicate", self.rules(HYGIENE.collect(self.root)))
        for name in ("a", "b", "c"):
            self.write(f".claude/skills/{name}/SKILL.md", f"# {name}\n\n{HYGIENE.CANONICAL_POINTERS[0]}\n")
        self.assertNotIn("cross-skill-duplicate", self.rules(HYGIENE.collect(self.root)))

    def test_always_loaded_metrics(self):
        """常驻预算指标应区分常驻与 paths 条件层。"""
        self.write("AGENTS.md", "# 项目\n\n正文一行。\n")
        self.write(".claude/rules/cond.md", '---\npaths:\n  - "src/**"\n---\n\n# 条件\n\n正文。\n')
        metrics = HYGIENE.collect(self.root)["metrics"]["always_loaded"]
        self.assertGreaterEqual(metrics["lines"], 1)
        self.assertGreater(metrics["chars"], 0)
        self.assertTrue(any(row["file"] == "AGENTS.md" for row in metrics["files"]))
        self.assertTrue(any(row["file"] == ".claude/rules/cond.md" for row in metrics["conditional"]))
        self.assertFalse(any(row["file"] == ".claude/rules/cond.md" for row in metrics["files"]))

    def test_requirements_duplicate(self):
        """Epic 索引与 story 重复规则正文应命中。"""
        line = "同一 feature 级业务规则只应在 epic 索引写一次，story 引用它，不得重抄规则正文。"
        self.write("docs/requirements/epic-x/_index.md", f"# Epic\n\n{line}\n")
        self.write("docs/requirements/epic-x/feature-a/story-a.md", f"# Story\n\n{line}\n")
        self.assertIn("requirements-duplicate", self.rules(HYGIENE.collect(self.root)))

    def test_requirements_frontmatter_not_duplicate(self):
        """Frontmatter 行（如 originSessionId）不计入需求资产重复。"""
        frontmatter = "---\nname: x\nmetadata:\n  originSessionId: sess_x\n---\n"
        self.write("docs/requirements/epic-x/_index.md", f"{frontmatter}# Epic\n\n正文。\n")
        self.write("docs/requirements/epic-x/feature-a/story-a.md", f"{frontmatter}# Story\n\n正文。\n")
        self.assertNotIn("requirements-duplicate", self.rules(HYGIENE.collect(self.root)))

    def test_spec_duplicate_baseline_story(self):
        """Feature 基线与 story 交付设计重复正文应命中。"""
        line = "覆盖矩阵按 story 分行，每行给机检结论，不抄测试路径与 nodeid。"
        self.write("docs/spec/epic-x/feature-a/_baseline.md", f"# Baseline\n\n{line}\n")
        self.write("docs/spec/epic-x/feature-a/story-a.md", f"# Story\n\n{line}\n")
        self.assertIn("spec-duplicate", self.rules(HYGIENE.collect(self.root)))

    def test_spec_boilerplate_across_baselines(self):
        """三个以上基线共用同一段样板应命中 baseline-boilerplate。"""
        line = "本基线只装跨 story 稳定内容，story 交付设计引用本文节锚点，不重抄。"
        for name in ("a", "b", "c"):
            self.write(f"docs/spec/epic-x/feature-{name}/_baseline.md", f"# Baseline\n\n{line}\n")
        findings = [f for f in HYGIENE.collect(self.root)["findings"] if f["rule"] == "spec-duplicate"]
        self.assertIn("baseline-boilerplate", {f.get("scope") for f in findings})

    def test_only_filter(self):
        """--only 规则子集只跑指定扫描。"""
        self.write("docs/topics/orphan.md", "# 孤岛\n\n正文。\n")
        result = HYGIENE.collect(self.root, only={"pointer-orphan"})
        self.assertEqual(set(result["summary"]), {"pointer-orphan"})


if __name__ == "__main__":
    unittest.main()
