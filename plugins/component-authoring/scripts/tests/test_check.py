"""check.py 与机检脚本的回归测试。

每个检查项至少一个反例加一个正例。重点覆盖三件事：项目级 skill 的范围隔离
（同项目其他 skill 的命中不带入目标）、新加的三个提醒项、总入口的类型判定与输出契约。

跑法：python3 -m unittest discover -s plugins/component-authoring/scripts/tests -p 'test_*.py'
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

DASH_SKILL = CLEAN_SKILL.replace("先判形态，再写正文。", "先判形态——再写正文。")

ZERO_SKILL = CLEAN_SKILL.replace("先判形态，再写正文。", "## 0、前置\n\n先判形态，再写正文。")

ERROR_NOTE = "# 备注\n\n## 0、前置\n\n只放条件性细节。\n"

ARROW_COMMAND = """---
description: 从零设计并编写一个组件的手动入口：澄清 → 派执行者编写 → 复验
argument-hint: <要做的组件>
allowed-tools: Read
---

# 组件设计

开工先用 TodoWrite 建阶段清单。
"""

PLAIN_COMMAND = ARROW_COMMAND.replace("：澄清 → 派执行者编写 → 复验", "，适用于新建组件")

BARE_AGENT = """---
name: demo-agent
description: "演示代理。当需要做演示时使用。"
model: inherit
tools: Read
---

你是演示代理。

## 职责

做演示。

## 流程

1. 跑机检：skill 跑 prose-style-check。
2. 返回。

## 输出

返回结论。

## 边界

