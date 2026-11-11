"""java lint 规则回归测试（pytest）。

运行：`python3 -m pytest plugins/java/tests/test_lint_rules.py -q`
每个测试锁一条作用域 / 档位 / 误报边界；规则 ID 与实现见 `rules_java.py` 与 `docs/references/lint-rules.md`。
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "hooks" / "scripts" / "lint.py"
spec = importlib.util.spec_from_file_location("java_lint", SCRIPT)
assert spec and spec.loader
lint = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = lint
spec.loader.exec_module(lint)
core = lint.lint_core


def run(tmp_path: Path, rel: str, content: str, pom: str | None = None) -> list:
    """在临时项目落文件（可选 pom.xml）并跑全部适用规则。"""
    tmp_path.mkdir(parents=True, exist_ok=True)
    if pom is not None:
        (tmp_path / "pom.xml").write_text(pom, encoding="utf-8")
    path = tmp_path / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return core.run_file(path, lint.RULES)


def codes(hits: list) -> list[str]:
    """取短码列表，断言命中规则集合用。"""
    return [h.code for h in hits]


def test_rule_registry_ids_are_unique_and_prefixed() -> None:
    """锁：规则 ID 全局唯一且带 `java-` 前缀。"""
    ids = [rule.id for rule in lint.RULES]
    assert len(ids) == len(set(ids))
    assert all(rule_id.startswith("java-") for rule_id in ids)
    assert core.rule_id_of(lint.RULES, "J15") == "java-controller-doc"


def test_j01_javax_skipped_on_spring_boot2(tmp_path: Path) -> None:
    """锁：Boot 3 拦 javax；Boot 2 存量项目跳过（javax 合法，不能诱导改坏）。"""
    content = "import javax.validation.Valid;\n"
    boot3 = run(tmp_path / "b3", "src/main/java/A.java", content, "<spring-boot.version>3.2.0</spring-boot.version>")
    assert "J01" in codes(boot3)
    boot2 = run(tmp_path / "b2", "src/main/java/A.java", content, "<spring-boot.version>2.7.18</spring-boot.version>")
    assert "J01" not in codes(boot2)


def test_j02_junit4_import(tmp_path: Path) -> None:
    """锁：JUnit4 import 在 Boot 3 拦截。"""
    hits = run(tmp_path, "src/main/java/A.java", "import org.junit.Test;\n")
    assert "J02" in codes(hits)


def test_j04_j05_ignore_comments(tmp_path: Path) -> None:
    """锁：注释里的反例不误报；真实 System.out 仍拦。"""
    content = "// 反例：e.printStackTrace()\nSystem.out.println(\"x\");\n"
    hits = run(tmp_path, "src/main/java/A.java", content)
    assert "J04" not in codes(hits)
    assert "J05" in codes(hits)


def test_j09_single_line_javadoc(tmp_path: Path) -> None:
    """锁：单行 javadoc 拦；多行与空 javadoc 不误报（旧 shell 实现剥注释后失效，本测试防回归）。"""
    single = run(tmp_path / "s", "src/main/java/A.java", "/** 说明 */\nclass A {}\n")
    assert "J09" in codes(single)
    multi = run(tmp_path / "m", "src/main/java/A.java", "/**\n * 说明\n */\nclass A {}\n")
    assert "J09" not in codes(multi)
    empty = run(tmp_path / "e", "src/main/java/A.java", "/** */\nclass A {}\n")
    assert "J09" not in codes(empty)


def test_j10_trailing_comment_ignores_url_string(tmp_path: Path) -> None:
    """锁：行尾 // 拦；字符串里的 http:// 不误报。"""
    content = 'String url = "http://x";\nint x = 1; // 行尾注释\n'
    hits = run(tmp_path, "src/main/java/A.java", content)
    assert [h.line for h in hits if h.code == "J10"] == [2]


