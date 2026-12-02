#!/usr/bin/env python3
"""知识库脚手架：建 docs/ 根与按需知识目录，生成 ADR / 技术债骨架。

docs/README.md 是知识库唯一入口：维护全局介绍、目录定位、知识地图与跨目录约定。子目录
按需创建，不另设 README——逐目录手册维护成本高、AI 检索也不读，目录定位统一在根 README。

用法：
  python3 knowledge-scaffold.py init [--docs-root docs] [--force]
  python3 knowledge-scaffold.py add <类型> [--docs-root docs]
  python3 knowledge-scaffold.py template <adr|debt> <输出路径> [--force]
  python3 knowledge-scaffold.py list
退出码：0 成功 / 已存在跳过；1 模板文件已存在且未 --force、或参考模板缺失；2 用法错误。
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# ADR / 债务模板的真相源在本 skill 的 references（脚本只负责落盘，不重打格式）。
REF_DIR = Path(__file__).resolve().parent.parent / "skills" / "ainmm-knowledge" / "references"

# 标准知识目录：目录名 → 放什么 + 什么时候建。目录名与 nexusops-knowledge docs check 的标准知识组一致。
TYPES: dict[str, dict[str, str]] = {
    "domain": {"purpose": "业务概念与元语消歧、业务规则与不变式、状态流转", "signal": "业务名词密集、DDD 分层"},
    "flows": {
        "purpose": "业务如何流转：场景 → 链路（入口 / 同步 / 异步 / 异常补偿）",
        "signal": "跨系统链路、异常补偿复杂",
    },
    "services": {
        "purpose": "系统对外承诺：职责边界、契约语义、依赖所有权、SLA",
        "signal": "多服务 / 多模块、被下游依赖",
    },
    "decisions": {"purpose": "决策动因：已拍板的 ADR 与兼容原因", "signal": "有架构决策要留痕"},
    "references": {"purpose": "权威参考：PRD、外部规范、官方文档快照", "signal": "外部文档多"},
    "architecture": {"purpose": "系统架构、模块划分、中间件与部署、子系统详设", "signal": "后端应用 / 平台"},
    "ui": {"purpose": "前端呈现：页面路由、交互流程、组件与视觉规范", "signal": "有前端 / 工作台界面"},
    "sop": {"purpose": "会重复、做错有代价、可步骤化的操作规范", "signal": "有需人工按流程执行的重复操作"},
    "troubleshooting": {"purpose": "故障案例：现象 → 根因 → 处理 → 复验", "signal": "系统已运行，故障反复出现"},
    "debt": {"purpose": "技术债台账：已存在实现的可描述维护成本", "signal": "存量系统持续演进、架构评审产债务"},
    "guide": {"purpose": "面向使用者的快速开始与使用指南", "signal": "产物被消费或工具被使用"},
    "examples": {"purpose": "有教学价值的示例工程与用例", "signal": "示例有教学价值"},
    "changelog": {"purpose": "面向使用者的分版本变更说明", "signal": "发版项目（与版本模块联动）"},
    "topics": {"purpose": "按主题组织的开发知识：机制拆解、对标调研、落点裁定", "signal": "纯 md 知识仓或主题调研多"},
    "api": {"purpose": "对外接口契约：CLI / HTTP 契约与语义承诺", "signal": "有对外协议要说明"},
    "requirements": {"purpose": "需规：用户故事 + AC + 业务规则与字段约束 + 非目标", "signal": "用户确认要跑需求流"},
    "spec": {"purpose": "技术交付设计：story 设计 + feature 共享基线，镜像 requirements", "signal": "同上"},
    "backlog": {"purpose": "需求池：未确认要做的候选需求", "signal": "同上"},
}

# docs/README.md 骨架：唯一入口，含目录定位表、索引生成段、知识地图与跨目录约定。
ROOT_README_TEMPLATE = """\
# docs/ —— 项目知识库

> 项目知识库唯一入口：本文件维护全局介绍、目录定位、知识地图与跨目录约定。子目录按需创建，不另设 README。

## 目录（按需创建）

| 目录 | 放什么 | 什么时候建 |
| --- | --- | --- |
{catalog}

## 索引

## 知识地图（按需查阅路径）

- 懂名词 → domain/（先读元语消歧，避免同名不同义）
- 动链路 → flows/（场景如何落到 API / 消息 / 数据）
- 动接口 → 代码 / OpenAPI 看明细，services/ 看行为语义与对外承诺
- 问动因 → decisions/（历史决策与兼容原因，勿凭代码臆断业务规则）
- 查机制 → architecture/（中间件、部署、子系统详设）
- 走流程 → sop/（先查流程再动手）
- 排错 → troubleshooting/（先看已发生案例，再走对应 SOP）
- 还技术债 → debt/（台账：类型 / 证据 / 维护成本 / 偿还优先级 / 复审）
- 找原始资料 → references/
- 做需求 → requirements/ + spec/ + backlog/

## 全局约定（跨目录）

