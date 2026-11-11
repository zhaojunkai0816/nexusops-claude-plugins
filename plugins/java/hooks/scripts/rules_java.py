#!/usr/bin/env python3
"""java lint 规则库：19 条机械可查规则（一条规则一个函数）。

规则 ID 全局唯一：`java-<规则名>`；短码 J01…J20 只作插件内索引。
规则实现位置：本文件 `rule_j*` 函数；注册表在文件末尾 `RULES`；全局登记见 `docs/references/lint-rules.md`。
新增规则 = 写 `rule_<name>` + `RULES` 加一行，不再一规则一 shell 文件。

通用约定：
- 默认在「剥注释」后的代码上匹配（mask_java）；注释里的反例/示例文字不误报。
- 需要看字符串内容（@Pattern 正则、文本块）的规则显式用 raw/mask_strings 参数。
- 每条规则 docstring 写清：检什么 / 为什么 / 怎么修。
- 七条规则（J06/J11/J15/J16/J18/J19/J20）带 `ast_check` 精查版：装 tree-sitter 走语法树
  （跨行/嵌套/注解归属精确），未装回退本正则——探测后取用，登记见 PREREQUISITES.md §9。
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Iterable

from lint_core import Hit, Rule


# ---------------------------------------------------------------------------
# Java 文本工具
# ---------------------------------------------------------------------------


def mask_java(text: str, mask_strings: bool = False) -> str:
    """把 Java 注释替换为空格；mask_strings=True 时字符串/文本块内容也置空。

    保留行号与列位；识别 `//`、`/* */`、`"..."`、`'...'`、`\"\"\"...\"\"\"` 文本块，
    避免把字符串里的 `//`（URL）当注释。

    mask_strings=False（默认）：保留字符串内容——J14 的 @Pattern 正则、J04/J05/J06 的
    日志文案都需要看到字符串；只把注释抹掉，防止注释里的反例被误报。
    mask_strings=True：字符串内容也抹掉——J18 brace 计数、J10 行尾注释判定用。
    """
    out = list(text)
    i = 0
    n = len(text)
    state = "code"  # code | line | block | string | char | textblock
    while i < n:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else ""
        nxt2 = text[i + 2] if i + 2 < n else ""
        if state == "code":
            if ch == "/" and nxt == "/":
                out[i] = out[i + 1] = " "
                i += 2
                state = "line"
            elif ch == "/" and nxt == "*":
                out[i] = out[i + 1] = " "
                i += 2
                state = "block"
            elif ch == '"' and nxt == '"' and nxt2 == '"':
                if mask_strings:
                    out[i] = out[i + 1] = out[i + 2] = " "
                i += 3
                state = "textblock"
            elif ch == '"':
                if mask_strings:
                    out[i] = " "
                i += 1
                state = "string"
            elif ch == "'":
                if mask_strings:
                    out[i] = " "
                i += 1
                state = "char"
            else:
                i += 1
            continue
        if state == "line":
            if ch == "\n":
                state = "code"
            else:
                out[i] = " "
            i += 1
            continue
        if state == "block":
            if ch == "*" and nxt == "/":
                out[i] = out[i + 1] = " "
                i += 2
                state = "code"
            else:
                if ch != "\n":
                    out[i] = " "
                i += 1
            continue
        if state == "textblock":
            if text.startswith('"""', i):
                if mask_strings:
                    out[i] = out[i + 1] = out[i + 2] = " "
                i += 3
                state = "code"
            else:
                if mask_strings and ch != "\n":
                    out[i] = " "
                i += 1
            continue
        # string / char：保留内容或置空，处理转义与闭合引号
        if ch == "\\" and state == "string" and i + 1 < n:
            if mask_strings:
                out[i] = out[i + 1] = " "
            i += 2
            continue
        if (state == "string" and ch == '"') or (state == "char" and ch == "'"):
            if mask_strings:
                out[i] = " "
            i += 1
            state = "code"
            continue
        if mask_strings and ch != "\n":
            out[i] = " "
        i += 1
    return "".join(out)


def is_spring_boot2(path: Path) -> bool:
    """文件所属项目是否 Spring Boot 2.x（从文件目录向上 8 级找构建文件）。

    Boot 2 存量项目里 javax.* 与 junit4 合法（skill 层「按老栈延续」），J01/J02 必须跳过，
    否则每个 import 亮红灯还会诱导 Claude 改坏正确代码。
    找不到构建文件/版本时按 Boot 3 处理（保守拦）。
    """
    directory = path.resolve().parent
    for _ in range(8):
        for name in ("pom.xml", "build.gradle", "build.gradle.kts"):
            build = directory / name
            if not build.is_file():
                continue
            try:
                content = build.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            version = ""
            if name == "pom.xml":
                match = re.search(r"<spring-boot(?:\.version|\.dependencies\.version)?>\s*([0-9][^<]*)", content)
                if match:
                    version = match.group(1).strip()
                else:
                    match = re.search(
                        r"spring-boot-starter-parent[\s\S]{0,300}?<version>\s*([0-9][^<]*)", content
                    )
                    if match:
                        version = match.group(1).strip()
            else:
                match = re.search(r"org\.springframework\.boot['\"\s]*version['\"\s]*([0-9][0-9.]*)", content)
                if match:
                    version = match.group(1)
            if version.startswith("2."):
                return True
            if version.startswith("3."):
                return False
        if directory.parent == directory:
            break
        directory = directory.parent
    return False


