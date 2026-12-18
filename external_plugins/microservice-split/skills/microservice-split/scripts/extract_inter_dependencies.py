#!/usr/bin/env python3
"""
从 classInfoNew.json 提取跨服务依赖列表，生成 inter_dependencies.json

输入:
  - classInfoNew.json: 迁移映射文件

输出:
  - inter_dependencies.json: 跨服务依赖对列表，格式与 cross-service-refactoring skill 兼容

用法:
  python extract_inter_dependencies.py <classInfoNew.json> <outputPath>
"""

import json
import sys
from pathlib import Path

# Force UTF-8 console output on Windows (GBK console would fail on Chinese/unicode output)
import io as _io
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8" and hasattr(sys.stdout, "buffer"):
    sys.stdout = _io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
if sys.stderr.encoding and sys.stderr.encoding.lower() != "utf-8" and hasattr(sys.stderr, "buffer"):
    sys.stderr = _io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")


def main():
    if len(sys.argv) != 3:
        print(json.dumps({
            "status": "failed",
            "reason": "invalid_args",
            "details": "Usage: extract_inter_dependencies.py <classInfoNew.json> <outputPath>"
        }, ensure_ascii=False))
        sys.exit(2)

    mapping_path = Path(sys.argv[1])
    output_path = Path(sys.argv[2])

    if not mapping_path.exists():
        print(json.dumps({
            "status": "failed",
            "reason": "mapping_file_not_found",
            "details": str(mapping_path)
        }, ensure_ascii=False))
        sys.exit(3)

    with mapping_path.open("r", encoding="utf-8") as f:
        mapping = json.load(f)

    # 构建 newQualifiedName -> entry 索引
    new_qn_index = {}
    for qn, entry in mapping.items():
        new_qn = entry.get("new", {}).get("qualifiedName", "")
        if new_qn:
            new_qn_index[new_qn] = entry

    # 提取所有跨服务依赖
    inter_deps = []
    filtered = {"unresolved": set(), "shared": set(), "sharedCaller": set()}

    for qn, entry in mapping.items():
        caller_new = entry.get("new", {})
        caller_new_qn = caller_new.get("qualifiedName", "")
        caller_new_fp = caller_new.get("filePath", "")
        inter = entry.get("inter", {})

        # 共享库（common）不能依赖业务服务：这些依赖无法通过 Feign 解决，
        # 必须在 A-5 门禁处理（纳入共享库或调整划分），此处不生成重构任务。
        if entry.get("newServiceName") == "common":
            for callee_new_qn in (inter.get("deps", {}) or {}).keys():
                filtered["sharedCaller"].add(f"{caller_new_qn}=>{callee_new_qn}")
            for ext_new_qn in inter.get("exts", []) or []:
                filtered["sharedCaller"].add(f"{caller_new_qn}=>{ext_new_qn}")
            continue

        # 处理 inter.deps (跨服务调用依赖)
        deps = inter.get("deps", {})
        if isinstance(deps, dict):
            for callee_new_qn, references in deps.items():
                callee_entry = new_qn_index.get(callee_new_qn)
                # 过滤：内嵌/成员类型、映射中不存在、共享库类型（可经 common 解析）
                if callee_entry is None or "$" in callee_new_qn:
                    filtered["unresolved"].add(callee_new_qn)
                    continue
                if callee_entry.get("newServiceName") == "common":
                    filtered["shared"].add(callee_new_qn)
                    continue
                callee_new_fp = callee_entry.get("new", {}).get("filePath", "")
                if not callee_new_fp:
                    filtered["unresolved"].add(callee_new_qn)
                    continue

                inter_deps.append({
                    "type": "dependency",
                    "caller": {
                        "newQualifiedName": caller_new_qn,
                        "newFilePath": caller_new_fp
                    },
                    "callee": {
                        "newQualifiedName": callee_new_qn,
                        "newFilePath": callee_new_fp
                    },
                    "references": references if isinstance(references, list) else []
                })

        # 处理 inter.exts (跨服务继承/实现依赖)
        exts = inter.get("exts", [])
        if isinstance(exts, list):
            for ext_new_qn in exts:
                if not ext_new_qn:
                    continue
                ext_entry = new_qn_index.get(ext_new_qn)
                if ext_entry is None or "$" in ext_new_qn:
                    filtered["unresolved"].add(ext_new_qn)
                    continue
                if ext_entry.get("newServiceName") == "common":
                    filtered["shared"].add(ext_new_qn)
                    continue
                ext_new_fp = ext_entry.get("new", {}).get("filePath", "")
                if not ext_new_fp:
                    filtered["unresolved"].add(ext_new_qn)
                    continue

                inter_deps.append({
                    "type": "extends",
                    "caller": {
                        "newQualifiedName": caller_new_qn,
                        "newFilePath": caller_new_fp
                    },
                    "callee": {
                        "newQualifiedName": ext_new_qn,
                        "newFilePath": ext_new_fp
                    },
                    "references": []
                })

    # 去重
    seen = set()
    unique_deps = []
    for dep in inter_deps:
        key = (dep["type"], dep["caller"]["newQualifiedName"], dep["callee"]["newQualifiedName"])
        if key not in seen:
            seen.add(key)
            unique_deps.append(dep)

    # 写入输出
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as f:
        json.dump(unique_deps, f, ensure_ascii=False, indent=2)

    # 统计摘要
    dep_count = sum(1 for d in unique_deps if d["type"] == "dependency")
    ext_count = sum(1 for d in unique_deps if d["type"] == "extends")

    print(json.dumps({
        "status": "success",
        "totalInterDependencies": len(unique_deps),
        "dependencyCount": dep_count,
        "extendsCount": ext_count,
        "filteredUnresolved": len(filtered["unresolved"]),
        "filteredShared": len(filtered["shared"]),
        "filteredSharedCaller": len(filtered["sharedCaller"]),
        "filteredSamples": {
            "unresolved": sorted(filtered["unresolved"])[:10],
            "shared": sorted(filtered["shared"])[:10],
            "sharedCaller": sorted(filtered["sharedCaller"])[:10]
        },
        "outputPath": str(output_path)
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
