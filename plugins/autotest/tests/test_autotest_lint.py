"""autotest lint 规则回归测试（pytest）。

运行：`python3 -m pytest plugins/autotest/tests/test_lint_rules.py -q`

每个测试锁一条历史回归点（作用域 / 档位 / 误报边界）。规则 ID 与实现位置：
`hooks/scripts/lint.py` 的 `RULES` 注册表 + 各 `rule_*` 函数；全局登记见 `docs/references/lint-rules.md`。
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "hooks" / "scripts" / "lint.py"
spec = importlib.util.spec_from_file_location("autotest_lint", SCRIPT)
assert spec and spec.loader
lint = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = lint  # dataclass 需要模块已注册（否则 cls.__module__ 查不到）
spec.loader.exec_module(lint)


def run(tmp_path: Path, rel: str, content: str) -> list[lint.Hit]:
    """在临时项目里落一个文件并跑全部适用规则（路径片段决定作用域）。"""
    path = tmp_path / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return lint.run_file(path)


def codes(hits: list[lint.Hit]) -> list[str]:
    """取短码列表，断言命中规则集合用。"""
    return [h.code for h in hits]


def test_rule_registry_ids_are_unique_and_prefixed() -> None:
    """锁：规则 ID 全局唯一且带 `pytest-` 前缀，短码不重复（输出与检索的契约）。"""
    ids = [rule.id for rule in lint.RULES]
    short_codes = [rule.code for rule in lint.RULES]
    assert len(ids) == len(set(ids)), f"规则 ID 重复：{ids}"
    assert len(short_codes) == len(set(short_codes)), f"短码重复：{short_codes}"
    assert all(rule_id.startswith("pytest-") for rule_id in ids)
    assert lint.rule_id_of("P13") == "pytest-raw-assert"


def test_p01_api_test_requires_title_severity_id(tmp_path: Path) -> None:
    """锁：API 测试缺 title/severity/id 三条都报（B 档全查）。"""
    hits = run(tmp_path, "tests/epic_a/feature_b/api/test_x.py", "def test_x():\n    pass\n")
    assert codes(hits) == ["P01", "P01", "P01"]


def test_p01_unit_test_only_requires_title(tmp_path: Path) -> None:
    """锁：单测只要求 title，不误报 id/severity（分层用 suite/sub_suite）。"""
    hits = run(tmp_path, "unit_tests/test_u.py", "def test_u():\n    pass\n")
    assert codes(hits) == ["P01"]
    assert "severity" not in hits[0].msg and "id" not in hits[0].msg


def test_p09_scoped_out_of_unit_tests(tmp_path: Path) -> None:
    """锁：P09 只在 tests/services 生效；单测构造假 Response(200) 合法，不误报。"""
    unit = run(tmp_path, "unit_tests/test_s.py", "def test_s():\n    assert r.status_code == 200\n")
    assert [h for h in unit if h.code == "P09"] == []
    hits = run(tmp_path, "services/s.py", "def f():\n    assert r.status_code == 200\n")
    assert [h.code for h in hits] == ["P09", "P13"]


def test_p10_hyphen_dir_on_relative_path(tmp_path: Path) -> None:
    """锁：相对路径（项目根扫描）也能命中目录连字符，且档位为 B。"""
    hits = run(tmp_path, "tests/epic-foo/test_h.py", "def test_h():\n    pass\n")
    p10 = [h for h in hits if h.code == "P10"]
    assert len(p10) == 1 and p10[0].sev == "B"


def test_p11_bare_base_model_but_not_custom_base(tmp_path: Path) -> None:
    """锁：只拦直接继承 BaseModel；继承项目自定义基类（名字不限）不误报。"""
    bare = run(tmp_path, "models/x.py", "from pydantic import BaseModel\nclass X(BaseModel):\n    pass\n")
    assert "P11" in codes(bare)
    custom = run(
        tmp_path, "models/y.py", "from models.common import JavaBaseModel\nclass Y(JavaBaseModel):\n    pass\n"
    )
    assert custom == []


def test_p13_pure_logic_exemption_and_docstring(tmp_path: Path) -> None:
    """锁：P13 只拦真 assert 语句；docstring 示例不误报，「纯逻辑自检」注释豁免。"""
    content = '''"""docstring 示例：assert 1 == 1 不应误报"""\n\
def test_x():\n\
    # 纯逻辑自检：目录长度\n\
    assert len([1]) == 1\n\
    assert resp.code == 0\n'''
    hits = [h for h in run(tmp_path, "tests/epic_a/api/test_x.py", content) if h.code == "P13"]
    assert len(hits) == 1 and hits[0].line == 5


def test_p02_p03_ignore_comments_and_docstrings(tmp_path: Path) -> None:
    """锁：标签类规则在「剥注释/字符串」后的代码上匹配，示例文字不触发。"""
    content = '''# 注释示例：allure.suite("x") / allure.epic("y")\n\
"""docstring 示例：allure.suite("z")"""\n\
def test_x():\n\
    pass\n'''
    hits = run(tmp_path, "tests/epic_a/api/test_x.py", content)
    assert "P02" not in codes(hits) and "P03" not in codes(hits)


def test_hook_claude_red_line_exit_2(tmp_path: Path, monkeypatch, capsys) -> None:
    """锁：Claude Code 侧有 B → stderr 清晰清单（必须修复 + 唯一规则 ID）+ exit 2。"""
    path = tmp_path / "tests/epic_a/api/test_x.py"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("def test_x():\n    assert 1 == 1\n", encoding="utf-8")
    monkeypatch.setattr("sys.stdin", __import__("io").StringIO('{"tool_input": {"file_path": "' + str(path) + '"}}'))
    monkeypatch.delenv("ZCODE_PLUGIN_ID", raising=False)
    monkeypatch.delenv("ZCODE_PLUGIN_ROOT", raising=False)
    assert lint.run_hook() == 2
    err = capsys.readouterr().err
    assert "必须修复" in err and "[pytest-raw-assert]" in err


def test_hook_zcode_uses_additional_context_exit_0(tmp_path: Path, monkeypatch, capsys) -> None:
    """锁：ZCode 侧（PostToolUse 无 exit 2 语义）→ additionalContext 注入 + exit 0，检查结果不丢。"""
    path = tmp_path / "tests/epic_a/api/test_x.py"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("def test_x():\n    assert 1 == 1\n", encoding="utf-8")
    monkeypatch.setattr("sys.stdin", __import__("io").StringIO('{"tool_input": {"file_path": "' + str(path) + '"}}'))
    monkeypatch.setenv("ZCODE_PLUGIN_ID", "zcode-test")
    assert lint.run_hook() == 0
    out = capsys.readouterr().out
    assert "hookSpecificOutput" in out and "必须修复" in out and "[pytest-raw-assert]" in out
