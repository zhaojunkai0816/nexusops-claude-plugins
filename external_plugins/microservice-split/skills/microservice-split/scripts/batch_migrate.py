#!/usr/bin/env python3
"""
批量文件迁移脚本 - 替代 file-migrator subagent 的逐个调用。

一次性完成所有文件的迁移：复制文件、修改 package、修正同服务 import、保留跨服务依赖。

本版本包含的通用修复：
  - G1 共享类路径归一化：多模块项目 classInfo 的 filePath 带模块前缀
    （如 ruoyi-common/src/main/java/...），共享类统一落到 common/src/main/java/...
  - G2 按源文件去重：一个源文件包含多个类（嵌套类/多顶级类）时只迁移一次；
    若同文件各类被划分到不同服务则跳过并记录（无法机械拆分）
  - G3 同包跨模块 import 补齐：原同包的共享类拆分后被引用时自动补 import
  - 迁移后残留旧包引用自检（residualReferences）

用法:
  python batch_migrate.py <mappingFile> <projectRoot> <targetServicesRoot> <resultDir>

输出:
  - 每个类的迁移结果写入 <resultDir>/<safeQualifiedName>.result.json
  - 标准输出汇总结果 JSON
"""

import json
import sys
import os
import re
import shutil
import hashlib
from copy import deepcopy
from pathlib import Path

# Force UTF-8 console output on Windows (GBK console would fail on Chinese/unicode output)
import io as _io
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8" and hasattr(sys.stdout, "buffer"):
    sys.stdout = _io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
if sys.stderr.encoding and sys.stderr.encoding.lower() != "utf-8" and hasattr(sys.stderr, "buffer"):
    sys.stderr = _io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")


def safe_name(qn: str) -> str:
    base = qn.replace(".", "__")
    if len(base) <= 120:
        return base
    digest = hashlib.sha1(qn.encode("utf-8")).hexdigest()[:8]
    return base[:100] + "__" + digest


def extract_package_from_qn(qn: str) -> str:
    parts = qn.rsplit(".", 1)
    return parts[0] if len(parts) > 1 else ""


def normalize_shared_relpath(file_path: str) -> str:
    """
    将共享类文件路径归一化为 common 模块内的 src/main/java 相对路径。

    多模块项目中 classInfo 的 filePath 形如 `<module>/src/main/java/...`，
    共享类需要落到 `common/src/main/java/...`，因此截取 src/main/java/ 之后的部分。
    """
    fp = (file_path or "").replace("\\", "/")
    marker = "src/main/java/"
    idx = fp.find(marker)
    if idx >= 0:
        return marker + fp[idx + len(marker):]
    return fp


def insert_missing_shared_imports(content: str, entry: dict, shared_by_pkg: dict):
    """
    G3：为"原同包、后进入 common 共享库"的类补 import。

    Java 同包引用本来不需要 import；拆分后共享类仍在原包、而本文件换包，
    若不补 import 会出现"找不到符号"。这里按词边界检测引用并插入 import。
    返回 (new_content, added_imports)
    """
    old_qn = entry["old"]["qualifiedName"]
    old_pkg = extract_package_from_qn(old_qn)
    own_simple = old_qn.rsplit(".", 1)[-1]
    candidates = shared_by_pkg.get(old_pkg, {})
    if not candidates:
        return content, []

    added = []
    for simple, qn in sorted(candidates.items()):
        if simple == own_simple:
            continue
        if f"import {qn};" in content:
            continue
        if not re.search(r"\b" + re.escape(simple) + r"\b", content):
            continue
        added.append(qn)

    if not added:
        return content, []

    imports = "\n".join(f"import {q};" for q in added)
    m = re.search(r"(^package\s+[\w.]+\s*;\s*\n)", content, re.MULTILINE)
    if m:
        return content[:m.end()] + imports + "\n" + content[m.end():], added
    return imports + "\n" + content, added


