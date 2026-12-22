import importlib.util
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class CommandPolicyTests(unittest.TestCase):
    def test_workflow_commands_are_user_triggered_without_hiding(self):
        import re

        for name in ("harness-audit.md", "harness-optimize.md"):
            path = ROOT / "commands" / name
            raw = path.read_text(encoding="utf-8")
            match = re.match(r"\A---\s*\n(.*?)\n---", raw, re.S)
            self.assertIsNotNone(match, name)
            self.assertRegex(match.group(1), r"(?m)^description:\s*\S", name)
            self.assertNotRegex(match.group(1), r"(?m)^disable-model-invocation:", name)


class InventoryTests(unittest.TestCase):
    def test_discovers_assets(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "skills/demo").mkdir(parents=True)
            (root / "skills/demo/SKILL.md").write_text("---\nname: demo\ndescription: test\n---\n", encoding="utf-8")
            (root / "agents").mkdir()
            (root / "agents/reviewer.md").write_text("---\nname: reviewer\ndescription: test\n---\n", encoding="utf-8")
            (root / "commands").mkdir()
            (root / "commands/review.md").write_text("---\ndescription: review\n---\n", encoding="utf-8")
            (root / "hooks").mkdir()
            (root / "hooks/hooks.json").write_text('{"hooks":{}}', encoding="utf-8")
            (root / "scripts").mkdir()
            (root / "scripts/run.sh").write_text("exit 0", encoding="utf-8")
            (root / "scripts/__pycache__").mkdir()
            (root / "scripts/__pycache__/ignored.pyc").write_bytes(b"")
            (root / "docs").mkdir()
            (root / "docs/guide.md").write_text("# Guide", encoding="utf-8")
            (root / "tests").mkdir()
            (root / "tests/test.sh").write_text("exit 0", encoding="utf-8")
            (root / ".mcp.json").write_text("{}", encoding="utf-8")
            (root / ".lsp.json").write_text("{}", encoding="utf-8")
            result = load("inspect_harness").inventory(root)
            self.assertEqual(result["counts"]["skills"], 1)
            self.assertEqual(result["counts"]["agents"], 1)
            self.assertEqual(result["counts"]["commands"], 1)
            self.assertEqual(result["commands"][0]["name"], "review")
            self.assertEqual(result["counts"]["hook_configs"], 1)
            self.assertEqual(result["counts"]["scripts"], 1)
            self.assertEqual(result["counts"]["docs"], 1)
            self.assertEqual(result["counts"]["tests"], 1)
            self.assertEqual(result["counts"]["integration_configs"], 2)
            self.assertEqual(result["scripts"], ["scripts/run.sh"])

    def test_project_inventory_includes_commands(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "commands").mkdir()
            (root / "commands/review.md").write_text("---\ndescription: review\n---\n", encoding="utf-8")
            result = load("inventory").inventory(root)
            self.assertEqual(result["commands"], ["commands/review.md"])
            self.assertEqual(result["counts"]["commands"], 1)

    def test_project_inventory_discovers_claude_scoped_assets_and_excludes_generated_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".claude/skills/demo").mkdir(parents=True)
            (root / ".claude/skills/demo/SKILL.md").write_text(
                "---\nname: demo\ndescription: test\n---\n", encoding="utf-8"
            )
            (root / ".claude/agents").mkdir(parents=True)
            (root / ".claude/agents/reviewer.md").write_text(
                "---\nname: reviewer\ndescription: test\n---\n", encoding="utf-8"
            )
            (root / ".claude/commands").mkdir(parents=True)
            (root / ".claude/commands/review.md").write_text("---\ndescription: review\n---\n", encoding="utf-8")
            (root / ".claude/rules").mkdir(parents=True)
            (root / ".claude/rules/safety.md").write_text("# Safety", encoding="utf-8")
            (root / ".claude/settings.json").write_text('{"hooks":{}}', encoding="utf-8")
            (root / ".claude/settings.local.json").write_text('{"model":"test"}', encoding="utf-8")
            (root / ".claude/scripts").mkdir(parents=True)
            (root / ".claude/scripts/check.sh").write_text("exit 0", encoding="utf-8")
            (root / "CLAUDE.md").write_text("# Project", encoding="utf-8")
            (root / "scripts/__pycache__").mkdir(parents=True)
            (root / "scripts/__pycache__/ignored.pyc").write_bytes(b"")
            (root / ".git/commands").mkdir(parents=True)
            (root / ".git/commands/ignored.md").write_text("# ignored", encoding="utf-8")
            result = load("inventory").inventory(root)
            self.assertEqual(result["counts"]["skills"], 1)
            self.assertEqual(result["counts"]["agents"], 1)
            self.assertEqual(result["counts"]["commands"], 1)
            self.assertEqual(result["counts"]["hook_configs"], 1)
            self.assertEqual(result["counts"]["settings_files"], 2)
            self.assertEqual(result["counts"]["rules"], 1)
            self.assertEqual(result["counts"]["context_files"], 1)
            self.assertIn(".claude/scripts/check.sh", result["scripts"])
            self.assertNotIn("scripts/__pycache__/ignored.pyc", result["scripts"])
            self.assertNotIn(".git/commands/ignored.md", result["commands"])