- **准入三判据**：长期有效 / 代码表达不了 / 唯一真相源；三条不全过不写。
- **载体分流**：决策→decisions/、规则→domain/、契约→services/、字段/端点清单→读代码或 OpenAPI、过程态→工作空间或 TODO。
- **命名与文头**：文件名=内容语义（日期前缀例外：ADR/debt）；文头用 YAML frontmatter 补元数据。
- **站内引用**：仓库内文件用 markdown 相对链接，禁行内代码包真实路径。
- **保鲜与清理**：过期即删（git 兜底）；被取代且仍有存活引用的，注明取代者并保留到复核，到期删除；living 文档禁墓碑句。
- **索引**：文档增删后跑 `nexusops-knowledge docs index` 同步 `## 索引` 段，`--check` 拦漂移。
"""

# 文件模板：类型 → references 下的模板文件名（骨架真相源，脚本只落盘）。
FILE_TEMPLATES: dict[str, str] = {
    "adr": "adr-template.md",
    "debt": "debt-template.md",
}


def _catalog() -> str:
    """由 TYPES 生成目录定位表（Markdown 行）。"""
    rows = ["| `%s/` | %s | %s |" % (name, item["purpose"], item["signal"]) for name, item in TYPES.items()]
    return "\n".join(rows)


def _write(path: Path, body: str) -> None:
    """写文本文件（建父目录、统一 LF），存在则覆盖。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(body)


def cmd_init(docs_root: str, force: bool) -> int:
    """建 docs/ 与 docs/README.md（已存在且未 force 时跳过，幂等）。"""
    root = Path(docs_root)
    readme = root / "README.md"
    if readme.exists() and not force:
        sys.stdout.write("已存在，跳过：%s（确认覆盖加 --force）\n" % readme)
        return 0
    _write(readme, ROOT_README_TEMPLATE.format(catalog=_catalog()))
    sys.stdout.write("已建知识库根：%s\n" % readme)
    sys.stdout.write("下一步：有知识要落时用 add <类型> 建目录；写文档后跑 nexusops-knowledge docs index 刷新索引。\n")
    return 0


def cmd_add(kind: str, docs_root: str) -> int:
    """建 docs/<类型>/ 目录（不建 README；已存在时跳过，幂等）。"""
    if kind not in TYPES:
        sys.stderr.write("未知类型：%s（可用类型见 list）\n" % kind)
        return 2
    target = Path(docs_root) / kind
    if target.exists():
        sys.stdout.write("已存在，跳过：%s/\n" % target)
        return 0
    target.mkdir(parents=True)
    sys.stdout.write("已建目录：%s/（目录定位统一在 docs/README.md，不另设 README）\n" % target)
    return 0


def cmd_template(kind: str, out: str, force: bool) -> int:
    """把 ADR / 债务骨架模板复制到输出路径（已存在且未 force 时拒绝，防覆盖真实文档）。"""
    name = FILE_TEMPLATES.get(kind)
    if name is None:
        sys.stderr.write("未知模板：%s（可用：%s）\n" % (kind, " / ".join(sorted(FILE_TEMPLATES))))
        return 2
    source = REF_DIR / name
    if not source.is_file():
        sys.stderr.write("参考模板缺失：%s\n" % source)
        return 1
    target = Path(out)
    if target.exists() and not force:
        sys.stderr.write("目标已存在：%s（确认覆盖加 --force）\n" % target)
        return 1
    _write(target, source.read_text(encoding="utf-8"))
    sys.stdout.write("已生成 %s 骨架：%s（按占位符填空后删除未用字段）\n" % (kind, target))
    return 0


def cmd_list() -> int:
    """列出标准知识目录、放什么与什么时候建。"""
    for name, item in TYPES.items():
        sys.stdout.write("%-16s %s（%s）\n" % (name + "/", item["purpose"], item["signal"]))
    return 0


def main(argv: list[str]) -> int:
    """解析子命令并分派到 init / add / template / list。"""
    parser = argparse.ArgumentParser(prog="knowledge-scaffold.py", description="知识库脚手架")
    sub = parser.add_subparsers(dest="cmd", required=True)

    init = sub.add_parser("init", help="建 docs/ 与 docs/README.md")
    init.add_argument("--docs-root", default="docs", help="知识库根（默认 docs）")
    init.add_argument("--force", action="store_true", help="已存在时覆盖")

    add = sub.add_parser("add", help="按需建某个知识目录（不建 README）")
    add.add_argument("kind", help="目录类型（见 list）")
    add.add_argument("--docs-root", default="docs", help="知识库根（默认 docs）")

    tpl = sub.add_parser("template", help="生成 ADR / 债务骨架")
    tpl.add_argument("kind", choices=sorted(FILE_TEMPLATES), help="模板类型")
    tpl.add_argument("out", help="输出文件路径")
    tpl.add_argument("--force", action="store_true", help="已存在时覆盖")

    sub.add_parser("list", help="列出标准知识目录")

    ns = parser.parse_args(argv)
    if ns.cmd == "init":
        return cmd_init(ns.docs_root, ns.force)
    if ns.cmd == "add":
        return cmd_add(ns.kind, ns.docs_root)
    if ns.cmd == "template":
        return cmd_template(ns.kind, ns.out, ns.force)
    return cmd_list()


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except SystemExit:
        raise
    except Exception as exc:  # noqa: BLE001 —— 工具脚本如实报错，给排查方向
        sys.stderr.write("knowledge-scaffold.py 执行失败：%s\n" % exc)
        sys.exit(2)
