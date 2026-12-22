"""check.py 与机检脚本的回归测试。

覆盖：总入口的类型判定、输出契约、模块隔离，以及各机检的结构事实判据
（description 硬限、reference 回指、frontmatter 字段面、绝对路径、跨插件引用）。
"""

import contextlib
import io
import json
import os
import sys
import tempfile
import types
import unittest

SCRIPTS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

import check  # noqa: E402

CLEAN_SKILL = """---
name: demo
description: "用户要「做演示」时加载。演示方法论。"
user-invocable: false
---

# 演示

先判形态，再写正文。
"""

BIG_DESC_SKILL = CLEAN_SKILL.replace(
    'description: "用户要「做演示」时加载。演示方法论。"',
    'description: "' + ("演示" * 600) + '"',
)

BACKLINK_REF = """# 备注

回到 [主文](../SKILL.md) 看流程。
"""

CLEAN_COMMAND = """---
description: 做组件设计的手动入口
argument-hint: <要做的组件>
allowed-tools: Read
---

# 组件设计

开工先用 TodoWrite 建阶段清单。
"""

BAD_COMMAND = CLEAN_COMMAND.replace("allowed-tools: Read", "allowed-tools: Read\ndisable-model-invocation: true")

CLEAN_AGENT = """---
name: demo-agent
description: "演示代理。当需要做演示时使用。"
model: inherit
tools: Read
---

你是演示代理。

## 职责

做演示。
"""