class AgentTests(unittest.TestCase):
    def test_parses_frontmatter_lists(self):
        module = load("inspect_agent")
        fields, errors = module.parse_frontmatter(
            "---\nname: reviewer\ntools:\n  - Read\nskills:\n  - better-writing\n---\n"
        )
        self.assertEqual(fields["name"], "reviewer")
        self.assertEqual(fields["tools"], ["Read"])
        self.assertEqual(fields["skills"], ["better-writing"])
        self.assertEqual(errors, [])

    def test_detects_readonly_write_conflict(self):
        module = load("check_agent")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "agent.md"
            path.write_text(
                "---\nname: x\ndescription: x\ntools: Read, Edit\n---\nread-only reviewer", encoding="utf-8"
            )
            self.assertTrue(any("冲突" in item for item in module.check(path)))


class HookConfigTests(unittest.TestCase):
    def test_accepts_structural_config(self):
        module = load("validate_hooks_config")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "hooks.json"
            path.write_text(
                '{"hooks":{"PostToolUse":[{"matcher":"Write","hooks":['
                '{"type":"command","command":"python check.py","timeout":10}]}]}}',
                encoding="utf-8",
            )
            self.assertEqual(module.validate(path), [])

    def test_rejects_bad_timeout(self):
        module = load("validate_hooks_config")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "hooks.json"
            path.write_text(
                '{"hooks":{"PostToolUse":[{"hooks":[{"type":"command","command":"x","timeout":0}]}]}}', encoding="utf-8"
            )
            self.assertTrue(any("timeout" in item for item in module.validate(path)))

    def test_rejects_boolean_timeout(self):
        module = load("validate_hooks_config")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "hooks.json"
            path.write_text(
                '{"hooks":{"PostToolUse":[{"hooks":[{"type":"command","command":"x","timeout":true}]}]}}',
                encoding="utf-8",
            )
            self.assertTrue(any("timeout" in item for item in module.validate(path)))


