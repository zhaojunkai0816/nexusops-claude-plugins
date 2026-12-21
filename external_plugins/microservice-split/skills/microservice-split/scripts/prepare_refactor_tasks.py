#!/usr/bin/env python3
"""
跨服务重构任务准备脚本。

功能：
  1. 分类所有跨服务依赖类型
  2. 高置信度的简单类型（utility/enum/constants/exception）由脚本机械处理，零 token
  3. 其余类型（dto/entity/inheritance/service/mapper/config/unknown）生成任务文件，交给 subagent 读源码后自主判断策略

用法:
  python prepare_refactor_tasks.py <interDepsFile> <targetProjectRoot> <serviceConfigPath> <taskDir>

输出:
  - 机械类型：直接修改目标项目文件 + 写入 task_<i>.result.json
  - subagent 类型：写入 task_<i>.json（供 subagent 读取）
  - stdout：汇总 JSON（含 subagentTasks 索引列表）
"""

import json, sys, os, re
from pathlib import Path
from collections import defaultdict

# Force UTF-8 console output on Windows (GBK console would fail on Chinese/unicode output)
import io as _io
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8" and hasattr(sys.stdout, "buffer"):
    sys.stdout = _io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
if sys.stderr.encoding and sys.stderr.encoding.lower() != "utf-8" and hasattr(sys.stderr, "buffer"):
    sys.stderr = _io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

# ── 工具函数 ──

def qn_class(qn): return qn.rsplit(".", 1)[-1] if "." in qn else qn
def qn_pkg(qn): return qn.rsplit(".", 1)[0] if "." in qn else ""
def qn_to_fp(qn): return "src/main/java/" + qn.replace(".", "/") + ".java"
def norm_path(p): return (p or "").replace("\\", "/")

def resolve_service(qn, services):
    best, best_len = (None, None), 0
    for name, info in services.items():
        bp = info.get("basePackage", "")
        if qn.startswith(bp + ".") and len(bp) > best_len:
            best, best_len = (name, bp), len(bp)
    return best

def read_source(p):
    if p.exists():
        try: return p.read_text(encoding="utf-8")
        except: pass
    return ""

def write_file(p, content):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")

# ── 依赖分类 ──

def classify(task, callee_content):
    """分类依赖类型。返回类型字符串。"""
    if task.get("type") == "extends":
        return "inheritance"
    callee = qn_class(task["callee"]["newQualifiedName"]).lower()

    # 通过源码确认 enum
    if callee_content and re.search(r'\benum\s+', callee_content):
        return "enum"

    # 通用规则：接口/抽象类且声明了方法 → 服务/数据访问接口
    # （必须早于名称模式，避免 *ConfigService 等被误判为配置类）
    is_interface = bool(callee_content and re.search(r'\b(?:interface|abstract\s+class)\s+\w+', callee_content))
    has_methods = bool(callee_content and re.search(r'\b\w+\s*\([^;{)]*\)\s*;', callee_content))
    if is_interface and has_methods:
        if any(k in callee for k in ["mapper", "repository", "repo", "dao"]):
            return "mapper_or_repository"
        return "service_interface"

    # 类名模式匹配
    for kw in ["util","utils","helper","tool","converter"]:
        if kw in callee: return "utility"
    for kw in ["constant","constants","const"]:
        if kw in callee: return "constants"
    if callee.endswith("exception") or callee.endswith("error"):
        return "exception_type"
    for kw in ["config","configuration","properties","setting"]:
        if kw in callee:
            if callee_content and re.search(r'@(Configuration|ConfigurationProperties)\b', callee_content):
                return "config_or_properties"
            if not has_methods:
                return "config_or_properties"
    for kw in ["dto","vo","request","response","param","form","query","result","bo","info","detail","summary"]:
        if kw in callee: return "dto_or_vo"
    if any(callee.endswith(k) for k in ["entity","do","po"]):
        return "entity"
    if callee_content and re.search(r'@(Entity|Table|TableName)\b', callee_content):
        return "entity"
    for kw in ["mapper","repository","repo","dao"]:
        if kw in callee: return "mapper_or_repository"
    if "serviceimpl" in callee or (callee.endswith("impl") and "service" in callee):
        return "service_impl"
    if "service" in callee:
        return "service_interface"
    return "unknown"