def code_lines(text: str) -> list[str]:
    """剥注释后的逐行代码（字符串默认保留，规则需要时可显式用 mask_strings）。"""
    return mask_java(text).splitlines()


# ---------------------------------------------------------------------------
# tree-sitter AST 工具（ast_check 专用；引擎探测后取用，Tree 不可用时不进这条路径）
# ---------------------------------------------------------------------------


def _walk(node):
    """先序遍历子树。"""
    yield node
    for child in node.children:
        yield from _walk(child)


def _txt(node, src: bytes) -> str:
    """节点源码文本（字节切片按 utf-8 解码）。"""
    return src[node.start_byte:node.end_byte].decode("utf-8", "ignore")


def _line(node) -> int:
    """节点起始行（1 基）。"""
    return node.start_point[0] + 1


def _modifiers(node):
    """声明节点的 modifiers 子节点（tree-sitter-java 里 modifiers 不是命名字段，按类型取）。"""
    return next((c for c in node.children if c.type == "modifiers"), None)


def _annotation_names(modifiers_node, src: bytes) -> set[str]:
    """modifiers 节点上的全部注解名（剥 @；无 modifiers/注解返回空集）。"""
    names: set[str] = set()
    if modifiers_node is None:
        return names
    for child in modifiers_node.children:
        if child.type in ("marker_annotation", "annotation"):
            name = child.child_by_field_name("name")
            if name is not None:
                names.add(_txt(name, src))
    return names


def _contains_string_literal(node) -> bool:
    """子树里是否有字符串字面量。"""
    return any(x.type == "string_literal" for x in _walk(node))


def _string_concat_lines(node, src: bytes) -> set[int]:
    """子树里字符串 `+` 拼接（二元表达式任一侧含字符串字面量）的行号集合。"""
    lines: set[int] = set()
    for n in _walk(node):
        if n.type != "binary_expression":
            continue
        op = n.child_by_field_name("operator")
        if op is None or _txt(op, src) != "+":
            continue
        if _contains_string_literal(n):
            lines.add(_line(n))
    return lines


# 控制流语句类型（J19 嵌套深度计数用；lambda/匿名类不计入控制层）
CONTROL_FLOW_TYPES = frozenset({
    "if_statement", "for_statement", "enhanced_for_statement",
    "while_statement", "do_statement", "switch_statement", "try_statement",
})


# ---------------------------------------------------------------------------
# 规则 AST 精查版（tree-sitter 探测后取用；Tree 可用时替代同码正则版，异常自动回退）
# ---------------------------------------------------------------------------


def ast_j06(path: Path, tree, text: str) -> Iterable[Hit]:
    """J06 AST 版：log.info/warn/error/debug/trace 参数含字符串 `+` 拼接。

    对象名精确等于 log（正则版 `log\\.` 会命中 catalog.info 之类尾串）；跨行/嵌套拼接
    由参数子树精确覆盖，不再受单行限制。
    """
    src = text.encode("utf-8")
    for node in _walk(tree.root_node):
        if node.type != "method_invocation":
            continue
        name = node.child_by_field_name("name")
        obj = node.child_by_field_name("object")
        args = node.child_by_field_name("arguments")
        if name is None or obj is None or args is None:
            continue
        if _txt(name, src) not in ("info", "warn", "error", "debug", "trace"):
            continue
        if _txt(obj, src) != "log":
            continue
        for line in sorted(_string_concat_lines(args, src)):
            yield Hit(line, "J06", "日志禁字符串拼接：用 {} 占位符，异常对象作最后参数（禁 + e / + e.getMessage()）")


def ast_j11(path: Path, tree, text: str) -> Iterable[Hit]:
    """J11 AST 版：类 modifiers 上标 @Validated（同类同标 @ConfigurationProperties 豁免）。"""
    src = text.encode("utf-8")
    for node in _walk(tree.root_node):
        if node.type != "class_declaration":
            continue
        mods = _modifiers(node)
        names = _annotation_names(mods, src)
        if "Validated" in names and "ConfigurationProperties" not in names:
            yield Hit(
                _line(mods) if mods is not None else _line(node),
                "J11",
                "类级 @Validated：会让所有方法参数走 ConstraintViolationException（范围误伤）；校验注解放方法参数级 @Valid",
            )