class PluginValidationTests(unittest.TestCase):
    def _fixture(self, repo):
        plugin = repo / "plugins/better-harness"
        (plugin / ".claude-plugin").mkdir(parents=True)
        (repo / ".claude-plugin").mkdir()
        (plugin / "skills/demo/references").mkdir(parents=True)
        (plugin / "skills/demo/SKILL.md").write_text(
            "---\nname: demo\ndescription: test\n---\nRead references/guide.md.", encoding="utf-8"
        )
        (plugin / "skills/demo/references/guide.md").write_text("# Guide", encoding="utf-8")
        (plugin / ".claude-plugin/plugin.json").write_text(
            '{"name":"better-harness","version":"1","description":"test"}', encoding="utf-8"
        )
        (repo / ".claude-plugin/marketplace.json").write_text(
            '{"owner":{"name":"test"},"plugins":[{"name":"better-harness","source":"./plugins/better-harness"}]}',
            encoding="utf-8",
        )
        return plugin

    def test_accepts_valid_manifest_marketplace_and_markdown_link(self):
        module = load("validate")
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            plugin = self._fixture(repo)
            (plugin / "skills/demo/SKILL.md").write_text(
                "---\nname: demo\ndescription: test\n---\nRead [the guide](references/guide.md).", encoding="utf-8"
            )
            self.assertEqual(module.validate(plugin, repo), [])

    def test_validates_command_frontmatter_and_local_links(self):
        module = load("validate")
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            plugin = self._fixture(repo)
            (plugin / "commands").mkdir()
            (plugin / "commands/review.md").write_text(
                "---\ndescription: review command\n---\nRead [guide](../skills/demo/references/guide.md).",
                encoding="utf-8",
            )
            self.assertEqual(module.validate(plugin, repo), [])

    def test_rejects_command_without_description(self):
        module = load("validate")
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            plugin = self._fixture(repo)
            (plugin / "commands").mkdir()
            (plugin / "commands/review.md").write_text("---\nname: review\n---\nbody", encoding="utf-8")
            self.assertTrue(any("frontmatter 缺少字段 description" in x for x in module.validate(plugin, repo)))

    def test_rejects_missing_markdown_link(self):
        module = load("validate")
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            plugin = self._fixture(repo)
            (plugin / "skills/demo/SKILL.md").write_text(
                "---\nname: demo\ndescription: test\n---\nRead [missing](references/missing.md).", encoding="utf-8"
            )
            self.assertTrue(any("本地引用不存在：references/missing.md" in x for x in module.validate(plugin, repo)))

    def test_rejects_missing_bare_script_path_in_code_block(self):
        module = load("validate")
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            plugin = self._fixture(repo)
            fence = chr(96) * 3
            body = f"---\nname: demo\ndescription: test\n---\n{fence}bash\npython3 scripts/missing.py\n{fence}\n"
            (plugin / "skills/demo/SKILL.md").write_text(body, encoding="utf-8")
            self.assertTrue(any("本地引用不存在：scripts/missing.py" in x for x in module.validate(plugin, repo)))

    def test_rejects_reference_escape(self):
        module = load("validate")
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            plugin = self._fixture(repo)
            (plugin / "skills/demo/SKILL.md").write_text(
                "---\nname: demo\ndescription: test\n---\n[escape](../../../../outside.md)", encoding="utf-8"
            )
            self.assertTrue(any("超出允许的根目录" in x for x in module.validate(plugin, repo)))

    def test_rejects_non_object_manifest(self):
        module = load("validate")
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            plugin = repo / "plugin"
            (plugin / ".claude-plugin").mkdir(parents=True)
            (repo / ".claude-plugin").mkdir()
            (plugin / ".claude-plugin/plugin.json").write_text("[]", encoding="utf-8")
            (repo / ".claude-plugin/marketplace.json").write_text("{}", encoding="utf-8")
            self.assertTrue(any("顶层值必须是对象" in x for x in module.validate(plugin, repo)))

    def test_ignores_generic_reference_category_prose(self):
        module = load("validate")
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            plugin = self._fixture(repo)
            (plugin / "skills/demo/SKILL.md").write_text(
                "---\nname: demo\ndescription: test\n---\n"
                "References, examples, and scripts are different resource categories.",
                encoding="utf-8",
            )
            self.assertEqual(module.validate(plugin, repo), [])

    def test_checks_markdown_links_in_reference_and_docs_files(self):
        module = load("validate")
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            plugin = self._fixture(repo)
            docs = plugin / "docs"
            docs.mkdir()
            (docs / "guide.md").write_text("[missing](missing.md)", encoding="utf-8")
            self.assertTrue(
                any("docs/guide.md：本地引用不存在：missing.md" in x for x in module.validate(plugin, repo))
            )

    def test_rejects_missing_reference_style_markdown_link(self):
        module = load("validate")
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            plugin = self._fixture(repo)
            (plugin / "docs").mkdir()
            (plugin / "docs/guide.md").write_text("[missing]: references/not-found.md\n\n[missing]", encoding="utf-8")
            self.assertTrue(any("references/not-found.md" in x for x in module.validate(plugin, repo)))

    def test_checks_links_inside_skill_references(self):
        module = load("validate")
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            plugin = self._fixture(repo)
            (plugin / "skills/demo/references/guide.md").write_text("[missing](missing.md)", encoding="utf-8")
            self.assertTrue(
                any(
                    "skills/demo/references/guide.md：本地引用不存在：missing.md" in x
                    for x in module.validate(plugin, repo)
                )
            )

    def test_allows_repo_level_report_links_from_plugin_readme(self):
        module = load("validate")
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            plugin = self._fixture(repo)
            reports = repo / ".claude/reports"
            reports.mkdir(parents=True)
            (reports / "report.md").write_text("# Report", encoding="utf-8")
            (plugin / "README.md").write_text("[report](../../.claude/reports/report.md)", encoding="utf-8")
            self.assertEqual(module.validate(plugin, repo), [])


if __name__ == "__main__":
    unittest.main()