# 高置信度机械类型：类名完全匹配 + 策略固定为 localize，不需要 AI 判断
MECHANICAL = {"utility", "enum", "constants", "exception_type"}

# ── 机械策略执行（仅 localize）──

def do_localize(idx, task, dep_type, callee_content, callee_cls,
                caller_svc, caller_bp, target_root, generated):
    """将 callee 复制到 caller 服务的 common 包下。"""
    callee_qn = task["callee"]["newQualifiedName"]
    gen_key = (callee_qn, caller_svc)

    local_pkg = caller_bp + ".common"
    local_qn = local_pkg + "." + callee_cls
    local_fp = qn_to_fp(local_qn)

    new_files = []
    if gen_key not in generated:
        content = callee_content
        old_pkg = qn_pkg(callee_qn)
        if old_pkg:
            content = re.sub(r'^(\s*package\s+)' + re.escape(old_pkg) + r'\s*;',
                             r'\1' + local_pkg + ';', content, count=1, flags=re.MULTILINE)
        write_file(target_root / caller_svc / local_fp, content)
        generated[gen_key] = local_qn
        new_files.append(caller_svc + "/" + local_fp)

    local_qn = generated[gen_key]

    # 更新 caller import
    caller_fp = norm_path(task["caller"].get("newFilePath") or qn_to_fp(task["caller"]["newQualifiedName"]))
    caller_path = target_root / caller_svc / caller_fp
    files_mod = []
    if caller_path.exists():
        c = caller_path.read_text(encoding="utf-8")
        old_imp = f"import {callee_qn};"
        new_imp = f"import {local_qn};"
        if old_imp in c:
            c = c.replace(old_imp, new_imp)
            caller_path.write_text(c, encoding="utf-8")
            files_mod.append(caller_svc + "/" + caller_fp)
        elif callee_qn in c:
            c = c.replace(callee_qn, local_qn)
            caller_path.write_text(c, encoding="utf-8")
            files_mod.append(caller_svc + "/" + caller_fp)

    return {
        "status": "success", "taskIndex": idx,
        "callerQualifiedName": task["caller"]["newQualifiedName"],
        "calleeQualifiedName": callee_qn,
        "dependencyType": dep_type, "selectedStrategy": "localize",
        "filesModified": files_mod, "newFiles": new_files, "manualReviewItems": []
    }

# ── subagent 任务文件生成（通用格式）──

def write_subagent_task(idx, task, dep_type, caller_svc, caller_bp,
                        callee_svc, callee_bp, services, task_dir, tech_stack=None):
    """生成通用任务文件，subagent 读源码后自行选择策略。"""
    callee_info = services.get(callee_svc or "", {})
    task_data = {
        "taskIndex": idx,
        "dependencyType": dep_type,       # hint，供 agent 参考
        "type": task.get("type", "dependency"),  # dependency 或 extends
        "techStack": tech_stack or {},
        "caller": {
            "qualifiedName": task["caller"]["newQualifiedName"],
            "serviceName": caller_svc,
            "basePackage": caller_bp,
            "filePath": caller_svc + "/" + norm_path(task["caller"].get("newFilePath") or
                        qn_to_fp(task["caller"]["newQualifiedName"]))
        },
        "callee": {
            "qualifiedName": task["callee"]["newQualifiedName"],
            "serviceName": callee_svc or "unknown",
            "basePackage": callee_bp or "",
            "filePath": (callee_svc or "unknown") + "/" + norm_path(task["callee"].get("newFilePath") or
                        qn_to_fp(task["callee"]["newQualifiedName"])),
            "serviceUrl": callee_info.get("url", "http://localhost:8080")
        },
        "references": task.get("references", [])
    }
    fp = task_dir / f"task_{idx}.json"
    with fp.open("w", encoding="utf-8") as f:
        json.dump(task_data, f, ensure_ascii=False, indent=2)

# ── 主流程 ──