def write(path, text):
    """写一个 fixture 文件，父目录不存在就建。"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)
    return path


class CheckEntryTest(unittest.TestCase):
    """总入口：类型判定、输出契约、范围口径。"""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = os.path.realpath(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def run_check(self, *targets):
        """跑 check.run，返回逐目标结果。"""
        results, errors, warnings = check.run(list(targets))
        self.assertEqual(errors, sum(len(r["errors"]) for r in results))
        self.assertEqual(warnings, sum(len(r["warnings"]) for r in results))
        return results

    def test_clean_skill_passes(self):
        skill = write(os.path.join(self.root, "skills", "demo", "SKILL.md"), CLEAN_SKILL)
        results = self.run_check(skill)
        self.assertEqual([(r["type"], r["errors"]) for r in results], [("skill", [])])

    def test_big_description_errors(self):
        skill = write(os.path.join(self.root, "skills", "demo", "SKILL.md"), BIG_DESC_SKILL)
        results = self.run_check(skill)
        self.assertTrue(any("官方硬限" in m for m in results[0]["errors"]), results[0]["errors"])

    def test_reference_backlink_errors(self):
        skill = write(os.path.join(self.root, "skills", "demo", "SKILL.md"), CLEAN_SKILL)
        write(os.path.join(self.root, "skills", "demo", "references", "note.md"), BACKLINK_REF)
        results = self.run_check(skill)
        self.assertTrue(any("回指自身 SKILL.md" in m for m in results[0]["errors"]), results[0]["errors"])

    def test_reference_hit_names_the_file(self):
        skill = write(os.path.join(self.root, "skills", "demo", "SKILL.md"), CLEAN_SKILL)
        write(os.path.join(self.root, "skills", "demo", "references", "note.md"), BACKLINK_REF)
        results = self.run_check(skill)
        errors = results[0]["errors"]
        self.assertTrue(any("note.md" in m and "回指自身 SKILL.md" in m for m in errors), errors)

    def test_project_skill_does_not_inherit_sibling_hits(self):
        """项目级 skill：同项目另一个 skill 的 reference 有问题，目标本身必须零命中。"""
        target = write(os.path.join(self.root, ".claude", "skills", "demo", "SKILL.md"), CLEAN_SKILL)
        write(os.path.join(self.root, ".claude", "skills", "other", "SKILL.md"), CLEAN_SKILL)
        write(os.path.join(self.root, ".claude", "skills", "other", "references", "note.md"), BACKLINK_REF)
        results = self.run_check(target)
        self.assertEqual(results[0]["errors"], [])
        self.assertEqual(results[0]["warnings"], [])

    def test_command_facts_are_checked(self):
        bad = write(os.path.join(self.root, "commands", "bad.md"), BAD_COMMAND)
        good = write(os.path.join(self.root, "commands", "good.md"), CLEAN_COMMAND)
        results = self.run_check(bad, good)
        self.assertTrue(any("disable-model-invocation" in m for m in results[0]["errors"]), results[0]["errors"])
        self.assertEqual(results[1]["errors"], [])

    def test_agent_facts_are_checked(self):
        missing_name = write(
            os.path.join(self.root, "agents", "demo-agent.md"),
            CLEAN_AGENT.replace("name: demo-agent\n", ""),
        )
        clean = write(os.path.join(self.root, "agents2", "demo-agent.md"), CLEAN_AGENT)
        results = self.run_check(missing_name, clean)
        self.assertTrue(any("缺少 name" in m for m in results[0]["errors"]), results[0]["errors"])
        self.assertEqual(results[1]["errors"], [])

    def test_tree_collects_three_kinds(self):
        write(os.path.join(self.root, "skills", "demo", "SKILL.md"), CLEAN_SKILL)
        write(os.path.join(self.root, "commands", "plain.md"), CLEAN_COMMAND)
        write(os.path.join(self.root, "agents", "demo-agent.md"), CLEAN_AGENT)
        results = self.run_check(self.root)
        self.assertEqual(sorted(r["type"] for r in results), ["agent", "command", "skill"])

    def test_tree_skips_tests_and_nested_plugins(self):
        write(os.path.join(self.root, "skills", "demo", "SKILL.md"), CLEAN_SKILL)
        write(os.path.join(self.root, "tests", "fixtures", "probe", "commands", "bad.md"), BAD_COMMAND)
        write(
            os.path.join(self.root, "nested", ".claude-plugin", "plugin.json"),
            '{"name":"nested","version":"1","description":"x"}',
        )
        write(os.path.join(self.root, "nested", "agents", "nested-agent.md"), CLEAN_AGENT)
        results = self.run_check(self.root)
        self.assertEqual([(r["type"], os.path.basename(r["path"])) for r in results], [("skill", "SKILL.md")])

    def test_module_crash_is_isolated(self):
        """单个机检模块崩溃折成该目标的 ERROR，其余模块与目标照常跑。"""
        skill = write(os.path.join(self.root, "skills", "demo", "SKILL.md"), CLEAN_SKILL)
        mods = {
            "xref": types.SimpleNamespace(
                check_reference_backlinks=lambda *args: ([], []),
                check_reference_economy=lambda *args: (_ for _ in ()).throw(RuntimeError("boom")),
            ),
            "vocab": types.SimpleNamespace(check_skill=lambda *args: ([], ["vocab-ran"])),
            "dup": types.SimpleNamespace(check_skill=lambda *args: ([], [])),
            "command": types.SimpleNamespace(check_command=lambda *args: ([], [])),
            "agent": types.SimpleNamespace(check_agent=lambda *args: ([], [])),
        }
        original = check.load_modules
        check.load_modules = lambda: mods
        try:
            results, errors, _warnings = check.run([skill])
        finally:
            check.load_modules = original
        self.assertEqual(len(results), 1)
        self.assertTrue(any("机检模块崩溃" in message and "boom" in message for message in results[0]["errors"]))
        self.assertTrue(any("vocab-ran" in warning for warning in results[0]["warnings"]))
        self.assertEqual(errors, 1)

    def test_json_output_and_exit_codes(self):
        good = write(os.path.join(self.root, "skills", "demo", "SKILL.md"), CLEAN_SKILL)
        bad = write(os.path.join(self.root, "skills", "big", "SKILL.md"), BIG_DESC_SKILL)
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = check.main([good, "--json"])
        payload = json.loads(buffer.getvalue())
        self.assertEqual(code, 0)
        self.assertEqual(payload["error_count"], 0)
        self.assertEqual(payload["targets"][0]["type"], "skill")
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = check.main([bad, "--json"])
        self.assertEqual(code, 1)
        self.assertGreaterEqual(json.loads(buffer.getvalue())["error_count"], 1)
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = check.main([])
        self.assertEqual(code, 1)
        self.assertIn("未找到目标", buffer.getvalue())


if __name__ == "__main__":
    unittest.main()
