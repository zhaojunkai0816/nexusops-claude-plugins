#!/usr/bin/env python3
"""
根据 manifest 生成多模块聚合父 pom.xml。

版本来源：Agent 读取原工程（根 pom + 各子模块 pom）后写入 manifest.techStack。
本脚本只做渲染与完整性校验，**不做版本探测、推断或映射**，也不维护版本兼容表。

manifest.techStack 约定:
  {
    "springBootVersion": "3.5.14",
    "springCloudVersion": "2025.0.3",
    "javaVersion": "17",
    "namespace": "jakarta",
    "springBootVersionSource": "parent:pom.xml",        # 可选，Agent 标注
    "springCloudVersionSource": "derived-from-boot"     # 可选，Agent 标注
  }

输入:
  - manifest.json: 微服务清单文件（含 techStack）
  - outputPath: 输出的父 pom.xml 路径

可选覆盖（仅用于用户明确指定的目标版本）:
  --boot-version / --cloud-version / --java-version

用法:
  python generate_parent_pom.py <manifest.json> <outputPath> \
      [--boot-version 3.5.14] [--cloud-version 2025.0.3] [--java-version 17]
"""

import argparse
import io as _io
import json
import sys
from pathlib import Path

# Force UTF-8 console output on Windows (GBK console would fail on Chinese/unicode output)
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8" and hasattr(sys.stdout, "buffer"):
    sys.stdout = _io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
if sys.stderr.encoding and sys.stderr.encoding.lower() != "utf-8" and hasattr(sys.stderr, "buffer"):
    sys.stderr = _io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")