def test_j11_class_level_validated_with_config_exemption(tmp_path: Path) -> None:
    """锁：类级 @Validated 拦；@ConfigurationProperties 配置类豁免。"""
    hit = run(tmp_path / "a", "src/main/java/A.java", "@Validated\npublic class A {}\n")
    assert "J11" in codes(hit)
    exempt = run(
        tmp_path / "b",
        "src/main/java/B.java",
        "@ConfigurationProperties\n@Validated\npublic class B {}\n",
    )
    assert "J11" not in codes(exempt)


def test_j15_controller_requires_tag_and_operation(tmp_path: Path) -> None:
    """锁：Controller 缺 @Tag / 方法缺 @Operation 各报一条；@Hidden 类整体豁免。"""
    content = """@RestController
@RequestMapping("/x")
public class FooController {
    @GetMapping("/a")
    public String a() { return "x"; }
}
"""
    hits = [h for h in run(tmp_path, "src/main/java/FooController.java", content) if h.code == "J15"]
    assert [h.line for h in hits] == [1, 4]

    ok = """@RestController
@Tag(name = "演示")
@RequestMapping("/x")
public class FooController {
    @Operation(summary = "演示")
    @GetMapping("/a")
    public String a() { return "x"; }
}
"""
    assert [h for h in run(tmp_path / "ok", "src/main/java/FooController.java", ok) if h.code == "J15"] == []

    hidden = """@Hidden
@RestController
public class HiddenController {}
"""
    assert [h for h in run(tmp_path / "hidden", "src/main/java/HiddenController.java", hidden) if h.code == "J15"] == []


def test_j16_pattern_compile_is_warning(tmp_path: Path) -> None:
    """锁：J16 是 W 提醒；static final 预编译豁免。"""
    hit = run(tmp_path / "a", "src/main/java/A.java", "void f() {\n    Pattern.compile(\"x\");\n}\n")
    j16 = [h for h in hit if h.code == "J16"]
    assert len(j16) == 1 and j16[0].sev == "W"
    ok = run(
        tmp_path / "b",
        "src/main/java/B.java",
        "class B {\n    private static final Pattern P = Pattern.compile(\"x\");\n}\n",
    )
    assert [h for h in ok if h.code == "J16"] == []


def test_j18_loop_concat_warning(tmp_path: Path) -> None:
    """锁：循环内字符串拼接提醒（W，启发式）。"""
    content = """void f() {
    String s = "";
    for (int i = 0; i < 3; i++) {
        s += "x";
    }
}
"""
    hits = [h for h in run(tmp_path, "src/main/java/A.java", content) if h.code == "J18"]
    assert len(hits) == 1 and hits[0].sev == "W" and hits[0].line == 4


def test_j19_j20_complexity_warnings(tmp_path: Path) -> None:
    """锁：深嵌套 / else-if 链提醒（W）。J19 按控制流祖先链计深（AST；fallback 缩进启发式），
    5 层真实嵌套两路径都命中；J20 链 ≥5 分支报第 5 分支行。"""
    deep = run(
        tmp_path / "deep",
        "src/main/java/A.java",
        (
            "class A {\n"
            "    void f(int n) {\n"
            "        try {\n"
            "            for (int i = 0; i < n; i++) {\n"
            "                while (n > 0) {\n"
            "                    if (n > 1) {\n"
            "                        if (x) {\n"
            "                        }\n"
            "                    }\n"
            "                }\n"
            "            }\n"
            "        } catch (Exception e) {\n"
            "        }\n"
            "    }\n"
            "}\n"
        ),
    )
    assert any(h.code == "J19" and h.sev == "W" for h in deep)
    chain = run(
        tmp_path / "chain",
        "src/main/java/A.java",
        "if (a) {\n} else if (b) {\n} else if (c) {\n} else if (d) {\n} else if (e) {\n}\n",
    )
    assert [h.line for h in chain if h.code == "J20"] == [5]


def test_j19_ast_depth_counts_control_ancestors_only(tmp_path: Path) -> None:
    """锁（AST 路径）：lambda 体里的 if 不抬控制层深度（缩进启发式的病根）。"""
    if not _ast_available():
        pytest.skip("tree-sitter 未安装，走 fallback")
    content = (
        "class A {\n"
        "    void f(int n) {\n"
        "        list.forEach(x -> {\n"
        "            if (x) {\n"
        "                if (y) {\n"
        "                    if (z) {\n"
        "                    }\n"
        "                }\n"
        "            }\n"
        "        });\n"
        "    }\n"
        "}\n"
    )
    hits = [h for h in run(tmp_path, "src/main/java/A.java", content) if h.code == "J19"]
    assert hits == []  # lambda 内 if 只在 lambda 层，控制流祖先为 0，不构成嵌套