def main():
    if len(sys.argv) != 5:
        print(json.dumps({"status":"failed","reason":"Usage: prepare_refactor_tasks.py <interDeps> <targetRoot> <serviceConfig> <taskDir>"}))
        sys.exit(2)

    inter_file = Path(sys.argv[1])
    target_root = Path(sys.argv[2])
    config_path = Path(sys.argv[3])
    task_dir = Path(sys.argv[4])
    task_dir.mkdir(parents=True, exist_ok=True)

    # 清理同目录中上一轮的任务与结果，避免多轮产物混用
    cleaned_stale = 0
    for pattern in ("task_*.json", "task_*.result.json"):
        for p in task_dir.glob(pattern):
            p.unlink()
            cleaned_stale += 1
    waves_file = task_dir.parent / "refactor-waves.json"
    if waves_file.exists():
        waves_file.unlink()
        cleaned_stale += 1

    with inter_file.open("r", encoding="utf-8") as f:
        tasks = json.load(f)
    if isinstance(tasks, dict): tasks = tasks.get("tasks", [])

    with config_path.open("r", encoding="utf-8") as f:
        config = json.load(f)
    services = config.get("services", {})
    tech_stack = config.get("techStack", {})

    generated = {}
    script_ok, script_partial, script_fail = 0, 0, 0
    subagent_indices = []
    type_counts = defaultdict(int)
    prefiltered = 0

    for i, task in enumerate(tasks):
        caller_qn = task["caller"]["newQualifiedName"]
        callee_qn = task["callee"]["newQualifiedName"]
        caller_svc, caller_bp = resolve_service(caller_qn, services)
        callee_svc, callee_bp = resolve_service(callee_qn, services)

        if not caller_svc:
            r = {"status":"failed","taskIndex":i,"reason":"cannot resolve caller service",
                 "callerQualifiedName":caller_qn,"calleeQualifiedName":callee_qn,
                 "dependencyType":"unknown","selectedStrategy":"none",
                 "filesModified":[],"newFiles":[],"manualReviewItems":[]}
            with (task_dir / f"task_{i}.result.json").open("w", encoding="utf-8") as f:
                json.dump(r, f, ensure_ascii=False, indent=2)
            script_fail += 1
            continue

        # 读取 callee 源码
        callee_fp = norm_path(task["callee"].get("newFilePath") or qn_to_fp(callee_qn))
        callee_content = ""
        if callee_svc:
            callee_content = read_source(target_root / callee_svc / callee_fp)
        if not callee_content and callee_svc:
            callee_content = read_source(target_root / callee_svc / qn_to_fp(callee_qn))

        dep_type = classify(task, callee_content)
        type_counts[dep_type] += 1

        # 前置过滤：callee 无法解析（内嵌/成员类型、文件缺失、共享库类型）→ skip，不生成 subagent 任务
        if not callee_svc or (not callee_content and dep_type == "unknown"):
            reason = ("callee service unresolved" if not callee_svc
                      else "callee file not found (inner/member type or shared-library type)")
            r = {"status": "success", "taskIndex": i, "dependencyType": dep_type,
                 "selectedStrategy": "skip", "filesModified": [], "newFiles": [],
                 "manualReviewItems": [reason]}
            with (task_dir / f"task_{i}.result.json").open("w", encoding="utf-8") as f:
                json.dump(r, f, ensure_ascii=False, indent=2)
            prefiltered += 1
            continue

        # 高置信度机械类型：脚本直接 localize
        if dep_type in MECHANICAL and callee_content:
            r = do_localize(i, task, dep_type, callee_content, qn_class(callee_qn),
                            caller_svc, caller_bp, target_root, generated)
            with (task_dir / f"task_{i}.result.json").open("w", encoding="utf-8") as f:
                json.dump(r, f, ensure_ascii=False, indent=2)
            script_ok += 1

        # 其余所有类型：生成任务文件交给 subagent
        else:
            write_subagent_task(i, task, dep_type, caller_svc, caller_bp,
                                callee_svc, callee_bp, services, task_dir, tech_stack)
            subagent_indices.append(i)

        if (i+1) % 50 == 0:
            print(f"  Processed {i+1}/{len(tasks)}", file=sys.stderr)

    summary = {
        "status": "success",
        "total": len(tasks),
        "scriptHandled": script_ok + script_partial + script_fail,
        "scriptSuccess": script_ok,
        "scriptPartial": script_partial,
        "scriptFailed": script_fail,
        "needsSubagent": len(subagent_indices),
        "subagentTasks": subagent_indices,
        "prefilteredSkipped": prefiltered,
        "cleanedStaleArtifacts": cleaned_stale,
        "dependencyTypes": dict(type_counts),
        "taskDir": str(task_dir)
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
