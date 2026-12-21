#!/usr/bin/env python3
"""
验证微服务项目结构完整性

检查每个微服务是否具备以下最小可运行结构:
  - pom.xml
  - Spring Boot 主启动类
  - application.yml / application.properties
  - 至少一个 Java 源文件

输入:
  - microserviceProjectPath: 微服务项目根目录
  - manifest.json: 微服务清单文件

输出:
  - 结构化验证报告 (JSON stdout)

用法:
  python validate_project_structure.py <microserviceProjectPath> <manifest.json>
"""

import json
import sys
import os
from pathlib import Path

# Force UTF-8 console output on Windows (GBK console would fail on Chinese/unicode output)
import io as _io
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8" and hasattr(sys.stdout, "buffer"):
    sys.stdout = _io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
if sys.stderr.encoding and sys.stderr.encoding.lower() != "utf-8" and hasattr(sys.stderr, "buffer"):
    sys.stderr = _io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")


def check_file_exists(base: Path, *candidates) -> tuple[bool, str]:
    """检查给定候选文件列表中是否至少有一个存在"""
    for c in candidates:
        fp = base / c
        if fp.exists():
            return True, str(c)
    return False, ""


def find_files_recursive(base: Path, pattern: str) -> list[str]:
    """递归查找匹配的文件"""
    results = []
    for fp in base.rglob(pattern):
        results.append(str(fp.relative_to(base)))
    return results


def check_spring_boot_main(service_dir: Path) -> tuple[bool, str]:
    """检查是否有 Spring Boot 主启动类"""
    java_dir = service_dir / "src" / "main" / "java"
    if not java_dir.exists():
        return False, ""

    for java_file in java_dir.rglob("*.java"):
        try:
            content = java_file.read_text(encoding="utf-8", errors="ignore")
            if "@SpringBootApplication" in content and "public static void main" in content:
                return True, str(java_file.relative_to(service_dir))
        except Exception:
            continue

    return False, ""


def check_feign_enabled(service_dir: Path) -> tuple[bool, str]:
    """检查是否启用了 Feign"""
    java_dir = service_dir / "src" / "main" / "java"
    if not java_dir.exists():
        return False, ""

    for java_file in java_dir.rglob("*.java"):
        try:
            content = java_file.read_text(encoding="utf-8", errors="ignore")
            if "@EnableFeignClients" in content:
                return True, str(java_file.relative_to(service_dir))
        except Exception:
            continue

    return False, ""


def check_feign_dependency(pom_path: Path) -> bool:
    """简单检查 pom.xml 中是否有 openfeign 依赖"""
    if not pom_path.exists():
        return False
    try:
        content = pom_path.read_text(encoding="utf-8", errors="ignore")
        return "openfeign" in content.lower() or "spring-cloud-starter-openfeign" in content
    except Exception:
        return False


