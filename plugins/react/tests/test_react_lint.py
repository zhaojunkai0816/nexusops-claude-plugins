"""react lint 规则回归测试（pytest）。

运行：`python3 -m pytest plugins/react/tests/test_lint_rules.py -q`
每个测试锁一条误报边界 / 作用域 / 档位；规则 ID 与实现见 `hooks/scripts/lint.py` 与 `docs/references/lint-rules.md`。
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "hooks" / "scripts" / "lint.py"
spec = importlib.util.spec_from_file_location("react_lint", SCRIPT)
assert spec and spec.loader
lint = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = lint
spec.loader.exec_module(lint)


def run(tmp_path: Path, rel: str, content: str) -> list[lint.Hit]:
    """在临时项目落文件并跑全部适用规则。"""
    path = tmp_path / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return lint.run_file(path)


def test_rule_registry_ids_are_unique_and_prefixed() -> None:
    """锁：规则 ID 全局唯一且带 `react-` 前缀。"""
    ids = [rule.id for rule in lint.RULES]
    assert len(ids) == len(set(ids))
    assert all(rule_id.startswith("react-") for rule_id in ids)
    assert lint.rule_id_of("R07") == "react-scoped-css-prefix"


def test_r01_native_scale_but_not_semantic_token(tmp_path: Path) -> None:
    """锁：R01 拦原生色阶/任意值色，语义 token 类不误报。"""
    hits = run(tmp_path, "src/a.tsx", 'const a = <div className="bg-blue-500" />\nconst b = <div className="bg-primary" />\n')
    assert [h.line for h in hits] == [1]
    assert hits[0].sev == "B"


def test_r02_css_color_ignores_token_definition(tmp_path: Path) -> None:
    """锁：R02 拦 CSS 硬编码色，token 定义行与 var() 兜底合法。"""
    content = ":root {\n  --color-primary: #1677ff;\n}\n.x { color: #1677ff; }\n.y { color: var(--color-fg, #fff); }\n"
    hits = [h for h in run(tmp_path, "src/a.css", content) if h.code == "R02"]
    assert [h.line for h in hits] == [4]


def test_r03_inline_style_color(tmp_path: Path) -> None:
    """锁：R03 拦内联 style 硬编码色，token 变量不误报。"""
    content = "const a = <div style={{ color: '#1677ff' }} />\nconst b = <div style={{ color: 'var(--color-fg)' }} />\n"
    hits = run(tmp_path, "src/a.tsx", content)
    assert [h.line for h in hits] == [1]


def test_r04_antd_static_method(tmp_path: Path) -> None:
    """锁：R04 同时拦 antd 直导 message/notification 与大写 Modal 静态调用。"""
    content = 'import { message } from "antd"\nModal.confirm({})\nmodal.confirm({})\n'
    hits = run(tmp_path, "src/a.tsx", content)
    assert [h.line for h in hits] == [1, 2]


def test_r05_snowflake_number_ignores_non_id(tmp_path: Path) -> None:
    """锁：R05 只拦 id 变量的 Number/parseInt，Number(width) 不误报。"""
    content = "const id = Number(row.id)\nconst w = Number(width)\n"
    hits = run(tmp_path, "src/a.ts", content)
    assert [h.line for h in hits] == [1]


def test_r06_reference_alias(tmp_path: Path) -> None:
    """锁：R06 拦 @reference "@/..." 别名。"""
    hits = [h for h in run(tmp_path, "src/a.css", '@reference "@/styles/tokens.css";\n') if h.code == "R06"]
    assert [h.line for h in hits] == [1]


def test_r07_fail_closed_without_config(tmp_path: Path) -> None:
    """锁：R07 fail-closed——没有 .claude/react.yaml 时直接报 B 提示补配置，不静默跳过。"""
    hits = run(tmp_path, "src/a.css", ".foo { color: red; }\n")
    assert [h.code for h in hits] == ["R07"]
    assert "css_prefix" in hits[0].msg


def test_r07_prefix_enforcement(tmp_path: Path) -> None:
    """锁：R07 配置前缀后拦无前缀类名，豁免 `<prefix>-` 与 `.ant-`。"""
    pytest.importorskip("yaml")
    (tmp_path / ".claude").mkdir()
    (tmp_path / ".claude" / "react.yaml").write_text("css_prefix: nexusops\n", encoding="utf-8")
    hits = run(tmp_path, "src/a.css", ".foo {}\n.nexusops-card {}\n.ant-btn {}\n")
    assert [h.line for h in hits] == [1]


def test_r08_px_is_warning_and_skips_1px_0px(tmp_path: Path) -> None:
    """锁：R08 是 W 提醒；1px/0px 惯例值不报。"""
    content = ".x { padding: 12px; margin: 0px; border: 1px solid red; }\n"
    hits = [h for h in run(tmp_path, "src/a.css", content) if h.code == "R08"]
    assert len(hits) == 1 and hits[0].sev == "W"


def test_hook_zcode_additional_context_exit_0(tmp_path: Path, monkeypatch, capsys) -> None:
    """锁：ZCode 侧 additionalContext + exit 0，带唯一规则 ID。"""
    path = tmp_path / "src/a.tsx"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('const a = <div className="bg-blue-500" />\n', encoding="utf-8")
    monkeypatch.setattr("sys.stdin", __import__("io").StringIO('{"tool_input": {"file_path": "' + str(path) + '"}}'))
    monkeypatch.setenv("ZCODE_PLUGIN_ID", "zcode-test")
    assert lint.run_hook() == 0
    out = capsys.readouterr().out
    assert "必须修复" in out and "[react-tailwind-native-color]" in out


# ---- 借鉴加固回归：生成物排除 / FAILURE_MODE / Stop 收尾复查 ----


def test_skip_suffixes_excluded(tmp_path: Path) -> None:
    """锁：同内容普通名命中、.min.css 生成物不命中（SKIP_SUFFIXES 早退）。"""
    assert run(tmp_path, "a.css", ".x { color: #1677ff; }\n")
    assert run(tmp_path, "a.min.css", ".x { color: #1677ff; }\n") == []


def test_infra_fail_open_silent(monkeypatch) -> None:
    """锁：引擎基础设施异常 open（默认）静默放行。"""
    monkeypatch.setenv("REACT_LINT_FAILURE_MODE", "open")
    monkeypatch.delenv("ZCODE_PLUGIN_ID", raising=False)
    monkeypatch.delenv("ZCODE_PLUGIN_ROOT", raising=False)
    assert lint.infra_fail_exit("react") == 0


def test_infra_fail_strict_blocks_claude(monkeypatch, capsys) -> None:
    """锁：strict 模式 Claude Code 侧 exit 2 + 明确原因。"""
    monkeypatch.setenv("REACT_LINT_FAILURE_MODE", "strict")
    monkeypatch.delenv("ZCODE_PLUGIN_ID", raising=False)
    monkeypatch.delenv("ZCODE_PLUGIN_ROOT", raising=False)
    assert lint.infra_fail_exit("react") == 2
    assert "strict" in capsys.readouterr().err


def test_infra_fail_strict_zcode_context(monkeypatch, capsys) -> None:
    """锁：strict 模式 ZCode 侧降级 additionalContext + exit 0。"""
    monkeypatch.setenv("REACT_LINT_FAILURE_MODE", "strict")
    monkeypatch.setenv("ZCODE_PLUGIN_ID", "zcode-test")
    assert lint.infra_fail_exit("react") == 0
    assert "additionalContext" in capsys.readouterr().out


def _load_stop_review():
    import importlib.util

    script = Path(__file__).resolve().parents[1] / "hooks" / "scripts" / "react-stop-review.py"
    spec = importlib.util.spec_from_file_location("react_stop_review", script)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_stop_review_loop_guard_skips(tmp_path: Path, monkeypatch, capsys) -> None:
    """锁：stop_hook_active=true 只记状态不再拦（防循环）。"""
    import io
    import json as _json

    sr = _load_stop_review()
    monkeypatch.setattr("sys.stdin", io.StringIO(_json.dumps({"stop_hook_active": True, "cwd": str(tmp_path)})))
    assert sr.main() == 0
    assert capsys.readouterr().out == ""
    doc = _json.loads((tmp_path / ".claude" / "hook-status" / "react-stop-review.json").read_text(encoding="utf-8"))
    assert doc["outcome"] == "skipped-loop-guard"


def test_stop_review_blocks_red_lines(tmp_path: Path, monkeypatch, capsys) -> None:
    """锁：未提交改动有 B 红线 → decision block + 状态 blocked。"""
    import io
    import json as _json
    import subprocess

    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    (tmp_path / "a.tsx").write_text('const a = <div className="bg-blue-500" />\n', encoding="utf-8")
    sr = _load_stop_review()
    monkeypatch.setattr("sys.stdin", io.StringIO(_json.dumps({"stop_hook_active": False, "cwd": str(tmp_path)})))
    assert sr.main() == 0
    out = capsys.readouterr().out
    assert '"decision": "block"' in out and "收尾复查" in out
    doc = _json.loads((tmp_path / ".claude" / "hook-status" / "react-stop-review.json").read_text(encoding="utf-8"))
    assert doc["outcome"] == "blocked" and doc["red"] >= 1


def test_stop_review_silent_when_clean(tmp_path: Path, monkeypatch, capsys) -> None:
    """锁：工作区干净 → 静默 + 状态 clean。"""
    import io
    import json as _json
    import subprocess

    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    sr = _load_stop_review()
    monkeypatch.setattr("sys.stdin", io.StringIO(_json.dumps({"cwd": str(tmp_path)})))
    assert sr.main() == 0
    assert capsys.readouterr().out == ""
    doc = _json.loads((tmp_path / ".claude" / "hook-status" / "react-stop-review.json").read_text(encoding="utf-8"))
    assert doc["outcome"] == "clean"