def ast_j15(path: Path, tree, text: str) -> Iterable[Hit]:
    """J15 AST 版：@RestController 类缺类级 @Tag / 接口方法缺 @Operation（注解精确归属）。

    豁免同规则语义：类/方法标 @Hidden 不查；注解归属由 modifiers 精确判定，
    不再靠上下行数窗口（嵌套类/多注解不再串档）。
    """
    src = text.encode("utf-8")
    for node in _walk(tree.root_node):
        if node.type != "class_declaration":
            continue
        mods = _modifiers(node)
        names = _annotation_names(mods, src)
        if "RestController" not in names or "Hidden" in names:
            continue
        if "Tag" not in names:
            yield Hit(_line(mods) if mods is not None else _line(node), "J15", "Controller 必标 @Tag(name)（文档分组名，见 java:java-api-doc）")
        body = node.child_by_field_name("body")
        if body is None:
            continue
        for method in _walk(body):
            if method.type != "method_declaration":
                continue
            m_mods = _modifiers(method)
            m_names = _annotation_names(m_mods, src)
            is_endpoint = any(
                name.endswith("Mapping") and name[: -len("Mapping")] in ("Get", "Post", "Put", "Delete", "Patch")
                for name in m_names
            )
            if not is_endpoint or "Operation" in m_names or "Hidden" in m_names:
                continue
            mapping_line = _line(method)
            if m_mods is not None:
                for child in m_mods.children:
                    if child.type in ("marker_annotation", "annotation"):
                        name = child.child_by_field_name("name")
                        if name is not None and _txt(name, src).endswith("Mapping"):
                            mapping_line = _line(child)
                            break
            yield Hit(mapping_line, "J15", "接口方法必标 @Operation(summary)（文档可读，见 java:java-api-doc）")


def ast_j16(path: Path, tree, text: str) -> Iterable[Hit]:
    """J16 AST 版：Pattern.compile 不在 static final 字段声明处（W）。

    沿父链找归属：field_declaration 且 modifiers 含 static final → 豁免；
    static 初始化块视为静态上下文豁免；方法体/局部变量 → 提醒。
    """
    src = text.encode("utf-8")
    for node in _walk(tree.root_node):
        if node.type != "method_invocation":
            continue
        name = node.child_by_field_name("name")
        obj = node.child_by_field_name("object")
        if name is None or obj is None:
            continue
        if _txt(name, src) != "compile" or _txt(obj, src) != "Pattern":
            continue
        exempt = False
        parent = node.parent
        while parent is not None:
            if parent.type == "field_declaration":
                mods = _modifiers(parent)
                mods_text = _txt(mods, src) if mods is not None else ""
                exempt = bool(re.search(r"\bstatic\b", mods_text) and re.search(r"\bfinal\b", mods_text))
                break
            if parent.type == "static_initializer":
                exempt = True  # 静态初始化块：进程内编译一次，静态上下文
                break
            if parent.type in ("method_declaration", "constructor_declaration"):
                break
            parent = parent.parent
        if not exempt:
            yield Hit(_line(node), "J16", "Pattern.compile 建议提为 private static final 预编译（见 java:java-performance-coding P33）", "W")


def ast_j18(path: Path, tree, text: str) -> Iterable[Hit]:
    """J18 AST 版：for/while/do 循环体内字符串 `+` 拼接赋值（W）。

    循环体由 body 字段精确圈定（lambda/匿名类嵌套不再是盲区）；`+=` 右侧含字符串字面量，
    或 `=` 右侧为含自身变量与字符串字面量的 `+` 拼接。档位仍 W：存量面大，提 B 会存量误伤。
    """
    src = text.encode("utf-8")
    seen: set[int] = set()
    for node in _walk(tree.root_node):
        if node.type not in ("for_statement", "enhanced_for_statement", "while_statement", "do_statement"):
            continue
        body = node.child_by_field_name("body")
        if body is None:
            continue
        for n in _walk(body):
            if n.type != "assignment_expression":
                continue
            op = n.child_by_field_name("operator")
            left = n.child_by_field_name("left")
            right = n.child_by_field_name("right")
            if op is None or left is None or right is None:
                continue
            op_text = _txt(op, src)
            hit = False
            if op_text == "+=":
                hit = _contains_string_literal(right)
            elif op_text == "=":
                left_text = _txt(left, src)
                for n2 in _walk(right):
                    if n2.type != "binary_expression":
                        continue
                    op2 = n2.child_by_field_name("operator")
                    if op2 is None or _txt(op2, src) != "+":
                        continue
                    operands = [
                        _txt(c, src)
                        for c in _walk(n2)
                        if c.type in ("identifier", "field_access")
                    ]
                    if left_text in operands and _contains_string_literal(n2):
                        hit = True
                        break
            line = _line(n)
            if hit and line not in seen:
                seen.add(line)
                yield Hit(line, "J18", "循环内字符串拼接建议用 StringBuilder（见 java:java-performance-coding P03）", "W")


