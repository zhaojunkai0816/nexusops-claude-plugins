#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Extract Java class dependencies using the class-dependency-analyzer JAR.
Usage: python run.py <target_path> <output_path> [package_name]
"""

import json
import sys
import io
import subprocess
import os
from pathlib import Path

# Fix Windows console encoding
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')


def run_java_analyzer(target_path, output_path, package_name=None):
    """执行Java分析器生成JSON文件"""
    # Check Java availability
    try:
        r = subprocess.run(["java", "-version"], capture_output=True, text=True)
        if r.returncode != 0:
            print("错误: Java 未正确安装或不在 PATH 中"); sys.exit(1)
    except FileNotFoundError:
        print("错误: 未找到 java 命令。请安装 Java JRE/JDK 并确保 java 在 PATH 中"); sys.exit(1)

    script_dir = Path(__file__).parent
    jar_path = script_dir / "class-dependency-analyzer.jar"
    
    jar_path = jar_path.resolve()
    
    if not os.path.exists(jar_path):
        print(f"错误: 找不到JAR文件 {jar_path}")
        sys.exit(1)
    
    # 构建命令参数
    cmd = ["java", "-jar", jar_path, target_path, output_path]
    if package_name:
        cmd.append(package_name)
        print(f"正在执行: java -jar {jar_path} {target_path} {output_path} {package_name}")
    else:
        print(f"正在执行: java -jar {jar_path} {target_path} {output_path}")
    
    try:
        result = subprocess.run(
            cmd,
            check=True,
            capture_output=True,
            text=True
        )
        print("Java分析器执行成功")
        if result.stdout:
            print(result.stdout)
    except subprocess.CalledProcessError as e:
        print(f"错误: Java分析器执行失败")
        print(f"返回码: {e.returncode}")
        if e.stdout:
            print(f"输出: {e.stdout}")
        if e.stderr:
            print(f"错误信息: {e.stderr}")
        sys.exit(1)


def parse_json_file(output_path):
    """解析JSON文件，将classInfo.json格式转换为data.json格式"""
    input_file = os.path.join(output_path, "classInfo.json")
    with open(input_file, "r", encoding="utf-8") as f:
        classInfo = json.load(f)
    
    # 第一步：建立 qualifiedName -> id 的映射
    name_to_id = {}
    for idx, (qualified_name, info) in enumerate(classInfo.items()):
        name_to_id[qualified_name] = idx
    
    # 第二步：转换数据格式
    result = []
    for idx, (qualified_name, info) in enumerate(classInfo.items()):
        # 获取 extendsAndImplements 和 dependencies
        extends_and_implements = info.get("extendsAndImplements", [])
        dependencies = info.get("dependencies", [])
        
        # 先处理 extendsAndImplements（edge_type 为 "extends"）
        dep_ids = []
        edge_types = []
        
        # 记录已经处理过的依赖（避免重复）
        processed_deps = set()
        
        # 处理 extendsAndImplements
        for dep_name in extends_and_implements:
            if dep_name in name_to_id and dep_name not in processed_deps:
                dep_ids.append(name_to_id[dep_name])
                edge_types.append("extends")
                processed_deps.add(dep_name)
        
        # 处理 dependencies（排除已经在 extendsAndImplements 中的）
        for dep_name in dependencies:
            if dep_name in name_to_id and dep_name not in processed_deps:
                dep_ids.append(name_to_id[dep_name])
                edge_types.append("call")
                processed_deps.add(dep_name)
        
        # 构建结果对象
        item = {
            "id": idx,
            "name": qualified_name.split(".")[-1],
            "qualifiedName": qualified_name,
            "description": "",  # 先不管
            "methods": info.get("methods", []),
            "dependencies": dep_ids,
            "edge_types": edge_types,
            "javaDoc": info.get("javaDoc", ""),
            "filePath": info.get("filePath", ""),
            "typeKind": info.get("typeKind", "")
        }
        result.append(item)
    
    # 保存结果
    output_file = os.path.join(output_path, "data.json")
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=4)
    
    print(f"转换完成！共 {len(result)} 个类")
    print(f"结果已保存到 {output_file}")

def main():
    """主函数"""
    if len(sys.argv) < 3 or len(sys.argv) > 4:
        print("Usage: python run.py <target_path> <output_path> [package_name]")
        sys.exit(1)
    
    target_path = os.path.abspath(sys.argv[1])
    output_path = os.path.abspath(sys.argv[2])
    package_name = sys.argv[3] if len(sys.argv) == 4 else None
    
    # 如果包名为空字符串，也视为None
    if package_name == "":
        package_name = None
    
    if not os.path.exists(target_path):
        print(f"错误: 目标路径不存在: {target_path}"); sys.exit(1)

    print("=" * 60)
    print(f"Target path: {target_path}")
    print(f"Output path: {output_path}")
    print(f"Package name: {package_name if package_name else '(all)'}")
    print()
    
    # Ensure output directory exists
    os.makedirs(output_path, exist_ok=True)
    
    # Step 1: Run Java analyzer
    run_java_analyzer(target_path, output_path, package_name)
    print()
    
    parse_json_file(output_path)
    
    print("=" * 60)
    print("完成!")
    print("=" * 60)


if __name__ == "__main__":
    main()

