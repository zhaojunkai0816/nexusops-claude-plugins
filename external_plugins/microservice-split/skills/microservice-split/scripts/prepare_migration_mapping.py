#!/usr/bin/env python3
"""
从 sum_microservice.json + classInfo.json 生成迁移映射文件 classInfoNew.json

输入:
  - classInfo.json: 静态依赖分析结果
  - sum_microservice.json: 微服务划分方案 (subsystemName -> [filePaths])
  - manifest.json: 微服务清单 (包含 serviceName, basePackage 等)
  - outputPath: 输出文件路径

输出:
  - classInfoNew.json: 每个类的迁移映射，包含 old/new 路径、同服务/跨服务依赖

用法:
  python prepare_migration_mapping.py <classInfo.json> <sum_microservice.json> <manifest.json> <outputPath>
"""

import json
import sys
import os
import re
from pathlib import Path

# Force UTF-8 console output on Windows (GBK console would fail on Chinese/unicode output)
import io as _io
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8" and hasattr(sys.stdout, "buffer"):
    sys.stdout = _io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
if sys.stderr.encoding and sys.stderr.encoding.lower() != "utf-8" and hasattr(sys.stderr, "buffer"):
    sys.stderr = _io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")


def normalize_service_name(subsystem_name: str, manifest_services: list) -> str | None:
    """
    将 sum_microservice.json 中的 subsystem 名称映射到 manifest 中的 serviceName。
    支持中文名称和英文名称的模糊匹配。
    特殊处理: "__shared__" → "common" (共享库模块)
    """
    if not subsystem_name or subsystem_name.strip() == "":
        return None

    # Special key for shared framework classes → common library module
    if subsystem_name.strip() == "__shared__":
        return "common"

    name_lower = subsystem_name.strip().lower()

    # 常见中英文映射
    CN_EN_MAP = {
        "用户": "user", "商品": "product", "goods": "product",
        "订单": "order", "购物车": "cart", "内容": "content",
        "支付": "payment", "通知": "notification", "系统": "system",
        "公共": "common", "基础": "common", "认证": "auth",
    }

    for svc in manifest_services:
        svc_name = svc["serviceName"].lower()
        # 精确匹配
        if name_lower == svc_name:
            return svc["serviceName"]
        # 英文名匹配 (e.g. "UserService" -> "user-service")
        if name_lower.replace("service", "").replace("-", "").replace("_", "") == \
           svc_name.replace("-service", "").replace("-", ""):
            return svc["serviceName"]

    # 中文名模糊匹配
    for cn, en in CN_EN_MAP.items():
        if cn in name_lower:
            for svc in manifest_services:
                if en in svc["serviceName"].lower():
                    return svc["serviceName"]

    return None


def qualified_name_from_filepath(file_path: str, source_root: str) -> str | None:
    """从文件路径推断全限定名"""
    # 标准化路径
    fp = file_path.replace("\\", "/")
    sr = source_root.replace("\\", "/")

    # 去掉源目录前缀
    if sr and fp.startswith(sr):
        fp = fp[len(sr):]
    if fp.startswith("/"):
        fp = fp[1:]

    # 匹配 src/main/java/ 之后的部分
    match = re.search(r"src/main/java/(.+)\.java$", fp)
    if match:
        return match.group(1).replace("/", ".")
    return None


def compute_new_qualified_name(old_qn: str, old_base_package: str, new_base_package: str) -> str:
    """计算新的全限定名: 将 old_base_package 前缀替换为 new_base_package"""
    if old_qn.startswith(old_base_package + "."):
        suffix = old_qn[len(old_base_package) + 1:]
        return new_base_package + "." + suffix
    # 如果不匹配，直接放到 new_base_package 下
    parts = old_qn.rsplit(".", 1)
    return new_base_package + "." + parts[-1] if len(parts) > 1 else new_base_package + "." + old_qn


def compute_file_path_from_qn(qn: str) -> str:
    """从全限定名计算文件路径"""
    return "src/main/java/" + qn.replace(".", "/") + ".java"


def normalize_shared_relpath(file_path: str) -> str:
    """
    共享类路径归一化：多模块项目中 classInfo 的 filePath 带模块前缀
    （如 ruoyi-common/src/main/java/...），共享类需落到 common/src/main/java/...。
    截取 src/main/java/ 之后的相对路径；不含该段时原样返回。
    """
    fp = (file_path or "").replace("\\", "/")
    marker = "src/main/java/"
    idx = fp.find(marker)
    if idx >= 0:
        return marker + fp[idx + len(marker):]
    return fp