def ast_j19(path: Path, tree, text: str) -> Iterable[Hit]:
    """J19 AST 版：控制流嵌套 ≥5 层提醒（W）。

    深度由祖先链精确计数（严格控制流祖先 ≥4 即第 5 层起）；lambda/匿名类体不计控制层
    （原缩进列数启发式的「非 4 空格缩进漏判 / lambda 抬深」两病根消除）。档位仍 W：5 层
    阈值本身是风格约定，非确定性错误。
    """
    for node in _walk(tree.root_node):
        if node.type not in CONTROL_FLOW_TYPES:
            continue
        depth = 0
        parent = node.parent
        while parent is not None:
            if parent.type in CONTROL_FLOW_TYPES:
                depth += 1
            parent = parent.parent
        if depth >= 4:
            yield Hit(_line(node), "J19", "控制流嵌套 ≥5 层：建议卫语句/提取降维/表驱动/状态机显式化（见 control-flow.md）", "W")


def ast_j20(path: Path, tree, text: str) -> Iterable[Hit]:
    """J20 AST 版：else-if 链 ≥5 分支提醒（W）。

    链由 alternative 字段精确跟随（`} else if` 与 Allman 收尾两种书写都归一条链；
    `else { if }` 块包裹不算链——原行拼接启发式的归属误判消除）。档位仍 W：阈值约定。
    """
    src = text.encode("utf-8")
    for node in _walk(tree.root_node):
        if node.type != "if_statement":
            continue
        parent = node.parent
        in_chain = False
        while parent is not None:
            if parent.type == "if_statement":
                alt = parent.child_by_field_name("alternative")
                if alt is node:
                    in_chain = True
                break
            if parent.type in ("block", "parenthesized_expression", "expression_statement"):
                parent = parent.parent
                continue
            break
        if in_chain:
            continue  # 链中节点由链头统一计数，防重复报
        chain = 1
        current = node
        while True:
            alt = current.child_by_field_name("alternative")
            if alt is None or alt.type != "if_statement":
                break
            current = alt
            chain += 1
            if chain >= 5:
                yield Hit(_line(current), "J20", "else-if 链 ≥5 分支：建议表驱动/Set 查表替代（见 control-flow.md 手法三）", "W")


# ---------------------------------------------------------------------------
# 规则 J01-J14：依赖 / 日志 / 命名 / 校验（style 组）
# ---------------------------------------------------------------------------


def rule_j01(path: Path, text: str) -> Iterable[Hit]:
    """[java-javax-import] 禁 javax EE 包（Spring Boot 3 已迁 jakarta）。

    检什么：import javax.validation/servlet/persistence/... 等已迁 jakarta 的 EE 包。
    为什么：Boot 3 下这些 import 编译直接报错。Boot 2 存量项目跳过（javax 合法）。
    怎么修：改 jakarta.*。
    """
    if is_spring_boot2(path):
        return
    pattern = re.compile(
        r"import\s+javax\.(validation|servlet|persistence|annotation|transaction|ejb|jms|mail|websocket|ws\.rs|el)\."
    )
    for no, line in enumerate(code_lines(text), 1):
        if pattern.search(line):
            yield Hit(no, "J01", "javax EE 包须迁 jakarta（javax.validation/servlet/... → jakarta.*，Boot 3 编译报错）")


def rule_j02(path: Path, text: str) -> Iterable[Hit]:
    """[java-junit4-import] 禁 JUnit4 import。

    检什么：import org.junit.Test/Before/After/Assert/runner/...（JUnit4 族）。
    为什么：spring-boot-starter-test 默认 JUnit 5，junit4 @Test 不被 surefire 执行（假绿）。
    Boot 2 存量项目跳过（vintage 在跑）。
    怎么修：改 org.junit.jupiter.*。
    """
    if is_spring_boot2(path):
        return
    pattern = re.compile(
        r"import\s+(static\s+)?org\.junit\.(Test|Before|After|BeforeClass|AfterClass|Ignore|Assert|runner|assert|matchers)\b"
    )
    for no, line in enumerate(code_lines(text), 1):
        if pattern.search(line):
            yield Hit(no, "J02", "JUnit4 import 须改 JUnit 5（org.junit.jupiter.*；junit4 @Test 不被 surefire 执行）")