不改文件。
"""

WIRED_AGENT = BARE_AGENT.replace(
    "1. 跑机检：skill 跑 prose-style-check。", "1. 跑 check.py，写明用 Glob 定位脚本。"
).replace("## 输出", "## 质量标准\n\n每条发现有行号。\n\n## 输出")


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
        self.assertEqual([(r["type"], r["errors"], r["warnings"]) for r in results], [("skill", [], [])])

    def test_dash_weld_in_skill_is_allowed(self):
        skill = write(os.path.join(self.root, "skills", "demo", "SKILL.md"), DASH_SKILL)
        results = self.run_check(skill)
        self.assertEqual(len(results), 1)
        self.assertFalse(any("破折号" in m for m in results[0]["errors"]), results[0]["errors"])

    def test_reference_of_target_skill_is_checked(self):
        skill = write(os.path.join(self.root, "skills", "demo", "SKILL.md"), CLEAN_SKILL)
        write(os.path.join(self.root, "skills", "demo", "references", "note.md"), ERROR_NOTE)
        results = self.run_check(skill)
        self.assertTrue(any("标题序号" in m for m in results[0]["errors"]), results[0]["errors"])

    def test_reference_hit_names_the_file(self):
        skill = write(os.path.join(self.root, "skills", "demo", "SKILL.md"), CLEAN_SKILL)
        write(os.path.join(self.root, "skills", "demo", "references", "note.md"), ERROR_NOTE)
        results = self.run_check(skill)
        self.assertTrue(any("note.md" in m and "标题序号" in m for m in results[0]["errors"]), results[0]["errors"])

    def test_nested_reference_of_target_skill_is_checked(self):
        skill = write(os.path.join(self.root, "skills", "demo", "SKILL.md"), CLEAN_SKILL)
        write(os.path.join(self.root, "skills", "demo", "references", "sub", "note.md"), ERROR_NOTE)
        results = self.run_check(skill)
        self.assertTrue(any("标题序号" in m for m in results[0]["errors"]), results[0]["errors"])

    def test_dash_is_not_checked(self):
        text = CLEAN_SKILL.replace("先判形态，再写正文。", '先判形态，再跑 `echo "a——b"`。')
        skill = write(os.path.join(self.root, "skills", "demo", "SKILL.md"), text)
        results = self.run_check(skill)
        self.assertFalse(any("破折号" in m for m in results[0]["errors"]), results[0]["errors"])

    def test_zero_numbering_error_reports_real_file_line(self):
        text = CLEAN_SKILL.replace("先判形态，再写正文。", "第一行。\n\n## 0、前置。\n")
        write(os.path.join(self.root, "skills", "demo", "SKILL.md"), text)
        results = self.run_check(os.path.join(self.root, "skills", "demo", "SKILL.md"))
        line = next(n for n, row in enumerate(text.splitlines(), 1) if "0、" in row)
        self.assertTrue(any(f"第 {line} 行" in m for m in results[0]["errors"]), results[0]["errors"])

    def test_readonly_agent_with_agent_free_whitelist_is_not_flagged(self):
        agent = write(
            os.path.join(self.root, "agents", "demo-agent.md"),
            BARE_AGENT.replace("tools: Read\n", "tools: Read, Grep\ndisallowedTools: Edit, Write\n").replace(
                "不改文件。", "不修改任何文件。"
            ),
        )
        results = self.run_check(agent)
        self.assertFalse(any("未禁 Agent" in m for m in results[0]["warnings"]), results[0]["warnings"])

    def test_project_skill_does_not_inherit_sibling_hits(self):
        """项目级 skill：同项目另一个 skill 的 reference 有问题，目标本身必须零命中。"""
        target = write(os.path.join(self.root, ".claude", "skills", "demo", "SKILL.md"), CLEAN_SKILL)
        write(os.path.join(self.root, ".claude", "skills", "other", "SKILL.md"), CLEAN_SKILL)
        write(os.path.join(self.root, ".claude", "skills", "other", "references", "note.md"), ERROR_NOTE)
        results = self.run_check(target)
        self.assertEqual(results[0]["errors"], [])
        self.assertEqual(results[0]["warnings"], [])

    def test_prose_script_scopes_project_skill_to_own_references(self):
        """prose-style-check 直接跑项目级 skill 时，不再把 <项目>/.claude 当插件根扫全部 skill。"""
        target = write(os.path.join(self.root, ".claude", "skills", "demo", "SKILL.md"), CLEAN_SKILL)
        write(os.path.join(self.root, ".claude", "skills", "other", "SKILL.md"), CLEAN_SKILL)
        write(os.path.join(self.root, ".claude", "skills", "other", "references", "note.md"), ERROR_NOTE)
        prose = check.load_modules()["prose-style"]
        argv = sys.argv
        sys.argv = ["prose-style-check.py", target]
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                code = prose.main()
        finally:
            sys.argv = argv
        self.assertEqual(code, 0)

    def test_command_description_arrow_chain_warns(self):
        bad = write(os.path.join(self.root, "commands", "design.md"), ARROW_COMMAND)
        good = write(os.path.join(self.root, "commands", "plain.md"), PLAIN_COMMAND)
        results = self.run_check(bad, good)
        self.assertTrue(any("流程总结" in m for m in results[0]["warnings"]), results[0]["warnings"])
        self.assertFalse(any("流程总结" in m for m in results[1]["warnings"]), results[1]["warnings"])

    def test_agent_without_script_path_warns(self):
        bad = write(os.path.join(self.root, "agents", "demo-agent.md"), BARE_AGENT)
        good = write(os.path.join(self.root, "wired", "agents", "demo-agent.md"), WIRED_AGENT)
        results = self.run_check(bad, good)
        joined = "\n".join(results[0]["warnings"])
        self.assertIn("机检脚本名", joined)
        self.assertFalse(any("机检脚本名" in m for m in results[1]["warnings"]), results[1]["warnings"])

    def test_tree_collects_three_kinds(self):
        write(os.path.join(self.root, "skills", "demo", "SKILL.md"), CLEAN_SKILL)
        write(os.path.join(self.root, "skills", "demo", "references", "note.md"), "# 备注\n\n只放条件性细节。\n")
        write(os.path.join(self.root, "commands", "plain.md"), PLAIN_COMMAND)
        write(os.path.join(self.root, "agents", "demo-agent.md"), WIRED_AGENT)
        results = self.run_check(self.root)
        self.assertEqual(sorted(r["type"] for r in results), ["agent", "command", "skill"])

    def test_module_crash_is_isolated(self):
        """单个机检模块崩溃折成该目标的 ERROR，其余模块与目标照常跑。"""
        skill = write(os.path.join(self.root, "skills", "demo", "SKILL.md"), CLEAN_SKILL)
        mods = {
            "prose-style": types.SimpleNamespace(check_file=lambda *args: (_ for _ in ()).throw(RuntimeError("boom"))),
            "xref": types.SimpleNamespace(
                check_reference_backlinks=lambda *args: ([], []),
                check_reference_economy=lambda *args: ([], []),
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
        bad = write(os.path.join(self.root, "skills", "dash", "SKILL.md"), ZERO_SKILL)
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