def detect_base_package(class_info: dict) -> str:
    """从 classInfo 中检测项目的公共基础包名"""
    qns = list(class_info.keys())
    if not qns:
        return "com.example"

    # 找到所有全限定名的公共前缀
    parts_list = [qn.split(".") for qn in qns]
    min_len = min(len(p) for p in parts_list)

    common = []
    for i in range(min_len):
        vals = set(p[i] for p in parts_list)
        if len(vals) == 1:
            common.append(vals.pop())
        else:
            break

    if len(common) >= 2:
        return ".".join(common)
    return ".".join(parts_list[0][:2]) if len(parts_list[0]) >= 2 else qns[0].rsplit(".", 1)[0]


def main():
    if len(sys.argv) != 5:
        print(json.dumps({
            "status": "failed",
            "reason": "invalid_args",
            "details": "Usage: prepare_migration_mapping.py <classInfo.json> <sum_microservice.json> <manifest.json> <outputPath>"
        }, ensure_ascii=False))
        sys.exit(2)

    class_info_path = Path(sys.argv[1])
    sum_micro_path = Path(sys.argv[2])
    manifest_path = Path(sys.argv[3])
    output_path = Path(sys.argv[4])

    # 加载文件
    for p, name in [(class_info_path, "classInfo"), (sum_micro_path, "sum_microservice"), (manifest_path, "manifest")]:
        if not p.exists():
            print(json.dumps({
                "status": "failed",
                "reason": f"{name}_not_found",
                "details": str(p)
            }, ensure_ascii=False))
            sys.exit(3)

    with class_info_path.open("r", encoding="utf-8") as f:
        class_info = json.load(f)
    with sum_micro_path.open("r", encoding="utf-8") as f:
        sum_micro = json.load(f)
    with manifest_path.open("r", encoding="utf-8") as f:
        manifest = json.load(f)

    manifest_services = manifest.get("services", [])
    old_base_package = detect_base_package(class_info)

    # 1. 构建 qualifiedName -> serviceName 映射
    qn_to_service = {}  # qualifiedName -> serviceName
    source_root = ""  # 从 sum_microservice 的文件路径中推断

    for subsystem_name, file_list in sum_micro.items():
        service_name = normalize_service_name(subsystem_name, manifest_services)
        if not service_name:
            continue  # 跳过未匹配的 (如空字符串键)

        for fp in file_list:
            # 从文件路径推断 qualifiedName
            qn = qualified_name_from_filepath(fp, "")
            if qn and qn in class_info:
                qn_to_service[qn] = service_name
            else:
                # 尝试用 classInfo 中的 filePath 匹配
                norm_fp = fp.replace("\\", "/")
                for ci_qn, ci_data in class_info.items():
                    ci_fp = ci_data.get("filePath", "").replace("\\", "/")
                    if norm_fp.endswith(ci_fp):
                        qn_to_service[ci_qn] = service_name
                        break

    # 2. 对 classInfo 中未匹配的类，尝试通过文件路径匹配
    for qn, ci_data in class_info.items():
        if qn in qn_to_service:
            continue
        ci_fp = ci_data.get("filePath", "").replace("\\", "/")
        for subsystem_name, file_list in sum_micro.items():
            service_name = normalize_service_name(subsystem_name, manifest_services)
            if not service_name:
                continue
            for fp in file_list:
                norm_fp = fp.replace("\\", "/")
                if norm_fp.endswith(ci_fp):
                    qn_to_service[qn] = service_name
                    break
            if qn in qn_to_service:
                break

    # 3. 构建 service -> basePackage 映射
    service_to_base = {svc["serviceName"]: svc["basePackage"] for svc in manifest_services}

    # 3.5 检测共享类（未分配到任何微服务但被其他服务中的类引用的公共类，如 BaseEntity）
    initially_unmatched = [qn for qn in class_info if qn not in qn_to_service]
    shared_classes = {}  # qn -> set of service_names

    # Check if __shared__ group exists (from algorithm_split with shared class detection)
    has_shared_group = any(v == "common" for v in qn_to_service.values())

    for qn in initially_unmatched:
        referencing_services = set()
        for other_qn, other_service in qn_to_service.items():
            other_data = class_info.get(other_qn, {})
            if qn in other_data.get("dependencies", {}):
                referencing_services.add(other_service)
            if qn in other_data.get("extendsAndImplements", []):
                referencing_services.add(other_service)
        if referencing_services:
            shared_classes[qn] = referencing_services

    # Determine shared class handling strategy:
    # - If __shared__ group exists from algorithm: shared classes go to "common" module
    #   with ORIGINAL package names (no renaming). Other services reference them via Maven dependency.
    # - If no __shared__ group: use old behavior (copy to each referencing service with renaming).
    use_common_module = has_shared_group

    if use_common_module:
        # Shared classes from __shared__ group: keep original package names, no renaming
        # They go to "common" module and are referenced by other services via Maven dependency
        shared_qn_map = {}  # (qn, service) -> new_qn (same as original for common module)
        for qn in shared_classes:
            shared_qn_map[(qn, "common")] = qn  # Keep original QN
        # Also handle any classes directly assigned to "common" via __shared__
        for qn, svc in qn_to_service.items():
            if svc == "common" and qn not in shared_classes:
                shared_classes[qn] = {"common"}
                shared_qn_map[(qn, "common")] = qn
    else:
        # Old behavior: copy to each referencing service with package renaming
        shared_qn_map = {}  # (qn, service) -> new_qn
        for qn, services in shared_classes.items():
            for svc in services:
                new_base = service_to_base.get(svc, old_base_package)
                shared_qn_map[(qn, svc)] = compute_new_qualified_name(qn, old_base_package, new_base)

    truly_unmatched = [qn for qn in initially_unmatched if qn not in shared_classes]

    # 4. 为每个类生成迁移映射
    result = {}

    # Determine the "common" module base package: use original package (no renaming)
    common_base_package = old_base_package  # Shared classes keep original package

    for qn, ci_data in class_info.items():
        service_name = qn_to_service.get(qn)
        if not service_name:
            continue  # 跳过未匹配的类（共享类在后面单独处理）

        # For classes assigned to "common" module: keep original package, no renaming
        if service_name == "common":
            new_qn = qn  # Keep original qualified name
            new_fp = normalize_shared_relpath(ci_data.get("filePath", ""))  # Strip module prefix
        else:
            new_base = service_to_base.get(service_name, old_base_package)
            new_qn = compute_new_qualified_name(qn, old_base_package, new_base)
            new_fp = compute_file_path_from_qn(new_qn)

        # 分类依赖（支持共享类识别）
        deps = ci_data.get("dependencies", {})
        exts = ci_data.get("extendsAndImplements", [])

        intra_deps = []
        intra_exts = []
        inter_deps = {}
        inter_exts = []

        for dep_qn, refs in deps.items():
            dep_service = qn_to_service.get(dep_qn)
            is_shared_intra = (dep_qn in shared_classes and service_name in shared_classes[dep_qn])
            # When using common module, shared classes are available to ALL services via Maven
            is_common_available = use_common_module and dep_qn in shared_classes

            if is_common_available:
                # Shared class in common module: treat as intra, keep original import
                intra_deps.append({
                    "oldQualifiedName": dep_qn,
                    "newQualifiedName": dep_qn  # Keep original - no renaming
                })
            elif is_shared_intra:
                # Old behavior: shared class copied to this service
                dep_new_qn = shared_qn_map.get((dep_qn, service_name), dep_qn)
                intra_deps.append({
                    "oldQualifiedName": dep_qn,
                    "newQualifiedName": dep_new_qn
                })
            elif dep_service and dep_service == service_name:
                dep_new_base = service_to_base.get(dep_service, old_base_package)
                dep_new_qn = compute_new_qualified_name(dep_qn, old_base_package, dep_new_base)
                intra_deps.append({
                    "oldQualifiedName": dep_qn,
                    "newQualifiedName": dep_new_qn
                })
            else:
                # 跨服务依赖或未匹配的依赖
                dep_new_base = service_to_base.get(dep_service, old_base_package) if dep_service else old_base_package
                dep_new_qn = compute_new_qualified_name(dep_qn, old_base_package, dep_new_base)
                inter_deps[dep_new_qn] = refs if isinstance(refs, list) else []

        for ext_qn in exts:
            ext_service = qn_to_service.get(ext_qn)
            is_shared_intra = (ext_qn in shared_classes and service_name in shared_classes[ext_qn])
            is_common_available = use_common_module and ext_qn in shared_classes

            if is_common_available:
                intra_exts.append({
                    "oldQualifiedName": ext_qn,
                    "newQualifiedName": ext_qn  # Keep original - no renaming
                })
            elif is_shared_intra:
                ext_new_qn = shared_qn_map.get((ext_qn, service_name), ext_qn)
                intra_exts.append({
                    "oldQualifiedName": ext_qn,
                    "newQualifiedName": ext_new_qn
                })
            elif ext_service and ext_service == service_name:
                ext_new_base = service_to_base.get(ext_service, old_base_package)
                ext_new_qn = compute_new_qualified_name(ext_qn, old_base_package, ext_new_base)
                intra_exts.append({
                    "oldQualifiedName": ext_qn,
                    "newQualifiedName": ext_new_qn
                })
            else:
                ext_new_base = service_to_base.get(ext_service, old_base_package) if ext_service else old_base_package
                ext_new_qn = compute_new_qualified_name(ext_qn, old_base_package, ext_new_base)
                inter_exts.append(ext_new_qn)

        result[qn] = {
            "old": {
                "qualifiedName": qn,
                "filePath": ci_data.get("filePath", "").replace("\\", "/"),
                "extendsAndImplements": exts
            },
            "new": {
                "qualifiedName": new_qn,
                "filePath": new_fp
            },
            "newServiceName": service_name,
            "intra": {
                "deps": intra_deps,
                "exts": intra_exts
            },
            "inter": {
                "deps": inter_deps,
                "exts": inter_exts
            }
        }

    # 4.5 为共享类生成迁移条目
    if use_common_module:
        # Common module strategy: shared classes go to "common" module with original package names
        for qn in shared_classes:
            ci_data = class_info.get(qn, {})
            new_qn = qn  # Keep original qualified name
            new_fp = normalize_shared_relpath(ci_data.get("filePath", ""))  # Strip module prefix

            # Classify shared class's own dependencies
            sc_deps = ci_data.get("dependencies", {})
            sc_exts = ci_data.get("extendsAndImplements", [])

            sc_intra_deps = []
            sc_intra_exts = []
            sc_inter_deps = {}
            sc_inter_exts = []

            for dep_qn, refs in sc_deps.items():
                dep_svc = qn_to_service.get(dep_qn)
                is_shared = dep_qn in shared_classes

                if is_shared:
                    # Shared class depends on another shared class: keep original
                    sc_intra_deps.append({"oldQualifiedName": dep_qn, "newQualifiedName": dep_qn})
                elif dep_svc and dep_svc == "common":
                    sc_intra_deps.append({"oldQualifiedName": dep_qn, "newQualifiedName": dep_qn})
                elif dep_svc:
                    dep_new_base = service_to_base.get(dep_svc, old_base_package)
                    dep_new_qn = compute_new_qualified_name(dep_qn, old_base_package, dep_new_base)
                    sc_inter_deps[dep_new_qn] = refs if isinstance(refs, list) else []
                else:
                    # Unmatched dependency: keep original
                    sc_intra_deps.append({"oldQualifiedName": dep_qn, "newQualifiedName": dep_qn})

            for ext_qn in sc_exts:
                ext_svc = qn_to_service.get(ext_qn)
                is_shared = ext_qn in shared_classes

                if is_shared:
                    sc_intra_exts.append({"oldQualifiedName": ext_qn, "newQualifiedName": ext_qn})
                elif ext_svc and ext_svc == "common":
                    sc_intra_exts.append({"oldQualifiedName": ext_qn, "newQualifiedName": ext_qn})
                elif ext_svc:
                    ext_new_base = service_to_base.get(ext_svc, old_base_package)
                    ext_new_qn = compute_new_qualified_name(ext_qn, old_base_package, ext_new_base)
                    sc_inter_exts.append(ext_new_qn)
                else:
                    sc_intra_exts.append({"oldQualifiedName": ext_qn, "newQualifiedName": ext_qn})

            result[qn] = {
                "old": {
                    "qualifiedName": qn,
                    "filePath": ci_data.get("filePath", "").replace("\\", "/"),
                    "extendsAndImplements": sc_exts
                },
                "new": {
                    "qualifiedName": new_qn,
                    "filePath": new_fp
                },
                "newServiceName": "common",
                "isSharedLibrary": True,
                "intra": {
                    "deps": sc_intra_deps,
                    "exts": sc_intra_exts
                },
                "inter": {
                    "deps": sc_inter_deps,
                    "exts": sc_inter_exts
                }
            }
    else:
        # Old behavior: copy shared class to each referencing service with package renaming
        for qn, services in shared_classes.items():
            ci_data = class_info[qn]
            for svc in services:
                new_base = service_to_base.get(svc, old_base_package)
                new_qn = compute_new_qualified_name(qn, old_base_package, new_base)
                new_fp = compute_file_path_from_qn(new_qn)

                # 分类共享类自身的依赖
                sc_deps = ci_data.get("dependencies", {})
                sc_exts = ci_data.get("extendsAndImplements", [])

                sc_intra_deps = []
                sc_intra_exts = []
                sc_inter_deps = {}
                sc_inter_exts = []

                for dep_qn, refs in sc_deps.items():
                    dep_svc = qn_to_service.get(dep_qn)
                    is_shared_intra = (dep_qn in shared_classes and svc in shared_classes[dep_qn])

                    if is_shared_intra:
                        dep_new_qn = shared_qn_map[(dep_qn, svc)]
                        sc_intra_deps.append({"oldQualifiedName": dep_qn, "newQualifiedName": dep_new_qn})
                    elif dep_svc and dep_svc == svc:
                        dep_new_base = service_to_base.get(dep_svc, old_base_package)
                        dep_new_qn = compute_new_qualified_name(dep_qn, old_base_package, dep_new_base)
                        sc_intra_deps.append({"oldQualifiedName": dep_qn, "newQualifiedName": dep_new_qn})
                    else:
                        dep_new_base = service_to_base.get(dep_svc, old_base_package) if dep_svc else old_base_package
                        dep_new_qn = compute_new_qualified_name(dep_qn, old_base_package, dep_new_base)
                        sc_inter_deps[dep_new_qn] = refs if isinstance(refs, list) else []

                for ext_qn in sc_exts:
                    ext_svc = qn_to_service.get(ext_qn)
                    is_shared_intra = (ext_qn in shared_classes and svc in shared_classes[ext_qn])

                    if is_shared_intra:
                        ext_new_qn = shared_qn_map[(ext_qn, svc)]
                        sc_intra_exts.append({"oldQualifiedName": ext_qn, "newQualifiedName": ext_new_qn})
                    elif ext_svc and ext_svc == svc:
                        ext_new_base = service_to_base.get(ext_svc, old_base_package)
                        ext_new_qn = compute_new_qualified_name(ext_qn, old_base_package, ext_new_base)
                        sc_intra_exts.append({"oldQualifiedName": ext_qn, "newQualifiedName": ext_new_qn})
                    else:
                        ext_new_base = service_to_base.get(ext_svc, old_base_package) if ext_svc else old_base_package
                        ext_new_qn = compute_new_qualified_name(ext_qn, old_base_package, ext_new_base)
                        sc_inter_exts.append(ext_new_qn)

                # 使用复合键 "原始QN@服务名" 避免键冲突（不使用 : 因为 Windows 文件名不允许）
                composite_key = f"{qn}@{svc}"
                result[composite_key] = {
                    "old": {
                        "qualifiedName": qn,
                        "filePath": ci_data.get("filePath", "").replace("\\", "/"),
                        "extendsAndImplements": sc_exts
                    },
                    "new": {
                        "qualifiedName": new_qn,
                        "filePath": new_fp
                    },
                    "newServiceName": svc,
                    "intra": {
                        "deps": sc_intra_deps,
                        "exts": sc_intra_exts
                    },
                    "inter": {
                        "deps": sc_inter_deps,
                        "exts": sc_inter_exts
                    }
                }

    # 5. 写入输出
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    regular_count = len([k for k in result if "@" not in k])
    shared_entry_count = len([k for k in result if "@" in k])

    print(json.dumps({
        "status": "success",
        "totalClasses": len(class_info),
        "mappedClasses": regular_count,
        "sharedClasses": len(shared_classes),
        "sharedClassList": list(shared_classes.keys()),
        "sharedEntries": shared_entry_count,
        "unmatchedClasses": len(truly_unmatched),
        "unmatchedList": truly_unmatched[:20],
        "totalEntries": len(result),
        "outputPath": str(output_path)
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