def test_j06_ast_multiline_and_precise_object(tmp_path: Path) -> None:
    """锁（AST 路径）：跨行拼接命中；catalog.info 尾串不再误报（对象名精确等于 log）。"""
    if not _ast_available():
        pytest.skip("tree-sitter 未安装，走 fallback")
    hits = [
        h
        for h in run(
            tmp_path,
            "src/main/java/A.java",
            'class A {\n    void f() {\n        catalog.info("a" + b);\n        log.info("multi"\n                + c);\n    }\n}\n',
        )
        if h.code == "J06"
    ]
    assert [h.line for h in hits] == [4]  # catalog 不报；跨行拼接报起始行


def test_j06_fallback_single_line(tmp_path: Path, monkeypatch) -> None:
    """锁（fallback 路径）：强制 parser 不可用 → 单行拼接仍由正则命中。"""
    monkeypatch.setattr(lint.lint_core, "_TS_STATE", {"parser": None, "probed": True})
    hits = [
        h
        for h in run(tmp_path, "src/main/java/A.java", 'class A {\n    void f() {\n        log.info("a" + b);\n    }\n}\n')
        if h.code == "J06"
    ]
    assert len(hits) == 1


def test_j16_ast_static_final_exempt(tmp_path: Path) -> None:
    """锁（AST 路径）：static final 字段豁免靠 modifiers 精确判定（不再回看 3 行）。"""
    if not _ast_available():
        pytest.skip("tree-sitter 未安装，走 fallback")
    hits = [
        h
        for h in run(
            tmp_path,
            "src/main/java/A.java",
            'class A {\n    static final Pattern P = Pattern.compile("x");\n    void f() {\n        Pattern q = Pattern.compile("y");\n    }\n}\n',
        )
        if h.code == "J16"
    ]
    assert [h.line for h in hits] == [4]


def test_j11_ast_same_class_configuration_properties_exempt(tmp_path: Path) -> None:
    """锁（AST 路径）：@Validated+@ConfigurationProperties 同类豁免（注解精确归属）。"""
    if not _ast_available():
        pytest.skip("tree-sitter 未安装，走 fallback")
    hits = [
        h
        for h in run(
            tmp_path,
            "src/main/java/A.java",
            '@ConfigurationProperties(prefix = "x")\n@Validated\nclass Cfg {\n}\nclass B {\n    @Validated\n    class Inner {\n    }\n}\n',
        )
        if h.code == "J11"
    ]
    assert [h.line for h in hits] == [6]  # Cfg 同类豁免；Inner 类级 @Validated 命中（报注解行）


def test_j18_ast_precise_loop_body(tmp_path: Path) -> None:
    """锁（AST 路径）：循环体由 body 精确圈定——if 内拼接不报、循环内报。"""
    if not _ast_available():
        pytest.skip("tree-sitter 未安装，走 fallback")
    hits = [
        h
        for h in run(
            tmp_path,
            "src/main/java/A.java",
            'class A {\n    void f(int n) {\n        if (n > 0) {\n            s += "x";\n        }\n        for (int i = 0; i < n; i++) {\n            s += "y";\n        }\n    }\n}\n',
        )
        if h.code == "J18"
    ]
    assert [h.line for h in hits] == [7]


def _ast_available() -> bool:
    """tree-sitter 探测（进程内缓存一次）。"""
    lint.lint_core.java_parser()
    return lint.lint_core._TS_STATE["parser"] is not None