def rule_j03(path: Path, text: str) -> Iterable[Hit]:
    """[java-hutool-import] 禁 hutool。

    检什么：import cn.hutool.*。
    为什么：hutool 会拉入 JWT/加密/HTTP 等无关能力；判空用标准库/Spring 工具即可。
    怎么修：字符串判空用 commons-lang3 StringUtils，集合判空用 Spring CollectionUtils。
    """
    for no, line in enumerate(code_lines(text), 1):
        if re.search(r"import\s+(static\s+)?cn\.hutool\.", line):
            yield Hit(no, "J03", "禁用 hutool：字符串判空用 commons-lang3 StringUtils，集合判空用 Spring CollectionUtils")


def rule_j04(path: Path, text: str) -> Iterable[Hit]:
    """[java-print-stack-trace] 禁 e.printStackTrace()。

    检什么：`.printStackTrace()`。
    为什么：走 stderr 不经日志框架，无 traceId/级别/不落文件/无法聚合。
    怎么修：`log.error("xxx 失败", e)`。
    """
    for no, line in enumerate(code_lines(text), 1):
        if ".printStackTrace()" in line:
            yield Hit(no, "J04", "禁 e.printStackTrace()：用 log.error(\"xxx 失败\", e)（无 traceId 且无法聚合）")


def rule_j05(path: Path, text: str) -> Iterable[Hit]:
    """[java-system-out] 禁 System.out / System.err。

    检什么：System.out.print / System.err.print。
    为什么：调试输出绕过 SLF4J 门面，级别/落盘/聚合全丢。
    怎么修：用 log.debug/info/error。
    """
    for no, line in enumerate(code_lines(text), 1):
        if re.search(r"System\.(out|err)\.print", line):
            yield Hit(no, "J05", "禁 System.out/err：走 log（SLF4J 门面），调试输出用 log.debug")


def rule_j06(path: Path, text: str) -> Iterable[Hit]:
    """[java-log-string-concat] 日志禁字符串拼接。

    检什么：log.info/warn/error/debug/trace(... "..." + ...)。
    为什么：拼接在日志级别关闭时也白算；异常拼进消息会丢堆栈。
    怎么修：用 {} 占位符，异常对象作最后一个参数（log.error("msg: {}", x, e)）。
    """
    pattern = re.compile(r'log\.(info|warn|error|debug|trace)\(.*"[^"]*"\s*\+')
    for no, line in enumerate(code_lines(text), 1):
        if pattern.search(line):
            yield Hit(no, "J06", "日志禁字符串拼接：用 {} 占位符，异常对象作最后参数（禁 + e / + e.getMessage()）")


def rule_j08(path: Path, text: str) -> Iterable[Hit]:
    """[java-save-or-update] 禁 saveOrUpdate。

    检什么：`.saveOrUpdate(`。
    为什么：create 与 update 混用会让权限边界模糊、审计不清。
    怎么修：create(save/insert) 与 update(updateById) 拆开。
    """
    for no, line in enumerate(code_lines(text), 1):
        if ".saveOrUpdate(" in line:
            yield Hit(no, "J08", "禁 saveOrUpdate：create(save/insert) 与 update(updateById) 拆开")


def rule_j11(path: Path, text: str) -> Iterable[Hit]:
    """[java-class-level-validated] 禁类级 @Validated。

    检什么：类上标 `@Validated`（@ConfigurationProperties 配置类豁免）。
    为什么：类级校验让所有方法的 @RequestParam/@PathVariable 走 ConstraintViolationException，范围误伤。
    怎么修：校验注解放方法参数级（@Valid）。
    """
    lines = text.splitlines()
    total = len(lines)
    for i, line in enumerate(lines, 1):
        if not re.fullmatch(r"\s*@Validated\s*", line):
            continue
        nearby = lines[max(0, i - 4) : min(total, i + 2)]
        if any("@ConfigurationProperties" in item for item in nearby):
            continue  # Spring 标准用法：配置属性校验
        next_lines = lines[i : min(total, i + 2)]
        if any(re.search(r"\sclass\s", item) for item in next_lines):
            yield Hit(
                i,
                "J11",
                "类级 @Validated：会让所有方法参数走 ConstraintViolationException（范围误伤）；校验注解放方法参数级 @Valid",
            )


def rule_j12(path: Path, text: str) -> Iterable[Hit]:
    """[java-dto-abbreviated-name] DTO 命名禁缩写。

    检什么：class/record/interface/enum 名以 Req / Resp 结尾。
    为什么：缩写命名可读性差，且与 Request/Response 规范不一致。
    怎么修：XxxReq → XxxRequest，XxxResp → XxxResponse（web 响应用 XxxVo 亦可）。
    """
    pattern = re.compile(r"(class|record|interface|enum)\s+[A-Za-z0-9_]+(Req|Resp)[^a-zA-Z0-9_]")
    for no, line in enumerate(code_lines(text), 1):
        if pattern.search(line):
            yield Hit(no, "J12", "DTO 命名禁缩写：XxxReq/XxxResp → XxxRequest/XxxResponse（web 响应用 XxxVo 亦可）")


