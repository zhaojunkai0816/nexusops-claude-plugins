#!/usr/bin/env python3
"""
根据 startup-evidence.json 与 startup-values.env 生成隔离的启动覆盖配置。
这是辅助工具：Agent 复核实际依赖后，可选择使用或手动调整覆盖配置。

输出（不修改目标工程源码）:
  <resultDir>/startup-config/<service>/application.properties
启动时由 startup_services.py 通过 --spring.config.additional-location 加载。

用法:
  python apply_startup_config.py <targetRoot> <resultDir> [--values PATH]
"""

import argparse
import io
import json
import os
import re
import sys
from pathlib import Path

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8" and hasattr(sys.stdout, "buffer"):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
if sys.stderr.encoding and sys.stderr.encoding.lower() != "utf-8" and hasattr(sys.stderr, "buffer"):
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

AUTO_TYPES = {"mysql", "redis", "rabbitmq", "elasticsearch", "mongodb"}
MANUAL_TYPES = {"oss", "minio", "alipay"}


def load_json(path: Path):
    with path.open("r", encoding="utf-8-sig") as f:
        return json.load(f)


def load_values(path: Path) -> dict:
    values = {}
    if not path.exists():
        return values
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip("\"'")
    return values


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def key_value(key: str, value: str) -> str:
    return f"{key}={value}"


def mysql_lines(item: dict, values: dict) -> list:
    lines = []
    for record in item.get("keys", []):
        key, current = record["key"], record["value"]
        low = key.lower()
        if low.endswith((".url", ".jdbc-url")):
            query = ""
            if "?" in current:
                query = "?" + current.split("?", 1)[1]
            elif "jdbc:mysql" in current.lower():
                query = "?useUnicode=true&characterEncoding=utf8&serverTimezone=Asia/Shanghai"
            lines.append(key_value(
                key,
                "jdbc:mysql://${MYSQL_HOST}:${MYSQL_PORT}/${MYSQL_DATABASE}" + query))
        elif low.endswith(".username"):
            lines.append(key_value(key, "${MYSQL_USER}"))
        elif low.endswith(".password"):
            lines.append(key_value(key, "${MYSQL_PASSWORD}"))
        elif current != "***":
            lines.append(key_value(key, current))
    return lines


def redis_lines(item: dict) -> list:
    lines = []
    for record in item.get("keys", []):
        key, current = record["key"], record["value"]
        low = key.lower()
        if low.endswith(".host"):
            lines.append(key_value(key, "${REDIS_HOST}"))
        elif low.endswith(".port"):
            lines.append(key_value(key, "${REDIS_PORT}"))
        elif low.endswith(".password"):
            lines.append(key_value(key, "${REDIS_PASSWORD}"))
        elif low.endswith(".database"):
            lines.append(key_value(key, "${REDIS_DATABASE}"))
        elif current != "***":
            lines.append(key_value(key, current))
    return lines


def rabbit_lines(item: dict) -> list:
    lines = []
    for record in item.get("keys", []):
        key, current = record["key"], record["value"]
        low = key.lower()
        if low.endswith(".host"):
            lines.append(key_value(key, "${RABBITMQ_HOST}"))
        elif low.endswith(".port"):
            lines.append(key_value(key, "${RABBITMQ_PORT}"))
        elif low.endswith(".username"):
            lines.append(key_value(key, "${RABBITMQ_USER}"))
        elif low.endswith(".password"):
            lines.append(key_value(key, "${RABBITMQ_PASSWORD}"))
        elif current != "***":
            lines.append(key_value(key, current))
    return lines


def mongo_lines(item: dict) -> list:
    lines = []
    for record in item.get("keys", []):
        key, current = record["key"], record["value"]
        low = key.lower()
        if low.endswith(".uri"):
            lines.append(key_value(key, "${MONGO_URI}"))
        elif low.endswith(".host"):
            lines.append(key_value(key, "${MONGO_HOST}"))
        elif low.endswith(".port"):
            lines.append(key_value(key, "${MONGO_PORT}"))
        elif low.endswith(".database"):
            lines.append(key_value(key, "${MONGO_DATABASE}"))
        elif low.endswith(".username"):
            lines.append(key_value(key, "${MONGO_USER}"))
        elif low.endswith(".password"):
            lines.append(key_value(key, "${MONGO_PASSWORD}"))
        elif current != "***":
            lines.append(key_value(key, current))
    return lines


def es_lines(item: dict) -> list:
    lines = []
    for record in item.get("keys", []):
        key, current = record["key"], record["value"]
        low = key.lower()
        if low.endswith((".uris", ".rest.uris")):
            lines.append(key_value(key, "${ES_URIS}"))
        elif low.endswith(".username"):
            lines.append(key_value(key, "${ES_USER}"))
        elif low.endswith(".password"):
            lines.append(key_value(key, "${ES_PASSWORD}"))
        elif current != "***":
            lines.append(key_value(key, current))
    return lines


def main():
    parser = argparse.ArgumentParser(description="Generate isolated startup config overlays.")
    parser.add_argument("target_root")
    parser.add_argument("result_dir")
    parser.add_argument("--values", default="")
    args = parser.parse_args()

    target = Path(args.target_root).resolve()
    result_dir = Path(args.result_dir).resolve()
    requirements_path = result_dir / "startup-evidence.json"
    if not requirements_path.exists():
        requirements_path = result_dir / "startup-requirements.json"
    values_path = Path(args.values) if args.values else result_dir / "startup-values.env"
    if not requirements_path.exists():
        print(json.dumps({"status": "failed", "reason": "requirements_not_found",
                          "details": str(requirements_path)}, ensure_ascii=False))
        sys.exit(3)

    requirements = load_json(requirements_path)
    values = load_values(values_path)
    config_root = result_dir / "startup-config"
    outputs, missing, manual = {}, [], []

    builders = {
        "mysql": mysql_lines,
        "redis": redis_lines,
        "rabbitmq": rabbit_lines,
        "mongodb": mongo_lines,
        "elasticsearch": es_lines,
    }

    for service_name, service in requirements.get("services", {}).items():
        lines = [
            f"# Generated by microservice-split for {service_name}",
            "# Do not commit this file if it contains real credentials.",
        ]
        service_types = service.get("types", {})
        for type_name, item in service_types.items():
            if type_name in MANUAL_TYPES:
                manual.append(f"{service_name}:{type_name}")
                lines.append(f"# Manual configuration required for {type_name}")
                continue
            if type_name not in AUTO_TYPES or not item.get("configured"):
                continue
            built = builders[type_name](item, values) if type_name == "mysql" else builders[type_name](item)
            if built:
                lines.append("")
                lines.extend(built)
        if len(lines) > 2:
            output = config_root / service_name / "application.properties"
            write_text(output, "\n".join(lines) + "\n")
            outputs[service_name] = str(output)

    required_vars = set()
    for path in outputs.values():
        required_vars.update(re.findall(r"\$\{([A-Z0-9_]+)\}", Path(path).read_text(encoding="utf-8-sig")))
    missing = sorted(required_vars - set(values))

    report = {
        "status": "success",
        "targetRoot": str(target),
        "resultDir": str(result_dir),
        "outputs": outputs,
        "missingValues": missing,
        "manualTypes": manual,
        "valuesFile": str(values_path),
    }
    write_text(result_dir / "startup-config-report.json",
               json.dumps(report, ensure_ascii=False, indent=2))
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