def test_hook_zcode_additional_context_exit_0(tmp_path: Path, monkeypatch, capsys) -> None:
    """锁：ZCode 侧 additionalContext + exit 0，输出带唯一规则 ID。"""
    path = tmp_path / "src/main/java/A.java"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("class A { void f() { e.printStackTrace(); } }\n", encoding="utf-8")
    monkeypatch.setattr("sys.stdin", __import__("io").StringIO('{"tool_input": {"file_path": "' + str(path) + '"}}'))
    monkeypatch.setenv("ZCODE_PLUGIN_ID", "zcode-test")
    assert core.run_hook(lint.RULES, "java") == 0
    out = capsys.readouterr().out
    assert "必须修复" in out and "[java-print-stack-trace]" in out


# ---- 借鉴加固回归：生成物排除 / FAILURE_MODE / Stop 收尾复查 ----


def test_skip_suffixes_contract(tmp_path: Path) -> None:
    """锁：SKIP_SUFFIXES 常量在位；.java 源码不受影响照常命中。"""
    assert lint.lint_core.SKIP_SUFFIXES == (".min.js", ".min.css", ".map")
    assert run(tmp_path, "A.java", "class A { void f() { e.printStackTrace(); } }\n")
    assert core.run_file(tmp_path / "whatever.min.js", lint.RULES) == []


def test_infra_fail_open_silent(monkeypatch) -> None:
    """锁：引擎基础设施异常 open（默认）静默放行。"""
    monkeypatch.setenv("JAVA_LINT_FAILURE_MODE", "open")
    monkeypatch.delenv("ZCODE_PLUGIN_ID", raising=False)
    monkeypatch.delenv("ZCODE_PLUGIN_ROOT", raising=False)
    assert core.infra_fail_exit("java") == 0


def test_infra_fail_strict_blocks_claude(monkeypatch, capsys) -> None:
    """锁：strict 模式 Claude Code 侧 exit 2 + 明确原因。"""
    monkeypatch.setenv("JAVA_LINT_FAILURE_MODE", "strict")
    monkeypatch.delenv("ZCODE_PLUGIN_ID", raising=False)
    monkeypatch.delenv("ZCODE_PLUGIN_ROOT", raising=False)
    assert core.infra_fail_exit("java") == 2
    assert "strict" in capsys.readouterr().err


def test_infra_fail_strict_zcode_context(monkeypatch, capsys) -> None:
    """锁：strict 模式 ZCode 侧（PostToolUse 无 exit 2 语义）降级 additionalContext + exit 0。"""
    monkeypatch.setenv("JAVA_LINT_FAILURE_MODE", "strict")
    monkeypatch.setenv("ZCODE_PLUGIN_ID", "zcode-test")
    assert core.infra_fail_exit("java") == 0
    assert "additionalContext" in capsys.readouterr().out


def _load_stop_review():
    import importlib.util

    script = Path(__file__).resolve().parents[1] / "hooks" / "scripts" / "java-stop-review.py"
    spec = importlib.util.spec_from_file_location("java_stop_review", script)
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
    doc = _json.loads((tmp_path / ".claude" / "hook-status" / "java-stop-review.json").read_text(encoding="utf-8"))
    assert doc["outcome"] == "skipped-loop-guard"


def test_stop_review_blocks_red_lines(tmp_path: Path, monkeypatch, capsys) -> None:
    """锁：未提交改动有 B 红线 → decision block + 状态 blocked。"""
    import io
    import json as _json
    import subprocess

    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    (tmp_path / "A.java").write_text("import org.junit.Test;\n", encoding="utf-8")
    sr = _load_stop_review()
    monkeypatch.setattr("sys.stdin", io.StringIO(_json.dumps({"stop_hook_active": False, "cwd": str(tmp_path)})))
    assert sr.main() == 0
    out = capsys.readouterr().out
    assert '"decision": "block"' in out and "收尾复查" in out
    doc = _json.loads((tmp_path / ".claude" / "hook-status" / "java-stop-review.json").read_text(encoding="utf-8"))
    assert doc["outcome"] == "blocked" and doc["red"] >= 1
    assert doc["ruleIds"]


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
    doc = _json.loads((tmp_path / ".claude" / "hook-status" / "java-stop-review.json").read_text(encoding="utf-8"))
    assert doc["outcome"] == "clean"
