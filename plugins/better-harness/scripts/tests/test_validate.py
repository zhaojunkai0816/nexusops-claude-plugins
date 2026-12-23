"""validate.py 的回归测试。

覆盖：围栏代码块与行内代码示例不参与本地引用检查，正文里的资源路径、Markdown 链接与
引用式链接仍然受检，以及路径越界与缺失文件的报错。

跑法：python3 -m unittest discover -s plugins/better-harness/scripts/tests -p 'test_*.py'
"""

import os
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

import validate  # noqa: E402

FENCED_EXAMPLE = """# 示例

改前结构：

```text
skills/config-check/SKILL.md
skills/config-check/references/fields.md     # 关键判断和字段表混在一起
```

改后结构：

```text
  ## 流程       # 按需读取 references/fields.md 做字段核对
skills/config-check/references/fields.md
```
"""

SKILL_OK = """# 演示

需要完整字段表时读 `references/fields.md`。
"""


def write(path, text):
    """写一个 fixture 文件，父目录不存在就建。"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)
    return path


class LocalTargetsTest(unittest.TestCase):
    """路径提取：只收有引用语义的位置，代码块与行内代码是示例。"""

    def test_fenced_block_examples_are_ignored(self):
        self.assertEqual(list(validate._local_targets(FENCED_EXAMPLE)), [])

    def test_tilde_fence_examples_are_ignored(self):
        markdown = "~~~text\nreferences/fields.md\n[x](references/missing.md)\n~~~\n"
        self.assertEqual(list(validate._local_targets(markdown)), [])

    def test_prose_backtick_resource_is_kept(self):
        targets = list(validate._local_targets("需要字段表时读 `references/fields.md`。"))
        self.assertEqual(targets, ["references/fields.md"])

    def test_prose_bare_resource_is_kept(self):
        targets = list(validate._local_targets("做字段核对时读 references/fields.md 表。"))
        self.assertEqual(targets, ["references/fields.md"])

    def test_inline_link_is_kept(self):
        targets = list(validate._local_targets("详见 [字段表](references/fields.md)。"))
        self.assertEqual(targets, ["references/fields.md"])

    def test_reference_link_definition_is_kept(self):
        targets = list(validate._local_targets("详见[字段表][fields]。\n\n[fields]: references/fields.md\n"))
        self.assertEqual(targets, ["references/fields.md"])

    def test_link_inside_inline_code_is_ignored(self):
        markdown = "反例写法 `[字段表](references/missing.md)` 会失效。"
        self.assertEqual(list(validate._local_targets(markdown)), [])


class ValidatePluginTest(unittest.TestCase):
    """整插件校验：合法示例不误报，真实缺失与越界照报。"""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = os.path.realpath(self.tmp.name)
        self.plugin = os.path.join(self.root, "plugins", "demo")

    def tearDown(self):
        self.tmp.cleanup()

    def check(self):
        """跑整插件校验，返回错误列表。"""
        return validate.validate(Path(self.plugin))

    def test_clean_plugin_with_fenced_examples_passes(self):
        write(os.path.join(self.plugin, "skills", "demo", "SKILL.md"), SKILL_OK)
        write(os.path.join(self.plugin, "skills", "demo", "references", "fields.md"), "# 字段\n")
        write(os.path.join(self.plugin, "skills", "demo", "references", "examples.md"), FENCED_EXAMPLE)
        self.assertEqual(self.check(), [])

    def test_missing_prose_resource_is_reported(self):
        write(os.path.join(self.plugin, "skills", "demo", "SKILL.md"), SKILL_OK)
        errors = self.check()
        self.assertTrue(
            any("本地引用不存在" in message and "references/fields.md" in message for message in errors), errors
        )

    def test_missing_markdown_link_is_reported(self):
        write(
            os.path.join(self.plugin, "skills", "demo", "SKILL.md"),
            SKILL_OK.replace("`references/fields.md`", "[字段表](references/fields.md)"),
        )
        errors = self.check()
        self.assertTrue(any("本地引用不存在" in message for message in errors), errors)

    def test_out_of_root_link_is_reported(self):
        write(
            os.path.join(self.plugin, "skills", "demo", "SKILL.md"),
            SKILL_OK.replace("`references/fields.md`", "[外部](../../../../outside.md)"),
        )
        write(os.path.join(self.root, "outside.md"), "# 外部\n")
        errors = self.check()
        self.assertTrue(any("超出插件根目录" in message for message in errors), errors)


if __name__ == "__main__":
    unittest.main()
