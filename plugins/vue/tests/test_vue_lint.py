"""vue lint 规则回归测试（pytest）。

运行：`python3 -m pytest plugins/vue/tests/test_lint_rules.py -q`
每个测试锁一条误报边界或作用域；规则 ID/实现见 `hooks/scripts/lint.py` 与 `docs/references/lint-rules.md`。
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "hooks" / "scripts" / "lint.py"
spec = importlib.util.spec_from_file_location("vue_lint", SCRIPT)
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
    """锁：规则 ID 全局唯一且带 `vue-` 前缀。"""
    ids = [rule.id for rule in lint.RULES]
    assert len(ids) == len(set(ids))
    assert all(rule_id.startswith("vue-") for rule_id in ids)
    assert lint.rule_id_of("V02") == "vue-hardcoded-color"


def test_v01_detects_id_number_but_ignores_comments_and_strings(tmp_path: Path) -> None:
    """锁：V01 只拦代码里的 Number(id)/parseInt(id)，注释与字符串示例不误报。"""
    content = """// 示例：Number(row.id) 不应误报
const label = 'Number(caseId)'
const id = Number(row.id)
const ok = Number(width)
"""
    hits = run(tmp_path, "src/a.ts", content)
    assert [h.code for h in hits] == ["V01"]
    assert hits[0].line == 3


def test_v02_detects_hardcoded_color_and_ignores_token_lines(tmp_path: Path) -> None:
    """锁：V02 拦硬编码 hex；token 定义行（--color-x: #fff）与 var(--x) 兜底合法。"""
    content = """:root {
  --color-primary: #1677ff;
}
.card {
  color: #1677ff;
  background: var(--color-bg, #ffffff);
}
"""
    hits = run(tmp_path, "src/a.css", content)
    assert [h.line for h in hits] == [5]


def test_v02_excludes_styles_directory(tmp_path: Path) -> None:
    """锁：styles/ 全局样式层豁免（token 定义/全局层不在组件规则范围）。"""
    assert run(tmp_path, "src/styles/a.css", ".x { color: #1677ff; }\n") == []


def test_v02_skips_vue_script_section(tmp_path: Path) -> None:
    """锁：.vue 的 <script> 段跳过（色板常量/工具函数不是样式行）。"""
    content = """<template><div /></template>
<script setup lang="ts">
const COLOR = '#1677ff'
</script>
<style scoped>
.x { color: #1677ff; }
</style>
"""
    hits = run(tmp_path, "src/App.vue", content)
    assert [h.line for h in hits] == [6]


def test_hook_zcode_additional_context_exit_0(tmp_path: Path, monkeypatch, capsys) -> None:
    """锁：ZCode 侧无 exit 2 语义 → additionalContext 注入 + exit 0，且带唯一规则 ID。"""
    path = tmp_path / "src/a.css"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(".x { color: #1677ff; }\n", encoding="utf-8")
    monkeypatch.setattr("sys.stdin", __import__("io").StringIO('{"tool_input": {"file_path": "' + str(path) + '"}}'))
    monkeypatch.setenv("ZCODE_PLUGIN_ID", "zcode-test")
    assert lint.run_hook() == 0
    out = capsys.readouterr().out
    assert "必须修复" in out and "[vue-hardcoded-color]" in out


# ---- 借鉴加固回归：生成物排除 / FAILURE_MODE / Stop 收尾复查 ----


def test_skip_suffixes_excluded(tmp_path: Path) -> None:
    """锁：同内容普通名命中、.min.css 生成物不命中（SKIP_SUFFIXES 早退）。"""
    assert run(tmp_path, "a.css", ".x { color: #1677ff; }\n")
    assert run(tmp_path, "a.min.css", ".x { color: #1677ff; }\n") == []


def test_infra_fail_open_silent(monkeypatch) -> None:
    """锁：引擎基础设施异常 open（默认）静默放行。"""
    monkeypatch.setenv("VUE_LINT_FAILURE_MODE", "open")
    monkeypatch.delenv("ZCODE_PLUGIN_ID", raising=False)
    monkeypatch.delenv("ZCODE_PLUGIN_ROOT", raising=False)
    assert lint.infra_fail_exit("vue") == 0


def test_infra_fail_strict_blocks_claude(monkeypatch, capsys) -> None:
    """锁：strict 模式 Claude Code 侧 exit 2 + 明确原因。"""
    monkeypatch.setenv("VUE_LINT_FAILURE_MODE", "strict")
    monkeypatch.delenv("ZCODE_PLUGIN_ID", raising=False)
    monkeypatch.delenv("ZCODE_PLUGIN_ROOT", raising=False)
    assert lint.infra_fail_exit("vue") == 2
    assert "strict" in capsys.readouterr().err


def test_infra_fail_strict_zcode_context(monkeypatch, capsys) -> None:
    """锁：strict 模式 ZCode 侧降级 additionalContext + exit 0。"""
    monkeypatch.setenv("VUE_LINT_FAILURE_MODE", "strict")
    monkeypatch.setenv("ZCODE_PLUGIN_ID", "zcode-test")
    assert lint.infra_fail_exit("vue") == 0
    assert "additionalContext" in capsys.readouterr().out


def _load_stop_review():
    import importlib.util

    script = Path(__file__).resolve().parents[1] / "hooks" / "scripts" / "vue-stop-review.py"
    spec = importlib.util.spec_from_file_location("vue_stop_review", script)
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
    doc = _json.loads((tmp_path / ".claude" / "hook-status" / "vue-stop-review.json").read_text(encoding="utf-8"))
    assert doc["outcome"] == "skipped-loop-guard"


def test_stop_review_blocks_red_lines(tmp_path: Path, monkeypatch, capsys) -> None:
    """锁：未提交改动有 B 红线 → decision block + 状态 blocked。"""
    import io
    import json as _json
    import subprocess

    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    (tmp_path / "a.css").write_text(".x { color: #1677ff; }\n", encoding="utf-8")
    sr = _load_stop_review()
    monkeypatch.setattr("sys.stdin", io.StringIO(_json.dumps({"stop_hook_active": False, "cwd": str(tmp_path)})))
    assert sr.main() == 0
    out = capsys.readouterr().out
    assert '"decision": "block"' in out and "收尾复查" in out
    doc = _json.loads((tmp_path / ".claude" / "hook-status" / "vue-stop-review.json").read_text(encoding="utf-8"))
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
    doc = _json.loads((tmp_path / ".claude" / "hook-status" / "vue-stop-review.json").read_text(encoding="utf-8"))
    assert doc["outcome"] == "clean"