def rule_j13(path: Path, text: str) -> Iterable[Hit]:
    """[java-collection-list-suffix] 集合变量禁 xxxList / xxxSet 后缀。

    检什么：List/Set/Collection 变量名以 List / Set 结尾。
    为什么：类型已说明是集合，后缀冗余；用复数名词更自然。
    怎么修：tenants / members 这类复数名词。
    """
    pattern = re.compile(r"(List|Set|Collection)<[^>]+>\s+[a-zA-Z_][a-zA-Z0-9_]*(List|Set)([^a-zA-Z0-9_]|$)")
    for no, line in enumerate(code_lines(text), 1):
        if pattern.search(line):
            yield Hit(no, "J13", "集合变量命名禁 xxxList/xxxSet：用复数名词（tenants/members）")


def rule_j14(path: Path, text: str) -> Iterable[Hit]:
    """[java-handwritten-validation] 禁手写防御性校验。

    检什么：① @Pattern 行内含手机号/身份证正则特征；② Arrays.asList(...).contains(...) 手写枚举校验。
    为什么：手写正则易漏边界（身份证校验码/手机号第二位），新增枚举值要改多处。
    怎么修：用项目校验注解（@Phone/@IdCard/@EnumValue），邮箱用内置 @Email。
    """
    msg = "手写防御性校验：用项目校验注解（@Phone/@IdCard/@EnumValue，邮箱用 @Email），手写正则/contains 易漏边界"
    for no, line in enumerate(code_lines(text), 1):
        if "@Pattern" in line and re.search(r"1\[3-9\]|d\{17\}|d\{9\}|\^\[1-9\]", line):
            yield Hit(no, "J14", msg)
        if re.search(r"Arrays\.asList\([^)]*\)\.contains\(", line):
            yield Hit(no, "J14", msg)


# ---------------------------------------------------------------------------
# 规则 J09 / J10 / J15：注释与文档（doc 组）
# ---------------------------------------------------------------------------


def rule_j09(path: Path, text: str) -> Iterable[Hit]:
    """[java-single-line-javadoc] javadoc 一律多行。

    检什么：单行 javadoc（`/** 内容 */` 在同一行；空 `/** */` 不算）。
    为什么：多行格式便于写 @param/@return，也是团队注释标准（C7）。
    怎么修：`/**` 与 `*/` 各占一行。
    """
    for no, line in enumerate(text.splitlines(), 1):
        if re.fullmatch(r"\s*/\*\*\s*[^\s].*\*/\s*", line):
            yield Hit(no, "J09", "单行 javadoc 违规：/** 与 */ 各占一行（空 /** */ 不算）")


def rule_j10(path: Path, text: str) -> Iterable[Hit]:
    """[java-trailing-comment] // 注释另起一行。

    检什么：代码行尾出现 `//`（`;`/`{}`/`()` 之后）；字符串与文本块内容不查。
    为什么：行尾注释挤压代码、diff 噪音大；多行说明用 /* */。
    怎么修：注释另起一行写在语句上方。
    """
    in_text_block = False
    for no, raw in enumerate(text.splitlines(), 1):
        line = raw
        quotes = line.count('"""')
        if in_text_block:
            if quotes % 2 == 1:
                in_text_block = False
            continue
        if quotes % 2 == 1:
            idx = line.find('"""')
            line = line[:idx] if idx > 0 else ""
            in_text_block = True
        line = re.sub(r'"[^"]*"', "", line)
        line = re.sub(r"'[^']*'", "", line)
        if re.search(r"(;|[{}()])\s*//", line):
            yield Hit(no, "J10", "行尾注释：// 应另起一行写在被注释语句上方（多行用 /* */）")


