#!/usr/bin/env python3
"""
启动配置证据扫描（辅助脚本，不做最终判断）。

只机械提取配置 key、当前值（脱敏）与 pom 依赖，供 Agent 推理“真正需要哪些中间件”。
生成的候选类型不是结论，Agent 必须结合配置文件、pom、启动方式和日志复核。

生成：
  <resultDir>/startup-evidence.json
  <resultDir>/startup-config.md
  <resultDir>/startup-values.env（候选值模板，默认不覆盖已有文件）

用法:
  python scan_startup_config.py <targetRoot> <manifestPath> <resultDir> [--force]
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

TYPE_LABELS = {
    "mysql": "MySQL",
    "redis": "Redis",
    "rabbitmq": "RabbitMQ",
    "elasticsearch": "Elasticsearch",
    "mongodb": "MongoDB",
    "oss": "Aliyun OSS",
    "minio": "MinIO",
    "alipay": "Alipay",
    "database": "Database (manual)",
}
MANUAL_TYPES = {"oss", "minio", "alipay", "database"}
SECRET_WORDS = ("password", "secret", "access-key", "accesskey", "private-key", "token")


def load_json(path: Path):
    with path.open("r", encoding="utf-8-sig") as f:
        return json.load(f)


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def parse_properties(path: Path):
    for line in path.read_text(encoding="utf-8-sig", errors="ignore").splitlines():
        if not line.strip() or line.lstrip().startswith(("#", "!")):
            continue
        match = re.match(r"^([^:=]+)[:=](.*)$", line)
        if match:
            yield match.group(1).strip(), match.group(2).strip(), path


def parse_yaml(path: Path):
    stack = []
    for line in path.read_text(encoding="utf-8-sig", errors="ignore").splitlines():
        if not line.strip() or line.lstrip().startswith(("#", "-")):
            continue
        match = re.match(r"^(\s*)([^:#]+):\s*(.*)$", line)
        if not match:
            continue
        indent = len(match.group(1))
        key = match.group(2).strip().strip("\"'")
        value = match.group(3).strip()
        while stack and stack[-1][0] >= indent:
            stack.pop()
        full = ".".join([item[1] for item in stack] + [key])
        if value and not value.startswith("#"):
            value = value.split(" #", 1)[0].strip().strip("\"'")
            yield full, value, path
        stack.append((indent, key))


def masked(key: str, value: str) -> str:
    if any(word in key.lower() for word in SECRET_WORDS):
        return "***"
    return re.sub(r"://([^:/@]+):([^@]+)@", r"://\1:***@", value)


def classify(key: str, value: str) -> set:
    k, v = key.lower(), value.lower()
    found = set()
    if "jdbc:mysql" in v:
        found.add("mysql")
    if k.startswith(("spring.redis.", "spring.data.redis.")):
        found.add("redis")
    if k.startswith("spring.rabbitmq."):
        found.add("rabbitmq")
    if k.startswith(("spring.elasticsearch.", "spring.data.elasticsearch.")):
        found.add("elasticsearch")
    if k.startswith(("spring.data.mongodb.", "spring.mongodb.")):
        found.add("mongodb")
    if "aliyun" in k and "oss" in k:
        found.add("oss")
    if k.startswith("minio."):
        found.add("minio")
    if k.startswith("alipay."):
        found.add("alipay")
    return found


def pom_types(pom: Path) -> set:
    if not pom.exists():
        return set()
    content = pom.read_text(encoding="utf-8-sig", errors="ignore").lower()
    found = set()
    if any(x in content for x in ("mysql-connector", "mariadb-java-client")):
        found.add("mysql")
    if any(x in content for x in ("spring-boot-starter-data-redis", "redisson", "jedis", "lettuce")):
        found.add("redis")
    if "spring-boot-starter-amqp" in content or "spring-rabbit" in content:
        found.add("rabbitmq")
    if "spring-boot-starter-data-elasticsearch" in content or "elasticsearch" in content:
        found.add("elasticsearch")
    if "spring-boot-starter-data-mongodb" in content or "mongodb" in content:
        found.add("mongodb")
    if "aliyun-sdk-oss" in content:
        found.add("oss")
    if "minio" in content:
        found.add("minio")
    if "alipay-sdk" in content:
        found.add("alipay")
    return found


def type_keys(types: dict, name: str) -> list:
    item = types.get(name)
    return item["keys"] if item else []


def first_value(types: dict, name: str, suffix: str) -> str:
    for item in type_keys(types, name):
        if item["key"].lower().endswith(suffix):
            return item["value"]
    return ""


def mysql_defaults(types: dict) -> dict:
    url = next((k["value"] for k in type_keys(types, "mysql")
                if k["key"].lower().endswith((".url", ".jdbc-url"))), "")
    match = re.search(r"jdbc:mysql://([^/:]+)(?::(\d+))?/([^?]+)", url)
    return {
        "MYSQL_HOST": match.group(1) if match else "localhost",
        "MYSQL_PORT": match.group(2) if match and match.group(2) else "3306",
        "MYSQL_DATABASE": match.group(3) if match else "app",
        "MYSQL_USER": first_value(types, "mysql", "username") or "root",
        "MYSQL_PASSWORD": "",
    }


def redis_defaults(types: dict) -> dict:
    return {
        "REDIS_HOST": first_value(types, "redis", ".host") or "localhost",
        "REDIS_PORT": first_value(types, "redis", ".port") or "6379",
        "REDIS_PASSWORD": "",
        "REDIS_DATABASE": first_value(types, "redis", ".database") or "0",
    }


def rabbit_defaults(types: dict) -> dict:
    return {
        "RABBITMQ_HOST": first_value(types, "rabbitmq", ".host") or "localhost",
        "RABBITMQ_PORT": first_value(types, "rabbitmq", ".port") or "5672",
        "RABBITMQ_USER": first_value(types, "rabbitmq", ".username") or "guest",
        "RABBITMQ_PASSWORD": "",
    }


def mongo_defaults(types: dict) -> dict:
    uri = first_value(types, "mongodb", ".uri")
    match = re.search(r"mongodb://([^/:]+)(?::(\d+))?/([^?]+)", uri)
    host = (match.group(1) if match else first_value(types, "mongodb", ".host")) or "localhost"
    port = (match.group(2) if match and match.group(2) else first_value(types, "mongodb", ".port")) or "27017"
    database = (match.group(3) if match else first_value(types, "mongodb", ".database")) or "app"
    return {
        "MONGO_URI": uri or f"mongodb://{host}:{port}/{database}",
        "MONGO_HOST": host,
        "MONGO_PORT": port,
        "MONGO_DATABASE": database,
        "MONGO_USER": first_value(types, "mongodb", ".username"),
        "MONGO_PASSWORD": "",
    }


def es_defaults(types: dict) -> dict:
    return {
        "ES_URIS": first_value(types, "elasticsearch", ".uris")
                  or first_value(types, "elasticsearch", ".rest.uris")
                  or "http://localhost:9200",
        "ES_USER": first_value(types, "elasticsearch", ".username"),
        "ES_PASSWORD": "",
    }


def values_template(all_types: set, per_service: dict) -> str:
    lines = [
        "# microservice-split startup values",
        "# 只包含检测到的中间件；敏感值请写在此文件，不要粘贴到聊天。",
        "# 路径与用法见 startup-config.md；文件不要提交到代码仓库。",
        "",
    ]
    sample_service = next((s for s in per_service.values() if s.get("types")), {})
    sample = sample_service.get("types", {})
    if "mysql" in all_types:
        d = mysql_defaults(sample)
        lines += ["# MySQL", *[f"{k}={v}" for k, v in d.items()], ""]
    if "redis" in all_types:
        d = redis_defaults(sample)
        lines += ["# Redis", *[f"{k}={v}" for k, v in d.items()], ""]
    if "rabbitmq" in all_types:
        d = rabbit_defaults(sample)
        lines += ["# RabbitMQ", *[f"{k}={v}" for k, v in d.items()], ""]
    if "mongodb" in all_types:
        d = mongo_defaults(sample)
        lines += ["# MongoDB", *[f"{k}={v}" for k, v in d.items()], ""]
    if "elasticsearch" in all_types:
        d = es_defaults(sample)
        lines += ["# Elasticsearch", *[f"{k}={v}" for k, v in d.items()], ""]
    manual = sorted(all_types & MANUAL_TYPES)
    if manual:
        lines += ["# 以下类型需要手动配置，无法从通用值自动生成："]
        lines += [f"# - {TYPE_LABELS[t]}" for t in manual]
        lines.append("")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Scan startup config evidence (not authoritative).")
    parser.add_argument("target_root")
    parser.add_argument("manifest")
    parser.add_argument("result_dir")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    target = Path(args.target_root).resolve()
    manifest_path = Path(args.manifest).resolve()
    result_dir = Path(args.result_dir).resolve()
    if not target.is_dir() or not manifest_path.exists():
        print(json.dumps({"status": "failed", "reason": "input_not_found",
                          "details": f"{target} / {manifest_path}"}, ensure_ascii=False))
        sys.exit(3)

    manifest = load_json(manifest_path)
    services = [s for s in manifest.get("services", []) if int(s.get("port") or 0) > 0]
    report = {"status": "success", "targetRoot": str(target), "services": {}, "types": {}}
    all_types = set()

    for service in services:
        name = service["serviceName"]
        service_dir = target / name
        resources = service_dir / "src" / "main" / "resources"
        config_files = []
        for pattern in ("application*.yml", "application*.yaml", "application*.properties"):
            config_files.extend(sorted(resources.glob(pattern)))
        records = []
        for path in config_files:
            parser_fn = parse_properties if path.suffix == ".properties" else parse_yaml
            for key, value, file_path in parser_fn(path):
                records.append((key, value, file_path))

        pom = pom_types(service_dir / "pom.xml")
        mysql_urls = [
            (key, value, file_path) for key, value, file_path in records
            if "datasource" in key.lower()
            and key.lower().endswith((".url", ".jdbc-url"))
            and "jdbc:mysql" in value.lower()
        ]
        mysql_prefixes = {key.rsplit(".", 1)[0] for key, _, _ in mysql_urls}
        has_mysql = bool(mysql_urls) or "mysql" in pom
        other_jdbc = any(
            "jdbc:" in value.lower() and "jdbc:mysql" not in value.lower()
            for _, value, _ in records)

        types = {}
        for key, value, file_path in records:
            type_names = set(classify(key, value))
            low = key.lower()
            if low.startswith("spring.datasource."):
                prefix = low.rsplit(".", 1)[0]
                if prefix in {p.lower() for p in mysql_prefixes}:
                    type_names.add("mysql")
                elif has_mysql and low.endswith(
                        (".driver-class-name", ".driverclassname")):
                    type_names.add("mysql")
                elif other_jdbc:
                    type_names.add("database")
            for type_name in type_names:
                item = types.setdefault(type_name, {"configured": True, "keys": []})
                item["keys"].append({
                    "key": key,
                    "value": masked(key, value),
                    "file": str(file_path),
                })
                all_types.add(type_name)
        for type_name in pom:
            types.setdefault(type_name, {"configured": False, "keys": []})
            all_types.add(type_name)
        for type_name, item in types.items():
            item["label"] = TYPE_LABELS.get(type_name, "")
        report["services"][name] = {
            "port": int(service.get("port") or 0),
            "configFiles": [str(p) for p in config_files],
            "types": types,
        }

    report["candidateTypes"] = {t: TYPE_LABELS[t] for t in sorted(all_types)}
    report["types"] = report["candidateTypes"]
    report["authoritative"] = False
    report["note"] = "Candidate evidence only. An Agent must verify which middleware is actually required."
    write_text(result_dir / "startup-evidence.json",
               json.dumps(report, ensure_ascii=False, indent=2))

    lines = [
        "# 启动配置证据（候选）",
        "",
        "> 这是脚本扫描出的候选依赖，不是最终结论。Agent 需要结合配置、pom、启动方式和日志复核。",
        "> 只把 Agent 判定为 required/needs_values 的项展示给用户。",
        "",
    ]
    for name, service in report["services"].items():
        lines.append(f"## {name} (port {service['port']})")
        if not service["types"]:
            lines.append("- 未检测到外部中间件依赖")
        for type_name, item in service["types"].items():
            status = "已检测到配置" if item["configured"] else "pom 中存在依赖但未找到配置"
            lines.append(f"- {item['label']}: {status}")
            for key in item["keys"]:
                lines.append(f"  - `{key['key']}` = `{key['value']}` ({key['file']})")
        lines.append("")
    lines += [
        "## 后续流程",
        "1. Agent 使用 `agents/startup-config-analyzer.md` 复核候选依赖，输出 `startup-analysis.json`。",
        "2. 只针对 `needs_values` / `missing_config` 引导用户补值；敏感值写入 `startup-values.env`。",
        "3. Agent 生成/调整 `startup-config/<service>/application.properties`（可借助 apply 脚本）。",
        "4. 启动后根据日志继续诊断，直到端口可连或标记 blocked。",
    ]
    write_text(result_dir / "startup-config.md", "\n".join(lines))

    values_path = result_dir / "startup-values.env"
    if not values_path.exists() or args.force:
        write_text(values_path, values_template(all_types, report["services"]))

    print(json.dumps({
        "status": "success",
        "evidence": str(result_dir / "startup-evidence.json"),
        "guide": str(result_dir / "startup-config.md"),
        "valuesTemplate": str(values_path),
        "candidateTypes": report["candidateTypes"],
        "services": {name: sorted(v["types"]) for name, v in report["services"].items()},
        "note": report["note"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
