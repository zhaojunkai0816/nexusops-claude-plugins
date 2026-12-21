import importlib.util
from pathlib import Path
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]

def load(name):
    spec=importlib.util.spec_from_file_location(name,ROOT/"scripts"/f"{name}.py")
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

class InventoryTests(unittest.TestCase):
    def test_discovers_assets(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/"skills/demo").mkdir(parents=True)
            (root/"skills/demo/SKILL.md").write_text("---\nname: demo\ndescription: test\n---\n",encoding="utf-8")
            (root/"agents").mkdir()
            (root/"agents/reviewer.md").write_text("---\nname: reviewer\ndescription: test\n---\n",encoding="utf-8")
            (root/"hooks").mkdir()
            (root/"hooks/hooks.json").write_text('{"hooks":{}}',encoding="utf-8")
            result=load("inspect_harness").inventory(root)
            self.assertEqual(result["counts"]["skills"],1)
            self.assertEqual(result["counts"]["agents"],1)
            self.assertEqual(result["counts"]["hook_configs"],1)

class AgentTests(unittest.TestCase):
    def test_parses_frontmatter_lists(self):
        module=load("inspect_agent")
        fields,errors=module.parse_frontmatter("---\nname: reviewer\ntools:\n  - Read\nskills:\n  - better-writing\n---\n")
        self.assertEqual(fields["name"],"reviewer")
        self.assertEqual(fields["tools"],["Read"])
        self.assertEqual(fields["skills"],["better-writing"])
        self.assertEqual(errors,[])

    def test_detects_readonly_write_conflict(self):
        module=load("check_agent")
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"agent.md"
            p.write_text("---\nname: x\ndescription: x\ntools: Read, Edit\n---\nread-only reviewer",encoding="utf-8")
            self.assertTrue(any("conflicts" in x for x in module.check(p)))

class HookConfigTests(unittest.TestCase):
    def test_accepts_structural_config(self):
        module=load("validate_hooks_config")
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"hooks.json"
            p.write_text('{"hooks":{"PostToolUse":[{"matcher":"Write","hooks":[{"type":"command","command":"python check.py","timeout":10}]}]}}',encoding="utf-8")
            self.assertEqual(module.validate(p),[])

    def test_rejects_bad_timeout(self):
        module=load("validate_hooks_config")
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"hooks.json"
            p.write_text('{"hooks":{"PostToolUse":[{"hooks":[{"type":"command","command":"x","timeout":0}]}]}}',encoding="utf-8")
            self.assertTrue(any("timeout" in x for x in module.validate(p)))

if __name__=="__main__":
    unittest.main()
