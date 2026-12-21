#!/usr/bin/env python3
"""
将语义模式的 sum_microservice.json 转换为 evaluate.py 需要的 partition.json。

sum 的值是源码文件路径；classInfo 的 key 是类全限定名。脚本按文件路径后缀匹配，
把每个服务下的文件映射回类名。资源文件（JS/模板等）会被跳过。

用法:
  python sum_to_partition.py <sum_microservice.json> <classInfo.json> <partition.json>
      [--exclude-shared]
"""

import argparse
import io
import json
import os
import sys
from pathlib import Path

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8" and hasattr(sys.stdout, "buffer"):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
if sys.stderr.encoding and sys.stderr.encoding.lower() != "utf-8" and hasattr(sys.stderr, "buffer"):
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")


def load_json(path: Path):
    with path.open("r", encoding="utf-8-sig") as f:
        return json.load(f)


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


def main():
    parser = argparse.ArgumentParser(description="Convert sum_microservice to partition.")
    parser.add_argument("sum_path")
    parser.add_argument("class_info")
    parser.add_argument("output")
    parser.add_argument("--exclude-shared", action="store_true")
    args = parser.parse_args()

    sum_path = Path(args.sum_path).resolve()
    class_info_path = Path(args.class_info).resolve()
    if not sum_path.exists() or not class_info_path.exists():
        print(json.dumps({"status": "failed", "reason": "input_not_found",
                          "details": f"{sum_path} / {class_info_path}"}, ensure_ascii=False))
        sys.exit(3)

    sums = load_json(sum_path)
    class_info = load_json(class_info_path)
    file_entries = []
    for qn, info in class_info.items():
        fp = info.get("filePath", "")
        if fp:
            file_entries.append((os.path.normpath(fp), qn))

    def match_qns(file_path: str) -> list:
        norm = os.path.normpath(file_path)
        exact = [qn for fp, qn in file_entries if fp == norm]
        if exact:
            return exact
        return [
            qn for fp, qn in file_entries
            if norm.endswith(os.sep + fp) or fp.endswith(os.sep + norm)
        ]

    partition, stats = {}, {}
    seen = {}
    for service, files in sums.items():
        if service == "" or (args.exclude_shared and service == "__shared__"):
            continue
        classes, skipped = [], 0
        for file_path in files:
            qns = match_qns(str(file_path))
            if not qns:
                skipped += 1
                continue
            for qn in qns:
                if qn in seen:
                    continue
                seen[qn] = service
                classes.append(qn)
        if classes:
            partition[service] = classes
        stats[service] = {"classes": len(classes), "skippedFiles": skipped}

    output = Path(args.output).resolve()
    write_json(output, partition)
    print(json.dumps({
        "status": "success",
        "output": str(output),
        "services": {k: len(v) for k, v in partition.items()},
        "totalClasses": len(seen),
        "skippedFiles": sum(v["skippedFiles"] for v in stats.values()),
        "details": stats,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
