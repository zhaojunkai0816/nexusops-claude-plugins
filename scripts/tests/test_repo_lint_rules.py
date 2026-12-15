"""repo-lint 规则回归测试：引用可达性、装配孤岛、组件引用目标、过程产物、hook 装配、文档符号。

每条规则至少一个反例加一个正例；规则函数在临时仓库树里跑（ROOT / PLUGINS 全局重定向），
纯判断辅助函数直接喂文本。
"""

import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "repo-lint.py"
_spec = importlib.util.spec_from_file_location("repo_lint", SCRIPT)
repo_lint = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(repo_lint)


def write(path: str, text: str) -> str:
    """写一个 fixture 文件，父目录不存在就建。"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)
    return path


class RepoLintCase(unittest.TestCase):
    """把 repo-lint 的仓库根重定向到临时目录，每个用例自带干净的问题列表。"""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = os.path.realpath(self.tmp.name)
        self.plugins_dir = os.path.join(self.root, "plugins")
        self.external_dir = os.path.join(self.root, "external_plugins")
        os.makedirs(self.plugins_dir)
        os.makedirs(self.external_dir)
        self._saved = (
            repo_lint.ROOT,
            repo_lint.PLUGINS,
            repo_lint.EXTERNAL_PLUGINS,
            repo_lint.PLUGIN_ROOTS,
            repo_lint.problems,
            repo_lint.warnings,
        )
        repo_lint.ROOT = self.root
        repo_lint.PLUGINS = self.plugins_dir
        repo_lint.EXTERNAL_PLUGINS = self.external_dir
        repo_lint.PLUGIN_ROOTS = (self.plugins_dir, self.external_dir)
        repo_lint.problems = []
        repo_lint.warnings = []

    def tearDown(self):
        (
            repo_lint.ROOT,
            repo_lint.PLUGINS,
            repo_lint.EXTERNAL_PLUGINS,
            repo_lint.PLUGIN_ROOTS,
            repo_lint.problems,
            repo_lint.warnings,
        ) = self._saved
        self.tmp.cleanup()

    def plugin(self, name: str) -> str:
        """建一个带 plugin.json 的插件目录，返回绝对路径。"""
        base = os.path.join(self.plugins_dir, name)
        write(os.path.join(base, ".claude-plugin", "plugin.json"), json.dumps({"name": name}))
        return base

    def skill(self, plugin: str, name: str, body: str, hidden: bool = False) -> str:
        """建一个 skill 的 SKILL.md，返回绝对路径。"""
        front = '---\nname: %s\ndescription: "用户要「演示」时加载。"\n' % name
        if hidden:
            front += "user-invocable: false\n"
        front += "---\n\n"
        return write(os.path.join(self.plugin(plugin), "skills", name, "SKILL.md"), front + body)

    def rule_hits(self, rule: str, bucket=None):
        """取指定规则命中的消息列表。"""
        rows = bucket if bucket is not None else repo_lint.problems
        return [message for key, message in rows if key == rule]


class ReferenceReachabilityTest(RepoLintCase):
    """repo-skill-reference-linked：文件名 / 子目录按 token 边界算可达，子串命中不算。"""

    def test_filename_token_is_reachable(self):
        text = "读 `note.md` 再动手"
        self.assertTrue(repo_lint.reference_mentioned(text, "references/note.md", "note.md", "references/"))

    def test_substring_is_not_reachable(self):
        self.assertFalse(
            repo_lint.reference_mentioned("读 bulk-note.md", "references/note.md", "note.md", "references/")
        )

    def test_parent_directory_is_reachable(self):
        text = "细节见 references/case-design/ 目录"
        self.assertTrue(
            repo_lint.reference_mentioned(text, "references/case-design/ui.md", "ui.md", "references/case-design/")
        )

    def test_sibling_directory_is_not_reachable(self):
        text = "细节见 references/case-design2/ 目录"
        self.assertFalse(
            repo_lint.reference_mentioned(text, "references/case-design/ui.md", "ui.md", "references/case-design/")
        )

    def test_orphan_reference_is_reported(self):
        self.skill("p1", "demo", "读 bulk-note.md 再动手。\n")
        write(os.path.join(self.plugin("p1"), "skills", "demo", "references", "note.md"), "# 备注\n")
        repo_lint.check_r27_skill_reference_linked(["p1"])
        self.assertTrue(self.rule_hits("repo-skill-reference-linked"))

    def test_mentioned_reference_passes(self):
        self.skill("p1", "demo", "需要完整字段表时读 `references/note.md`。\n")
        write(os.path.join(self.plugin("p1"), "skills", "demo", "references", "note.md"), "# 备注\n")
        repo_lint.check_r27_skill_reference_linked(["p1"])
        self.assertEqual(self.rule_hits("repo-skill-reference-linked"), [])


class SkillWiringTest(RepoLintCase):
    """repo-skill-wiring-orphan：装配引用只认完整名 / 路径 / 行内代码，裸词不算。"""

    def test_bare_word_is_not_wiring(self):
        self.plugin("p1")
        self.skill("p1", "docker", "镜像方法论。\n", hidden=True)
        self.skill("p1", "other", "docker 是容器引擎，本节只讲部署。\n")
        repo_lint.check_r12_skill_wiring(["p1"])
        hits = self.rule_hits("repo-skill-wiring-orphan", repo_lint.warnings)
        self.assertTrue(any("docker" in message for message in hits), hits)

    def test_backticked_name_is_wiring(self):
        self.plugin("p1")
        self.skill("p1", "docker", "镜像方法论。\n", hidden=True)
        self.skill("p1", "other", "先按 `docker` 方法论起容器。\n")
        repo_lint.check_r12_skill_wiring(["p1"])
        self.assertFalse(self.rule_hits("repo-skill-wiring-orphan", repo_lint.warnings))

    def test_full_reference_is_wiring(self):
        self.plugin("p1")
        self.plugin("p2")
        self.skill("p1", "docker", "镜像方法论。\n", hidden=True)
        write(os.path.join(self.plugin("p2"), "agents", "dev.md"), "加载 p1:docker 方法论。\n")
        repo_lint.check_r12_skill_wiring(["p1", "p2"])
        self.assertFalse(self.rule_hits("repo-skill-wiring-orphan", repo_lint.warnings))


class ComponentTargetTest(RepoLintCase):
    """repo-component-reference-target：单段组件名按真实组件名校验，工具命令跳过。"""

    def setUp(self):
        super().setUp()
        self.plugin("p1")
        self.skill("p1", "tdd", "演示。\n")
        self.plugin("p2")
        write(os.path.join(self.plugin("p2"), "commands", "design.md"), "---\ndescription: 演示\n---\n")
        self.target = self.skill("p2", "other", "见 `p1:tdd` 与 `p2:design`。\n")

    def test_valid_single_segment_refs_pass(self):
        repo_lint.check_r18_component_reference_target(["p1", "p2"])
        self.assertEqual(self.rule_hits("repo-component-reference-target"), [])

    def test_stale_single_segment_ref_is_reported(self):
        write(self.target, "见 `p1:design` 方法论。\n")
        repo_lint.check_r18_component_reference_target(["p1", "p2"])
        self.assertTrue(any("p1:design" in message for message in self.rule_hits("repo-component-reference-target")))

    def test_tool_command_token_is_skipped(self):
        write(self.target, "跑 `mvn jacoco:check` 与 `p1:embed`。\n")
        repo_lint.check_r18_component_reference_target(["p1", "p2"])
        self.assertEqual(self.rule_hits("repo-component-reference-target"), [])


class ProcessArtifactTest(RepoLintCase):
    """repo-process-artifact：tracked 文档只拦过程产物具体指针；ADR 只拦来源 / 关联行。"""

    def test_living_doc_pointer_is_a_pointer(self):
        text = "当前路线见其 `.claude/todo/precise-testing.md`。\n"
        pointers = repo_lint.process_artifact_pointers("docs/topics/x.md", text)
        self.assertEqual(pointers, [(1, ".claude/todo/precise-testing.md")])

    def test_adr_mechanism_line_is_allowed(self):
        text = "决策台账落 `.claude/specs/DECISIONS.md`。\n"
        self.assertEqual(repo_lint.process_artifact_pointers("docs/decisions/adr-x.md", text), [])

    def test_adr_source_pointer_is_reported(self):
        text = "> 来源: 用户裁定（`.claude/memory/why.md`） · 整理: 2026-10-20\n"
        pointers = repo_lint.process_artifact_pointers("docs/decisions/adr-x.md", text)
        self.assertEqual(pointers, [(1, ".claude/memory/why.md")])

    def test_placeholder_and_glob_are_not_pointers(self):
        text = "落 `.claude/specs/<slug>/UI-DESIGN.md` 或 `.claude/handoff/handoff-*.md`。\n"
        self.assertEqual(repo_lint.process_artifact_pointers("docs/topics/x.md", text), [])


class HooksAssemblyTest(RepoLintCase):
    """repo-hooks-assembly：脚本存在、模块存在、hook shell 脚本失败静默。"""

    COMMAND = 'bash "${CLAUDE_PLUGIN_ROOT}/hooks/scripts/guard.sh" file'

    def hooks(self, plugin: str, command: str = COMMAND, modules=None) -> str:
        data = {
            "hooks": {
                "PostToolUse": [
                    {"hooks": [{"type": "command", "command": command, "shell": "bash", "onFailure": "continue"}]}
                ]
            }
        }
        if modules is not None:
            data["modules"] = modules
        return write(os.path.join(self.plugin(plugin), "hooks", "hooks.json"), json.dumps(data))

    def guard(self, body: str) -> None:
        """在 p1 下写 hooks/scripts/guard.sh。"""
        write(os.path.join(self.plugin("p1"), "hooks", "scripts", "guard.sh"), body)

    def test_missing_script_is_reported(self):
        self.hooks("p1")
        repo_lint.check_r5_hooks(["p1"])
        self.assertTrue(any("hook 脚本不存在" in message for message in self.rule_hits("repo-hooks-assembly")))

    def test_errexit_is_reported(self):
        self.hooks("p1")
        self.guard("#!/usr/bin/env bash\nset -euo pipefail\n")
        repo_lint.check_r5_hooks(["p1"])
        self.assertTrue(any("errexit" in message for message in self.rule_hits("repo-hooks-assembly")))

    def test_exit_one_is_reported(self):
        self.hooks("p1")
        self.guard("#!/usr/bin/env bash\nset -uo pipefail\nexit 1\n")
        repo_lint.check_r5_hooks(["p1"])
        self.assertTrue(any("exit 1" in message for message in self.rule_hits("repo-hooks-assembly")))

    def test_silent_script_passes(self):
        self.hooks("p1", modules=["./register.ts"])
        self.guard('#!/usr/bin/env bash\nset -uo pipefail\n[ -n "$1" ] || exit 0\n')
        write(os.path.join(self.plugin("p1"), "hooks", "register.ts"), "export function register() {}\n")
        repo_lint.check_r5_hooks(["p1"])
        self.assertEqual(self.rule_hits("repo-hooks-assembly"), [])
        self.assertEqual(self.rule_hits("repo-hooks-assembly", repo_lint.warnings), [])

    def test_missing_module_entry_is_reported(self):
        self.hooks("p1", modules=["./register.ts"])
        self.guard("#!/usr/bin/env bash\nexit 0\n")
        repo_lint.check_r5_hooks(["p1"])
        self.assertTrue(any("modules 入口不存在" in message for message in self.rule_hits("repo-hooks-assembly")))


class DocSymbolTest(RepoLintCase):
    """repo-output-badge 文档面：判定符号放行，装饰符号与围栏代码块内容不报。"""

    def test_decorative_symbol_warns(self):
        self.skill("p1", "demo", "🚀 一键搞定。\n")
        repo_lint.check_r29_doc_symbols(["p1"])
        self.assertTrue(self.rule_hits("repo-output-badge", repo_lint.warnings))

    def test_judgment_symbol_passes(self):
        self.skill("p1", "demo", "| 缺实现 | ✅ 进 GREEN |\n")
        repo_lint.check_r29_doc_symbols(["p1"])
        self.assertEqual(self.rule_hits("repo-output-badge", repo_lint.warnings), [])

    def test_fenced_code_is_skipped(self):
        self.skill("p1", "demo", "```text\n🚀 模板\n```\n")
        repo_lint.check_r29_doc_symbols(["p1"])
        self.assertEqual(self.rule_hits("repo-output-badge", repo_lint.warnings), [])


if __name__ == "__main__":
    unittest.main()