def migrate_file(entry: dict, old_fp: str, service_name: str,
                 project_root: Path, target_root: Path, shared_by_pkg: dict) -> dict:
    """迁移一个源文件（entry 已合并该文件内各类的 intra/inter 依赖）。"""
    old_qn = entry["old"]["qualifiedName"]
    new_qn = entry["new"]["qualifiedName"]
    new_fp = entry["new"]["filePath"]
    intra_deps = entry.get("intra", {}).get("deps", [])
    intra_exts = entry.get("intra", {}).get("exts", [])
    inter = entry.get("inter", {})
    is_shared_lib = entry.get("isSharedLibrary", False)

    source_path = project_root / old_fp
    if not source_path.exists():
        raise FileNotFoundError(str(source_path))

    if is_shared_lib or service_name == "common":
        # 共享库类：原样复制到 common/src/main/java/...（不改 package/import）
        rel = normalize_shared_relpath(old_fp)
        target_path = target_root / "common" / rel
        content = source_path.read_text(encoding="utf-8")
        target_path.parent.mkdir(parents=True, exist_ok=True)
        target_path.write_text(content, encoding="utf-8")

        return {
            "status": "success",
            "oldFilePath": old_fp,
            "newFilePath": (Path("common") / rel).as_posix(),
            "newQualifiedName": new_qn,
            "newServiceName": "common",
            "isSharedLibrary": True,
            "updatedImports": [],
            "keptInterDependencies": [],
            "addedSharedImports": [],
            "warnings": []
        }

    # 业务服务类：重命名包 + 修正同服务 import + 补同包共享类 import
    target_path = target_root / service_name / new_fp
    content = source_path.read_text(encoding="utf-8")

    old_package = extract_package_from_qn(old_qn)
    new_package = extract_package_from_qn(new_qn)
    if old_package and new_package and old_package != new_package:
        content = re.sub(
            r"^(\s*package\s+)" + re.escape(old_package) + r"\s*;",
            r"\1" + new_package + ";",
            content,
            count=1,
            flags=re.MULTILINE
        )

    updated_imports = []
    all_intra = intra_deps + intra_exts
    for dep in all_intra:
        old_dep_qn = dep["oldQualifiedName"]
        new_dep_qn = dep["newQualifiedName"]
        if old_dep_qn == new_dep_qn:
            continue  # 共享库依赖：import 不变

        old_dep_pkg = extract_package_from_qn(old_dep_qn)
        new_dep_pkg = extract_package_from_qn(new_dep_qn)

        if old_dep_qn in content:
            content = content.replace(old_dep_qn, new_dep_qn)
            updated_imports.append({"old": old_dep_qn, "new": new_dep_qn})
        elif old_dep_pkg and old_dep_pkg in content:
            content = re.sub(
                r"(import\s+(?:static\s+)?)" + re.escape(old_dep_pkg) + r"(\.\w+)",
                r"\1" + new_dep_pkg + r"\2",
                content
            )
            updated_imports.append({"old": old_dep_pkg, "new": new_dep_pkg})

    # 内联全限定名替换
    for dep in all_intra:
        old_dep_qn = dep["oldQualifiedName"]
        new_dep_qn = dep["newQualifiedName"]
        if old_dep_qn == new_dep_qn:
            continue
        if old_dep_qn in content:
            content = content.replace(old_dep_qn, new_dep_qn)

    # G3：同包共享类引用补 import
    content, added_shared_imports = insert_missing_shared_imports(content, entry, shared_by_pkg)

    target_path.parent.mkdir(parents=True, exist_ok=True)
    target_path.write_text(content, encoding="utf-8")

    kept_inter = []
    inter_deps_map = inter.get("deps", {})
    inter_exts_list = inter.get("exts", [])
    if isinstance(inter_deps_map, dict):
        kept_inter.extend(list(inter_deps_map.keys()))
    if isinstance(inter_exts_list, list):
        kept_inter.extend(inter_exts_list)

    warnings = []
    if added_shared_imports:
        warnings.append(f"补充同包共享类 import: {added_shared_imports}")

    return {
        "status": "success",
        "oldFilePath": old_fp,
        "newFilePath": (Path(service_name) / new_fp).as_posix(),
        "newQualifiedName": new_qn,
        "newServiceName": service_name,
        "updatedImports": updated_imports,
        "keptInterDependencies": kept_inter,
        "addedSharedImports": added_shared_imports,
        "warnings": warnings
    }


