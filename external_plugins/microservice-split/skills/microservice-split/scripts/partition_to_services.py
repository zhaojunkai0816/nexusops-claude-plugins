#!/usr/bin/env python3
"""
将 partition.json（类全限定名 → 社区）转换为 Stage 3/4 需要的
sum_microservice.json（服务名 → 源码文件路径）。

用法:
  python partition_to_services.py --partition partition.json --class-info classInfo.json \
    --target-path <monolithRoot> --names partition_named.json --output sum_microservice.json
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
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


def name_map(groups: dict, named: dict) -> dict:
    result = {}
    used = set()
    for sid, classes in groups.items():
        key = frozenset(classes)
        match = None
        for name, named_classes in named.items():
            if name in used:
                continue
            if frozenset(named_classes) == key:
                match = name
                break
        result[sid] = match or f"service-{sid}"
        used.add(result[sid])
    return result


def main():
    parser = argparse.ArgumentParser(description="Convert partition to sum_microservice.")
    parser.add_argument("--partition", required=True)
    parser.add_argument("--class-info", required=True)
    parser.add_argument("--target-path", default="")
    parser.add_argument("--names", default="")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    partition_path = Path(args.partition)
    class_info_path = Path(args.class_info)
    if not partition_path.exists():
        print(json.dumps({"status": "failed", "reason": "partition_not_found",
                          "details": str(partition_path)}, ensure_ascii=False))
        sys.exit(3)
    if not class_info_path.exists():
        print(json.dumps({"status": "failed", "reason": "class_info_not_found",
                          "details": str(class_info_path)}, ensure_ascii=False))
        sys.exit(3)

    partition = load_json(partition_path)
    class_info = load_json(class_info_path)
    named = load_json(Path(args.names)) if args.names and Path(args.names).exists() else {}
    target = Path(args.target_path).resolve() if args.target_path else None
    names = name_map(partition, named)

    result, missing = {}, []
    for sid, classes in partition.items():
        files = []
        for qn in classes:
            raw = (class_info.get(qn) or {}).get("filePath", "")
            if raw:
                path = Path(raw)
                if target is not None and not path.is_absolute():
                    path = target / path
                files.append(os.path.normpath(str(path)))
            else:
                files.append(qn)
                missing.append(qn)
        result[names[sid]] = files

    output = Path(args.output)
    write_json(output, result)
    print(json.dumps({
        "status": "success",
        "output": str(output),
        "services": {name: len(files) for name, files in result.items()},
        "classes": sum(len(v) for v in partition.values()),
        "missingFilePaths": len(missing),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
