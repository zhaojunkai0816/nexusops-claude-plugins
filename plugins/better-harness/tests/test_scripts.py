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

class InventoryTests(unittest.TestCase):
    def test_discovers_skill_agent_and_hook(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "skills/demo").mkdir(parents=True)
            (root / "skills/demo/SKILL.md").write_text("---\nname: demo\n---\n", encoding="utf-8")
            (root / "agents").mkdir()
            (root / "agents/reviewer.md").write_text("agent", encoding="utf-8")
            (root / "hooks").mkdir()
            (root / "hooks/hooks.json").write_text('{"hooks":{}}', encoding="utf-8")
            result = load("inventory").inventory(root)
            self.assertEqual(result["counts"], {"skills": 1, "agents": 1, "hooks": 1, "scripts": 0})

if __name__ == "__main__":
    unittest.main()