def residual_reference_check(data: dict, target_root: Path) -> dict:
    """
    自检：扫描目标项目中残留指向'已重命名类'旧全限定名的引用。

    预期保留的跨服务引用（该文件的 inter 清单）不计入；其余命中多为静态分析漏检
    （例如未使用的旧包 import），需在跨服务重构或人工复核中处理。
    """
    renamed_old = [entry["old"]["qualifiedName"] for entry in data.values()
                   if entry.get("newServiceName") != "common"]
    if not renamed_old:
        return {"total": 0, "detail": []}

    # inter.deps 的键为新全限定名，需转换回旧全限定名再做白名单比对
    new2old = {}
    for entry in data.values():
        new_qn = entry.get("new", {}).get("qualifiedName")
        old_qn = entry.get("old", {}).get("qualifiedName")
        if new_qn and old_qn:
            new2old[new_qn] = old_qn

    allowed_by_file = {}
    for entry in data.values():
        if entry.get("newServiceName") == "common":
            continue
        rel = (Path(entry["newServiceName"]) / entry["new"]["filePath"]).as_posix()
        inter = entry.get("inter", {}) or {}
        allowed = set()
        deps = inter.get("deps", {})
        if isinstance(deps, dict):
            allowed.update(new2old.get(k, k) for k in deps.keys())
        exts = inter.get("exts", [])
        if isinstance(exts, list):
            allowed.update(new2old.get(x, x) for x in exts)
        allowed_by_file[rel] = allowed

    pattern = re.compile(
        r'(?<![A-Za-z0-9_$.])(' +
        '|'.join(re.escape(q) for q in sorted(renamed_old, key=len, reverse=True)) +
        r')(?![A-Za-z0-9_$])'
    )

    residual = []
    for java_file in target_root.rglob("*.java"):
        rel = java_file.relative_to(target_root).as_posix()
        try:
            content = java_file.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        allowed = allowed_by_file.get(rel, set())
        seen = set()
        for m in pattern.finditer(content):
            qn = m.group(1)
            if qn in seen or qn in allowed:
                continue
            seen.add(qn)
            line_no = content.count("\n", 0, m.start()) + 1
            residual.append({"file": rel, "oldQualifiedName": qn, "line": line_no})

    return {"total": len(residual), "detail": residual[:20]}


def merge_entries(items: list) -> dict:
    """合并同一源文件内多个类条目的 intra/inter 依赖。"""
    merged = deepcopy(items[0][1])

    dep_keys, exts_keys = set(), set()
    deps, exts = [], []
    inter_deps, inter_exts = {}, set()
    for _, entry in items:
        for d in entry.get("intra", {}).get("deps", []):
            k = (d["oldQualifiedName"], d["newQualifiedName"])
            if k not in dep_keys:
                dep_keys.add(k)
                deps.append(d)
        for x in entry.get("intra", {}).get("exts", []):
            k = (x["oldQualifiedName"], x["newQualifiedName"])
            if k not in exts_keys:
                exts_keys.add(k)
                exts.append(x)
        inter = entry.get("inter", {}) or {}
        if isinstance(inter.get("deps"), dict):
            inter_deps.update(inter["deps"])
        for x in inter.get("exts", []) or []:
            inter_exts.add(x)

    merged["intra"] = {"deps": deps, "exts": exts}
    merged["inter"] = {"deps": inter_deps, "exts": sorted(inter_exts)}
    return merged


