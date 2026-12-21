#!/usr/bin/env python3
"""
从 microservice-manifest.json 生成 serviceConfig.json
供 cross-service-refactorer 子代理使用

输入:
  - manifest.json: 微服务清单文件
  - outputPath: 输出文件路径

输出:
  - serviceConfig.json: 各微服务的服务名、端口、基础包等信息

用法:
  python generate_service_config.py <manifest.json> <outputPath>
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
            "details": "Usage: generate_service_config.py <manifest.json> <outputPath>"
        }, ensure_ascii=False))
        sys.exit(2)

    manifest_path = Path(sys.argv[1])
    output_path = Path(sys.argv[2])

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

    service_config = {
        "projectName": manifest.get("projectName", ""),
        "groupId": manifest.get("groupId", ""),
        "version": manifest.get("version", ""),
        "javaVersion": manifest.get("javaVersion", ""),
        "techStack": manifest.get("techStack", {}),
        "services": {}
    }

    for svc in services:
        service_name = svc.get("serviceName", "")
        port = svc.get("port", 0)
        base_package = svc.get("basePackage", "")

        service_config["services"][service_name] = {
            "serviceName": service_name,
            "port": port,
            "basePackage": base_package,
            "url": f"http://localhost:{port}"
        }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as f:
        json.dump(service_config, f, ensure_ascii=False, indent=2)

    print(json.dumps({
        "status": "success",
        "serviceCount": len(service_config["services"]),
        "services": list(service_config["services"].keys()),
        "outputPath": str(output_path)
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
