#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Detect shared framework/infrastructure classes from an LLM-mode assignment
(sum_microservice.json) and move them into the "__shared__" group, so that the
microservice-reconstructor extracts them into the shared `common` library
module (same semantics as algorithm-mode splitting).

Rules (harm-driven + infrastructure-package markers):
  A. Unassigned class that is either referenced by an assigned class,
     or located in an infrastructure package -> __shared__.
  B. Assigned class located in an infrastructure package AND referenced by at
     least one class from a DIFFERENT service -> __shared__.
     (Pure business classes referenced across services are intentionally NOT
     moved here: they should become Feign calls or local DTOs during
     cross-service refactoring.)

Usage:
    uv run --project <SKILL_DIR> <SKILL_DIR>/scripts/extract_shared_classes.py <OUTPUT_DIR>

Effects:
  - Backs up the original file to sum_microservice.pre-shared.json (first run only)
  - Rewrites sum_microservice.json with a leading "__shared__" key
  - Writes shared_detection.json with the moved-class details
"""
import argparse
import io
import json
import os
import sys
import time
from collections import defaultdict

if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# Package segments that indicate framework / infrastructure code (case-insensitive).
INFRA_PACKAGE_MARKERS = {
    "common", "config", "base", "core", "infra", "framework", "support",
    "util", "utils", "security", "annotation", "aspect", "constant", "constants",
}


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def build_file_to_qname(class_info):
    out = {}
    for qname, info in class_info.items():
        fp = (info.get("filePath") or "").replace("\\", "/")
        if fp:
            out[fp] = qname
    return out


def match_qname(fp, f2q):
    """Match a sum_microservice file path to a classInfo qualified name (suffix match)."""
    nfp = (fp or "").replace("\\", "/")
    if nfp in f2q:
        return f2q[nfp]
    for k, q in f2q.items():
        if nfp.endswith(k) or k.endswith(nfp):
            return q
    return None


def is_infra_package(qname: str) -> bool:
    pkg = qname.rsplit(".", 1)[0] if "." in qname else ""
    return any(seg.lower() in INFRA_PACKAGE_MARKERS for seg in pkg.split(".") if seg)


def main():
    parser = argparse.ArgumentParser(
        description="Move shared framework/infrastructure classes into '__shared__'.")
    parser.add_argument("output_dir",
                        help="Output dir containing classInfo.json and sum_microservice.json")
    args = parser.parse_args()

    out_dir = os.path.abspath(args.output_dir)
    class_info_path = os.path.join(out_dir, "classInfo.json")
    sum_path = os.path.join(out_dir, "sum_microservice.json")
    for p in (class_info_path, sum_path):
        if not os.path.exists(p):
            print(f"Error: {p} not found. Run Phase 2 (extraction) and Phase 6 (belong) first.")
            sys.exit(1)

    class_info = load_json(class_info_path)
    sum_ms = load_json(sum_path)

    # 幂等合并：若已存在 __shared__（手工预置/重跑），作为候选集合并，而不是跳过
    existing_shared = list(sum_ms.get("__shared__", []))
    if existing_shared:
        print(f"[shared] 检测到已有 '__shared__'（{len(existing_shared)} 个文件），"
              f"将作为候选集合并（幂等模式）")

    f2q = build_file_to_qname(class_info)

    # class -> assigned service
    q2service = {}
    for svc, files in sum_ms.items():
        if not svc or svc == "__shared__":
            continue
        for fp in files:
            q = match_qname(fp, f2q)
            if q:
                q2service[q] = svc

    # referrer services per dependency target
    referrers = defaultdict(set)
    for qname, info in class_info.items():
        src_service = q2service.get(qname)
        if not src_service:
            continue
        deps = list(info.get("dependencies", [])) + list(info.get("extendsAndImplements", []))
        for dep in deps:
            if dep != qname and dep in class_info:
                referrers[dep].add(src_service)

    rule_a, rule_b = [], []
    for qname in class_info:
        svc = q2service.get(qname)
        ref_services = referrers.get(qname, set())
        infra = is_infra_package(qname)
        if svc is None:
            if ref_services or infra:
                rule_a.append(qname)
        else:
            external_services = ref_services - {svc}
            if infra and external_services:
                rule_b.append(qname)

    if not rule_a and not rule_b and not existing_shared:
        print("[shared] No shared classes detected. Nothing changed.")
        sys.exit(0)

    backup_path = os.path.join(out_dir, "sum_microservice.pre-shared.json")
    if os.path.exists(backup_path):
        ts = time.strftime("%Y%m%d-%H%M%S")
        backup_path = os.path.join(out_dir, f"sum_microservice.pre-shared.{ts}.json")
    with open(backup_path, "w", encoding="utf-8") as f:
        json.dump(sum_ms, f, ensure_ascii=False, indent=2)

    moved_qnames = set(rule_a) | set(rule_b)
    existing_set = set(existing_shared)
    moved_files, moved_seen, new_sum = list(existing_shared), set(existing_shared), {}
    for svc, files in sum_ms.items():
        if svc == "__shared__":
            continue
        keep = []
        for fp in files:
            q = match_qname(fp, f2q)
            if fp in existing_set or q in moved_qnames:
                if fp not in moved_seen:
                    moved_seen.add(fp)
                    moved_files.append(fp)
            else:
                keep.append(fp)
        if keep:
            new_sum[svc] = keep

    # G12：共享库反向依赖检测
    # 被移入共享库的类不应依赖仍留在业务服务中的类（common 不能依赖业务模块），
    # 否则迁移后 common 会编译失败或需要人工处理。此处只检测并告警，由门禁决定处理方式。
    shared_set = set(moved_qnames)
    reverse = []
    for qn in shared_set:
        info = class_info.get(qn, {})
        for dep in list(info.get("dependencies", [])) + list(info.get("extendsAndImplements", [])):
            dep_svc = q2service.get(dep)
            if dep_svc and dep_svc not in ("__shared__", "common") and dep not in shared_set:
                reverse.append({
                    "sharedClass": qn,
                    "dependsOn": dep,
                    "targetService": dep_svc,
                })

    final = {"__shared__": sorted(set(moved_files))}
    for svc, files in new_sum.items():
        if svc:  # services before the unmatched bucket
            final[svc] = files
    if "" in new_sum:
        final[""] = new_sum[""]

    with open(sum_path, "w", encoding="utf-8") as f:
        json.dump(final, f, ensure_ascii=False, indent=2)

    detail = {
        "rule_a_unassigned": sorted(rule_a),
        "rule_b_infra_cross_referenced": sorted(rule_b),
        "merged_from_existing": len(existing_shared),
        "moved_total": len(set(moved_files)),
        "reverse_dependencies": reverse,
        "final_distribution": {k or "(unmatched)": len(v) for k, v in final.items()},
        "backup": backup_path,
    }
    with open(os.path.join(out_dir, "shared_detection.json"), "w", encoding="utf-8") as f:
        json.dump(detail, f, ensure_ascii=False, indent=2)

    print("=" * 60)
    print(f"[shared] 检测完成: 共 {len(set(moved_files))} 个共享类 -> __shared__")
    print(f"  规则A（未归属：被引用或基建包）: {len(rule_a)} 个")
    for q in sorted(rule_a):
        print(f"      {q}")
    print(f"  规则B（基建包 且 被其他服务引用）: {len(rule_b)} 个")
    for q in sorted(rule_b):
        print(f"      {q}")
    print(f"  备份: {backup_path}")
    print(f"  明细: {os.path.join(out_dir, 'shared_detection.json')}")
    if reverse:
        print(f"  ⚠ 共享库反向依赖: {len(reverse)} 条（common 不能依赖业务服务，需在门禁处理）")
        for item in reverse[:10]:
            print(f"      {item['sharedClass'].split('.')[-1]} -> {item['dependsOn'].split('.')[-1]} ({item['targetService']})")
        print("      处理建议: 将被依赖类纳入 __shared__，或调整划分避免业务类被共享类引用")
    print("=" * 60)


if __name__ == "__main__":
    main()