def _escape(value) -> str:
    return (str(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;").replace("'", "&apos;"))


def resolve_tech_stack(manifest: dict, args) -> tuple:
    """Merge Agent-provided techStack with explicit CLI overrides and validate."""
    tech = dict(manifest.get("techStack") or {})
    if args.boot_version:
        tech["springBootVersion"] = args.boot_version
        tech["springBootVersionSource"] = "cli"
    if args.cloud_version:
        tech["springCloudVersion"] = args.cloud_version
        tech["springCloudVersionSource"] = "cli"
    if args.java_version:
        tech["javaVersion"] = args.java_version
        tech["javaVersionSource"] = "cli"

    if not tech.get("javaVersion"):
        tech["javaVersion"] = manifest.get("javaVersion", "")

    required = (
        ("springBootVersion", "Spring Boot 版本"),
        ("springCloudVersion", "Spring Cloud 版本"),
        ("javaVersion", "Java 版本"),
    )
    missing = [label for key, label in required if not tech.get(key)]
    return tech, missing


def generate_common_pom(manifest: dict, tech: dict) -> str:
    group_id = manifest.get("groupId", "com.example")
    version = manifest.get("version", "1.0.0-SNAPSHOT")
    java_version = tech["javaVersion"]
    project_name = manifest.get("projectName", "microservices")

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>

    <parent>
        <groupId>{_escape(group_id)}</groupId>
        <artifactId>{_escape(project_name)}-parent</artifactId>
        <version>{_escape(version)}</version>
    </parent>

    <artifactId>common</artifactId>
    <packaging>jar</packaging>
    <name>common</name>
    <description>Shared library module containing framework and common classes</description>

    <properties>
        <java.version>{_escape(java_version)}</java.version>
    </properties>

    <dependencies>
        <!-- Framework dependencies will be auto-detected from monolith pom -->
        <!-- Additional dependencies can be added during config completion phase -->
    </dependencies>

    <build>
        <plugins>
            <plugin>
                <groupId>org.apache.maven.plugins</groupId>
                <artifactId>maven-compiler-plugin</artifactId>
                <configuration>
                    <source>{_escape(java_version)}</source>
                    <target>{_escape(java_version)}</target>
                </configuration>
            </plugin>
        </plugins>
    </build>

</project>
"""


def generate_parent_pom(manifest: dict, tech: dict, service_names: list,
                        has_common_module: bool = False) -> str:
    group_id = manifest.get("groupId", "com.example")
    artifact_id = manifest.get("projectName", "microservices") + "-parent"
    version = manifest.get("version", "1.0.0-SNAPSHOT")
    java_version = tech["javaVersion"]
    spring_boot_version = tech["springBootVersion"]
    spring_cloud_version = tech["springCloudVersion"]

    all_modules = []
    if has_common_module:
        all_modules.append("common")
    for name in service_names:
        if name not in all_modules:
            all_modules.append(name)
    modules_xml = "\n".join(f"        <module>{_escape(name)}</module>" for name in all_modules)

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>

    <parent>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-parent</artifactId>
        <version>{_escape(spring_boot_version)}</version>
        <relativePath/>
    </parent>

    <groupId>{_escape(group_id)}</groupId>
    <artifactId>{_escape(artifact_id)}</artifactId>
    <version>{_escape(version)}</version>
    <packaging>pom</packaging>
    <name>{_escape(artifact_id)}</name>
    <description>Microservices Parent POM</description>

    <modules>
{modules_xml}
    </modules>

    <properties>
        <java.version>{_escape(java_version)}</java.version>
        <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
    </properties>

    <dependencyManagement>
        <dependencies>
            <dependency>
                <groupId>org.springframework.cloud</groupId>
                <artifactId>spring-cloud-dependencies</artifactId>
                <version>{_escape(spring_cloud_version)}</version>
                <type>pom</type>
                <scope>import</scope>
            </dependency>
        </dependencies>
    </dependencyManagement>

</project>
"""


def main():
    parser = argparse.ArgumentParser(description="生成多模块聚合父 pom（版本由 Agent 提供）")
    parser.add_argument("manifest", help="manifest.json 路径（含 techStack）")
    parser.add_argument("output", help="输出父 pom.xml 路径")
    parser.add_argument("--boot-version", default="", help="显式指定 Spring Boot 版本")
    parser.add_argument("--cloud-version", default="", help="显式指定 Spring Cloud 版本")
    parser.add_argument("--java-version", default="", help="显式指定 Java 版本")
    args = parser.parse_args()

    manifest_path = Path(args.manifest)
    output_path = Path(args.output)

    if not manifest_path.exists():
        print(json.dumps({
            "status": "failed",
            "reason": "manifest_not_found",
            "details": str(manifest_path),
        }, ensure_ascii=False))
        sys.exit(3)

    with manifest_path.open("r", encoding="utf-8") as f:
        manifest = json.load(f)

    tech, missing = resolve_tech_stack(manifest, args)
    if missing:
        details = (
            "缺少技术栈版本：" + "、".join(missing) + "。"
            "请由 Agent 读取原工程根 pom 与各子模块 pom，确定实际版本后写入 manifest.techStack；"
            "仅在用户明确指定目标版本时才使用 --boot-version/--cloud-version/--java-version。"
        )
        print(json.dumps({
            "status": "failed",
            "reason": "missing_tech_stack",
            "details": details,
            "missing": missing,
        }, ensure_ascii=False))
        sys.exit(4)

    services = manifest.get("services", [])
    service_names = [svc["serviceName"] for svc in services]

    # Detect if __shared__ group exists (from algorithm_split)
    has_common_module = False
    manifest_dir = manifest_path.parent
    sum_micro_path = manifest_dir / "sum_microservice.json"
    if not sum_micro_path.exists():
        for candidate in [manifest_dir.parent / "sum_microservice.json",
                          manifest_dir / ".." / "sum_microservice.json"]:
            if candidate.exists():
                sum_micro_path = candidate
                break

    if sum_micro_path.exists():
        try:
            with sum_micro_path.open("r", encoding="utf-8") as f:
                sum_micro = json.load(f)
            if "__shared__" in sum_micro:
                has_common_module = True
                print(f"[gen-pom] Detected __shared__ group with {len(sum_micro['__shared__'])} files → common module")
        except Exception:
            pass

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        generate_parent_pom(manifest, tech, service_names, has_common_module), encoding="utf-8")

    if has_common_module:
        common_dir = output_path.parent / "common"
        common_dir.mkdir(parents=True, exist_ok=True)
        (common_dir / "pom.xml").write_text(generate_common_pom(manifest, tech), encoding="utf-8")
        print("[gen-pom] Generated common/pom.xml")

    print(json.dumps({
        "status": "success",
        "parentPomPath": str(output_path),
        "modules": (["common"] + service_names) if has_common_module else service_names,
        "hasCommonModule": has_common_module,
        "techStack": tech,
        "compatibilityWarnings": [],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