def main():
    if len(sys.argv) != 3:
        print(json.dumps({
            "status": "failed",
            "reason": "invalid_args",
            "details": "Usage: validate_project_structure.py <microserviceProjectPath> <manifest.json>"
        }, ensure_ascii=False))
        sys.exit(2)

    project_path = Path(sys.argv[1])
    manifest_path = Path(sys.argv[2])

    if not project_path.exists():
        print(json.dumps({
            "status": "failed",
            "reason": "project_path_not_found",
            "details": str(project_path)
        }, ensure_ascii=False))
        sys.exit(3)

    if not manifest_path.exists():
        print(json.dumps({
            "status": "failed",
            "reason": "manifest_not_found",
            "details": str(manifest_path)
        }, ensure_ascii=False))
        sys.exit(3)

    with manifest_path.open("r", encoding="utf-8") as f:
        manifest = json.load(f)

    services = manifest.get("services", [])
    report = {
        "status": "success",
        "totalServices": len(services),
        "validServices": 0,
        "issues": [],
        "serviceReports": []
    }

    for svc in services:
        service_name = svc["serviceName"]
        service_dir = project_path / service_name

        svc_report = {
            "serviceName": service_name,
            "exists": service_dir.exists(),
            "checks": {}
        }

        if not service_dir.exists():
            svc_report["checks"]["directory"] = {"passed": False, "detail": "Service directory does not exist"}
            report["issues"].append(f"{service_name}: 服务目录不存在")
            report["serviceReports"].append(svc_report)
            continue

        # 1. 检查 pom.xml
        pom_exists, _ = check_file_exists(service_dir, "pom.xml")
        svc_report["checks"]["pom"] = {"passed": pom_exists}
        if not pom_exists:
            report["issues"].append(f"{service_name}: 缺少 pom.xml")

        # 共享库模块（common / port==0）：按库模块校验，不要求启动类与配置
        is_library = service_name == "common" or svc.get("port", -1) == 0
        if is_library:
            java_files = find_files_recursive(service_dir / "src" / "main" / "java", "*.java")
            svc_report["type"] = "library"
            svc_report["checks"]["mainClass"] = {"passed": True, "skipped": "library module"}
            svc_report["checks"]["config"] = {"passed": True, "skipped": "library module"}
            svc_report["checks"]["javaFiles"] = {"passed": len(java_files) > 0, "count": len(java_files)}
            svc_report["checks"]["feign"] = {"dependency": False, "enableAnnotation": False,
                                             "enableFile": "", "skipped": "library module"}
            svc_report["checks"]["feignClients"] = {"count": 0, "files": []}
            if not java_files:
                report["issues"].append(f"{service_name}: 共享库没有 Java 源文件")
            svc_report["valid"] = pom_exists and len(java_files) > 0
            if svc_report["valid"]:
                report["validServices"] += 1
            report["serviceReports"].append(svc_report)
            continue

        # 2. 检查主启动类
        main_exists, main_file = check_spring_boot_main(service_dir)
        svc_report["checks"]["mainClass"] = {"passed": main_exists, "file": main_file}
        if not main_exists:
            report["issues"].append(f"{service_name}: 缺少 Spring Boot 主启动类")

        # 3. 检查配置文件
        config_exists, config_file = check_file_exists(
            service_dir / "src" / "main" / "resources",
            "application.yml", "application.yaml", "application.properties"
        )
        svc_report["checks"]["config"] = {"passed": config_exists, "file": config_file}
        if not config_exists:
            report["issues"].append(f"{service_name}: 缺少配置文件")

        # 4. 检查是否有 Java 源文件
        java_files = find_files_recursive(service_dir / "src" / "main" / "java", "*.java")
        svc_report["checks"]["javaFiles"] = {
            "passed": len(java_files) > 0,
            "count": len(java_files)
        }
        if not java_files:
            report["issues"].append(f"{service_name}: 没有 Java 源文件")

        # 5. 检查 Feign 配置
        has_feign_dep = check_feign_dependency(service_dir / "pom.xml")
        feign_enabled, feign_file = check_feign_enabled(service_dir)
        svc_report["checks"]["feign"] = {
            "dependency": has_feign_dep,
            "enableAnnotation": feign_enabled,
            "enableFile": feign_file
        }

        # 6. 检查 Feign Client 文件
        feign_clients = []
        java_dir = service_dir / "src" / "main" / "java"
        if java_dir.exists():
            for jf in java_dir.rglob("*.java"):
                try:
                    content = jf.read_text(encoding="utf-8", errors="ignore")
                    if "@FeignClient" in content:
                        feign_clients.append(str(jf.relative_to(service_dir)))
                except Exception:
                    pass
        svc_report["checks"]["feignClients"] = {
            "count": len(feign_clients),
            "files": feign_clients
        }

        # 判断服务是否有效
        is_valid = all([
            pom_exists,
            main_exists,
            config_exists,
            len(java_files) > 0
        ])
        svc_report["valid"] = is_valid
        if is_valid:
            report["validServices"] += 1

        report["serviceReports"].append(svc_report)

    # 检查父 pom.xml
    parent_pom = project_path / "pom.xml"
    report["parentPom"] = {"exists": parent_pom.exists()}

    if report["validServices"] == report["totalServices"]:
        report["status"] = "success"
    elif report["validServices"] > 0:
        report["status"] = "partial_success"
    else:
        report["status"] = "failed"

    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