def rule_j15(path: Path, text: str) -> Iterable[Hit]:
    """[java-controller-doc] Controller 必标 @Tag / @Operation。

    检什么：@RestController 类缺类级 @Tag；@Get/Post/Put/Delete/PatchMapping 方法缺 @Operation。
    为什么：文档页没有分组名/接口说明，调用方读不懂（java-api-doc 必标纪律）。
    怎么修：类补 @Tag(name="中文业务域")，方法补 @Operation(summary="做什么+语义")。
    豁免：@Hidden 类/方法（不上文档）；类级 @RequestMapping 不查（非接口声明）。
    """
    lines = text.splitlines()
    total = len(lines)
    is_controller = False
    controller_line = 0
    has_tag = False
    for i, line in enumerate(lines, 1):
        if re.match(r"^\s*@RestController", line):
            is_controller = True
            if controller_line == 0:
                controller_line = i
        if re.match(r"^\s*@Tag(\s*$|\()", line):
            has_tag = True
    if not is_controller:
        return
    class_hidden = any(
        "@Hidden" in lines[j - 1]
        for j in range(max(1, controller_line - 3), min(total, controller_line + 3) + 1)
    )
    if class_hidden:
        return
    if not has_tag:
        yield Hit(controller_line, "J15", "Controller 必标 @Tag(name)（文档分组名，见 java:java-api-doc）")

    for i, line in enumerate(lines, 1):
        if not re.match(r"^\s*@(Get|Post|Put|Delete|Patch)Mapping", line):
            continue
        has_operation = False
        hidden = False
        for j in range(i - 1, max(0, i - 6) - 1, -1):
            item = lines[j - 1]
            if re.search(r"(^|\s)(public|private|protected)\s", item):
                break
            if re.match(r"^\s*@Operation", item):
                has_operation = True
            if re.match(r"^\s*@Hidden", item):
                hidden = True
        for j in range(i + 1, min(total, i + 4) + 1):
            item = lines[j - 1]
            if re.search(r"(^|\s)(public|private|protected)\s", item):
                break
            if re.match(r"^\s*@Operation", item):
                has_operation = True
            if re.match(r"^\s*@Hidden", item):
                hidden = True
        if not (has_operation or hidden):
            yield Hit(i, "J15", "接口方法必标 @Operation(summary)（文档可读，见 java:java-api-doc）")


# ---------------------------------------------------------------------------
# 规则 J16-J20：性能 / 复杂度（perf 组，W 提醒档）
# ---------------------------------------------------------------------------


def rule_j16(path: Path, text: str) -> Iterable[Hit]:
    """[java-pattern-compile-static] Pattern.compile 建议静态化（W）。

    检什么：Pattern.compile( 出现在非 `static final` 字段声明处。
    为什么：方法体内每次编译 / 实例字段每实例一份，浪费 NFA 构建。
    怎么修：提为 private static final 预编译一次。
    为什么 W：局部预编译复用也是合法形态，机械层无法区分「每次重建」与「局部复用」。
    """
    lines = text.splitlines()
    for i, line in enumerate(lines, 1):
        if "Pattern.compile(" not in line:
            continue
        if re.match(r"^\s*((private|public|protected)\s+)?static\s+final", line):
            continue
        exempt = False
        for j in range(i - 1, max(0, i - 3) - 1, -1):
            item = lines[j - 1]
            if re.search(r"static\s+final", item):
                exempt = True
                break
            if re.search(r"[;{}]\s*$", item):
                break
        if not exempt:
            yield Hit(i, "J16", "Pattern.compile 建议提为 private static final 预编译（见 java:java-performance-coding P33）", "W")


def rule_j17(path: Path, text: str) -> Iterable[Hit]:
    """[java-simple-date-format] new SimpleDateFormat 建议换 DateTimeFormatter（W）。

    检什么：new SimpleDateFormat(...)。
    为什么：创建贵；提字段复用又线程不安全（并发解析出错值）。
    怎么修：private static final DateTimeFormatter（线程安全可复用）。
    为什么 W：局部每次 new 是「浪费但正确」，字段复用才是并发 bug，机械层区分不了。
    """
    for no, line in enumerate(text.splitlines(), 1):
        if re.search(r"new\s+SimpleDateFormat\s*\(", line):
            yield Hit(
                no,
                "J17",
                "new SimpleDateFormat 创建贵且字段复用线程不安全：用 static final DateTimeFormatter（见 java:java-performance-coding P09）",
                "W",
            )


def rule_j18(path: Path, text: str) -> Iterable[Hit]:
    """[java-loop-string-concat] 循环内字符串拼接建议 StringBuilder（W）。

    检什么：for/while 循环体内 `s += "..."` / `s = s + "..."`。
    为什么：每轮 new 新串全量拷贝，O(n²)。
    怎么修：循环外建 StringBuilder append。
    为什么 W：brace 平衡定位循环体是启发式（lambda/匿名类嵌套不追踪），宁漏勿扰。
    """
    raw = text.splitlines()
    masked = mask_java(text, mask_strings=True).splitlines()
    opens = [line.count("{") for line in masked]
    closes = [line.count("}") for line in masked]
    for i, line in enumerate(raw, 1):
        if not (re.search(r'\+=\s*"', line) or re.search(r'=\s*[A-Za-z_][A-Za-z0-9_.]*\s*\+\s*"', line)):
            continue
        if re.match(r"^\s*(//|\*)", line):
            continue
        balance = 0
        start = 0
        for j in range(i, 0, -1):
            balance += opens[j - 1] - closes[j - 1]
            if balance > 0:
                start = j
                break
        if not start:
            continue
        for k in range(start, max(0, start - 4) - 1, -1):
            if re.match(r"^\s*(for|while)\s*\(", raw[k - 1]):
                yield Hit(i, "J18", "循环内字符串拼接建议用 StringBuilder（见 java:java-performance-coding P03）", "W")
                break