def main():
    if len(sys.argv) != 5:
        print(json.dumps({
            "status": "failed",
            "reason": "invalid_args",
            "details": "Usage: batch_migrate.py <mappingFile> <projectRoot> <targetServicesRoot> <resultDir>"
        }, ensure_ascii=False))
        sys.exit(2)

    mapping_file = Path(sys.argv[1])
    project_root = Path(sys.argv[2])
    target_root = Path(sys.argv[3])
    result_dir = Path(sys.argv[4])

    if not mapping_file.exists():
        print(json.dumps({
            "status": "failed",
            "reason": "mapping_file_not_found",
            "details": str(mapping_file)
        }, ensure_ascii=False))
        sys.exit(3)

    with mapping_file.open("r", encoding="utf-8") as f:
        data = json.load(f)

    # G3 上下文：原包 -> {简单类名: 原全限定名}（仅共享库类）
    shared_by_pkg = {}
    for entry in data.values():
        if entry.get("newServiceName") != "common":
            continue
        old_qn = entry["old"]["qualifiedName"]
        pkg = extract_package_from_qn(old_qn)
        shared_by_pkg.setdefault(pkg, {})[old_qn.rsplit(".", 1)[-1]] = old_qn

    # G2：按源文件分组（一个文件多个类只迁移一次；路径统一为正斜杠）
    groups = {}
    for key, entry in data.items():
        old_fp = (entry.get("old", {}).get("filePath", "") or "").replace("\\", "/")
        groups.setdefault(old_fp, []).append((key, entry))

    total = len(data)
    succeeded = failed = 0
    failures = []
    result_dir.mkdir(parents=True, exist_ok=True)
    group_stats = {"sourceFileGroups": len(groups), "multiClassFiles": 0, "multiServiceFiles": []}

    def write_result(key: str, payload: dict):
        with (result_dir / f"{safe_name(key)}.result.json").open("w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)

    for old_fp, items in groups.items():
        if len(items) > 1:
            group_stats["multiClassFiles"] += 1

        services = {e.get("newServiceName") for _, e in items}
        if len(services) > 1:
            detail = f"source file contains classes mapped to multiple services: {sorted(s for s in services if s)}"
            group_stats["multiServiceFiles"].append({"filePath": old_fp, "services": sorted(s for s in services if s)})
            print(f"[batch_migrate] 警告: {old_fp} 的多类被划分到不同服务，已跳过（需人工拆分）", file=sys.stderr)
            for key, _entry in items:
                write_result(key, {
                    "status": "failed",
                    "qualifiedName": key,
                    "reason": "file_multi_service_split_unsupported",
                    "details": detail
                })
                failures.append({"qualifiedName": key, "reason": "file_multi_service_split_unsupported"})
                failed += 1
            continue

        service_name = items[0][1].get("newServiceName")
        merged = merge_entries(items)
        if len(items) > 1:
            # 多类同文件：目标文件名沿用原源文件名（
            # 避免使用某个类派生的 filePath 导致原文件丢失/错名）
            base_name = Path(old_fp).name
            new_pkg = extract_package_from_qn(merged["new"]["qualifiedName"])
            merged["new"]["filePath"] = "src/main/java/" + new_pkg.replace(".", "/") + "/" + base_name
        try:
            base = migrate_file(merged, old_fp, service_name, project_root, target_root, shared_by_pkg)
        except Exception as e:
            for key, _entry in items:
                write_result(key, {
                    "status": "failed",
                    "qualifiedName": key,
                    "reason": "migration_error",
                    "details": str(e)
                })
                failures.append({"qualifiedName": key, "reason": "migration_error"})
                failed += 1
            continue

        for key, entry in items:
            payload = dict(base)
            payload["qualifiedName"] = key
            payload["newQualifiedName"] = entry.get("new", {}).get("qualifiedName")
            write_result(key, payload)
        succeeded += len(items)

    residual = residual_reference_check(data, target_root)
    if residual["total"] > 0:
        print(f"[batch_migrate] 警告: 检测到 {residual['total']} 处残留旧包引用"
              f"（不在预期跨服务依赖清单内，多为静态分析漏检，需人工/重构阶段复核）",
              file=sys.stderr)
        for item in residual["detail"]:
            print(f"  - {item['file']}:{item['line']} -> {item['oldQualifiedName']}",
                  file=sys.stderr)

    print(json.dumps({
        "status": "success" if failed == 0 else "partial_success",
        "total": total,
        "succeeded": succeeded,
        "failed": failed,
        "failures": failures[:20],
        "groupStats": group_stats,
        "residualReferences": residual,
        "resultDir": str(result_dir)
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