def rule_j19(path: Path, text: str) -> Iterable[Hit]:
    """[java-deep-nesting] 控制流嵌套 ≥5 层提醒（W）。

    检什么：if/for/while/switch/try 关键字行缩进 ≥20 列（tab 按 4 列折算）。
    为什么：深层嵌套是生成代码首要结构病灶，可读性/可测性差。
    怎么修：卫语句前置 / 提取降维 / 表驱动 / 状态机显式化（见 control-flow.md）。
    为什么 W：缩进列数是启发式（非 4 空格缩进会漏判；lambda/链式调用缩进不计控制层）。
    """
    for no, line in enumerate(text.splitlines(), 1):
        width = 0
        i = 0
        while i < len(line) and line[i] in " \t":
            width += 4 if line[i] == "\t" else 1
            i += 1
        if width < 20:
            continue
        if re.match(r"(if|for|while|switch|try)(\s|\()", line[i:]):
            yield Hit(no, "J19", "控制流嵌套 ≥5 层：建议卫语句/提取降维/表驱动/状态机显式化（见 control-flow.md）", "W")


def rule_j20(path: Path, text: str) -> Iterable[Hit]:
    """[java-else-if-chain] else-if 链 ≥5 分支提醒（W）。

    检什么：同一 if 链累计到 ≥5 分支（if + 4 个 `} else if`；Allman 收尾 `}` + `else if` 也计）。
    为什么：分支链越长漏改分支的风险面越大，应表驱动化。
    怎么修：Set/Map 查表替代或提取（见 control-flow.md 手法三）。
    为什么 W：`} else if` 归属哪条链是启发式（链体语句/嵌套 if 会干扰），宁漏勿扰。
    """
    chain = 0
    bare_close = 0
    for no, raw in enumerate(text.splitlines(), 1):
        line = re.sub(r"//.*", "", raw).strip()
        if re.match(r"^if\s*\(", line):
            chain = 1
            bare_close = 0
            continue
        if re.match(r"^\}\s*else\s*if\s*\(", line):
            chain += 1
            if chain >= 5:
                yield Hit(no, "J20", "else-if 链 ≥5 分支：建议表驱动/Set 查表替代（见 control-flow.md 手法三）", "W")
            bare_close = 0
            continue
        if bare_close == 1 and re.match(r"^else\s*if\s*\(", line):
            chain += 1
            if chain >= 5:
                yield Hit(no, "J20", "else-if 链 ≥5 分支：建议表驱动/Set 查表替代（见 control-flow.md 手法三）", "W")
            bare_close = 0
            continue
        bare_close = 1 if line == "}" else 0


# ---------------------------------------------------------------------------
# 规则注册表（ID 全局唯一）
# ---------------------------------------------------------------------------

RULES: tuple[Rule, ...] = (
    Rule("java-javax-import", "J01", "B", (".java",), rule_j01),
    Rule("java-junit4-import", "J02", "B", (".java",), rule_j02),
    Rule("java-hutool-import", "J03", "B", (".java",), rule_j03),
    Rule("java-print-stack-trace", "J04", "B", (".java",), rule_j04),
    Rule("java-system-out", "J05", "B", (".java",), rule_j05),
    Rule("java-log-string-concat", "J06", "B", (".java",), rule_j06, ast_check=ast_j06),
    Rule("java-save-or-update", "J08", "B", (".java",), rule_j08),
    Rule("java-single-line-javadoc", "J09", "B", (".java",), rule_j09),
    Rule("java-trailing-comment", "J10", "B", (".java",), rule_j10),
    Rule("java-class-level-validated", "J11", "B", (".java",), rule_j11, ast_check=ast_j11),
    Rule("java-dto-abbreviated-name", "J12", "B", (".java",), rule_j12),
    Rule("java-collection-list-suffix", "J13", "B", (".java",), rule_j13),
    Rule("java-handwritten-validation", "J14", "B", (".java",), rule_j14),
    Rule("java-controller-doc", "J15", "B", (".java",), rule_j15, ast_check=ast_j15),
    Rule("java-pattern-compile-static", "J16", "W", (".java",), rule_j16, ast_check=ast_j16),
    Rule("java-simple-date-format", "J17", "W", (".java",), rule_j17),
    Rule("java-loop-string-concat", "J18", "W", (".java",), rule_j18, ast_check=ast_j18),
    Rule("java-deep-nesting", "J19", "W", (".java",), rule_j19, ast_check=ast_j19),
    Rule("java-else-if-chain", "J20", "W", (".java",), rule_j20, ast_check=ast_j20),
)
