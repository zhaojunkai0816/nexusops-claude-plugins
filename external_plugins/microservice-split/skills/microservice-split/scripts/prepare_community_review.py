#!/usr/bin/env python3
"""
Louvain 社区语义复核准备。

输入 03-division 中的 partition / partition_named / classInfo 与 A-1 的 tag_result，
计算碎片化指标，并为每个社区生成一个语义复核任务（community-refiner 子代理）。

只生成建议任务，不修改 partition。

用法:
  python prepare_community_review.py <divisionDir> [--tag-result PATH]
      [--target-max 8] [--small-size 3] [--small-ratio 0.2] [--cv 0.8]
      [--rebuild] [--status]
"""

import argparse
import hashlib
import io
import json
import os
import statistics
import sys
from collections import Counter, defaultdict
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


def find_tag_result(division: Path, explicit: str) -> Path | None:
    candidates = []
    if explicit:
        candidates.append(Path(explicit))
    candidates += [
        division / "tag_result.json",
        division.parent / "02-analysis" / "tag_result.json",
    ]
    return next((p for p in candidates if p.exists()), None)


def tag_lookup(tag_result: dict) -> list:
    return [(os.path.normpath(k), v) for k, v in tag_result.items()]


def find_tag(file_path: str, entries: list) -> dict:
    if not file_path:
        return {"tag": "unknown", "overview": ""}
    norm = os.path.normpath(file_path)
    base = os.path.basename(norm)
    for key, value in entries:
        if key.endswith(norm) or os.path.basename(key) == base:
            return value
    return {"tag": "unknown", "overview": ""}


def name_map(groups: dict, named: dict) -> dict:
    result = {}
    used = set()
    for sid, classes in groups.items():
        key = frozenset(classes)
        match = next((name for name, values in named.items()
                      if name not in used and frozenset(values) == key), None)
        result[sid] = match or f"service-{sid}"
        used.add(result[sid])
    return result


def build_metrics(sizes: list, target_max: int, small_size: int,
                  small_ratio_limit: float, cv_limit: float) -> dict:
    mean = statistics.mean(sizes) if sizes else 0
    std = statistics.pstdev(sizes) if len(sizes) > 1 else 0
    cv = std / mean if mean else 0
    small = [s for s in sizes if s < small_size]
    small_ratio = len(small) / len(sizes) if sizes else 0
    reasons = []
    if len(sizes) > target_max:
        reasons.append(f"service_count {len(sizes)} > target_max {target_max}")
    if small_ratio > small_ratio_limit:
        reasons.append(f"small_community_ratio {small_ratio:.2f} > {small_ratio_limit}")
    if cv > cv_limit:
        reasons.append(f"cv {cv:.2f} > {cv_limit}")
    return {
        "serviceCount": len(sizes),
        "sizes": sorted(sizes, reverse=True),
        "min": min(sizes) if sizes else 0,
        "max": max(sizes) if sizes else 0,
        "mean": round(mean, 2),
        "std": round(std, 2),
        "cv": round(cv, 4),
        "smallCommunityCount": len(small),
        "smallCommunityRatio": round(small_ratio, 4),
        "targetMax": target_max,
        "smallSize": small_size,
        "smallRatioThreshold": small_ratio_limit,
        "cvThreshold": cv_limit,
        "fragmented": bool(reasons),
        "reasons": reasons,
    }


def status_payload(manifest: dict, task_dir: Path) -> dict:
    items, done, pending = [], 0, 0
    for item in manifest.get("tasks", []):
        idx = item["taskIndex"]
        result = task_dir / f"task_{idx}.result.json"
        state = "pending"
        if result.exists():
            try:
                state = load_json(result).get("status", "unknown")
            except Exception:
                state = "invalid"
        if state in ("success", "partial"):
            done += 1
        else:
            pending += 1
        items.append({"taskIndex": idx, "communityId": item["communityId"],
                      "state": state, "taskFile": str(task_dir / f"task_{idx}.json")})
    return {"status": "success", "total": len(items), "done": done,
            "pending": pending, "tasks": items}


def fail(reason: str, details: str, code: int = 3):
    print(json.dumps({"status": "failed", "reason": reason, "details": details},
                     ensure_ascii=False))
    sys.exit(code)


def main():
    parser = argparse.ArgumentParser(description="Prepare Louvain community semantic review tasks.")
    parser.add_argument("division_dir")
    parser.add_argument("--tag-result", default="")
    parser.add_argument("--target-max", type=int, default=8)
    parser.add_argument("--small-size", type=int, default=3)
    parser.add_argument("--small-ratio", type=float, default=0.2)
    parser.add_argument("--cv", type=float, default=0.8)
    parser.add_argument("--rebuild", action="store_true")
    parser.add_argument("--status", action="store_true")
    args = parser.parse_args()

    division = Path(args.division_dir).resolve()
    task_dir = division / "refinement-tasks"
    manifest_path = task_dir / "_manifest.json"
    if args.status:
        if not manifest_path.exists():
            fail("manifest_not_found", str(manifest_path))
        print(json.dumps(status_payload(load_json(manifest_path), task_dir),
                         ensure_ascii=False, indent=2))
        return

    partition_path = division / "partition.json"
    class_info_path = division / "classInfo.json"
    if not partition_path.exists() or not class_info_path.exists():
        fail("input_not_found", f"{partition_path} or {class_info_path}")
    tag_path = find_tag_result(division, args.tag_result)
    if tag_path is None:
        fail("tag_result_not_found",
             "run A-1 semantic analysis first (analysis/tag_result.json)")

    partition = load_json(partition_path)
    class_info = load_json(class_info_path)
    tag_entries = tag_lookup(load_json(tag_path))
    named_path = division / "partition_named.json"
    named = load_json(named_path) if named_path.exists() else {}
    names = name_map(partition, named)

    community_of = {qn: sid for sid, classes in partition.items() for qn in classes}
    class_data = {}
    for qn, sid in community_of.items():
        info = class_info.get(qn, {})
        file_path = info.get("filePath", "")
        tag_info = find_tag(file_path, tag_entries)
        class_data[qn] = {
            "name": qn,
            "filePath": file_path,
            "tag": tag_info.get("tag", "unknown"),
            "overview": tag_info.get("overview", ""),
            "degree": len(info.get("dependencies", []) or []),
            "communityId": sid,
        }

    communities = []
    for sid, classes in partition.items():
        records = [class_data[qn] for qn in classes]
        tag_counts = Counter(r["tag"] for r in records)
        package_counts = Counter(
            ".".join(qn.split(".")[:-1]) for qn in classes if "." in qn)
        cross = Counter()
        for qn in classes:
            for dep in (class_info.get(qn, {}).get("dependencies", []) or []):
                target = community_of.get(dep)
                if target is not None and target != sid:
                    cross[target] += 1
        communities.append({
            "id": sid,
            "name": names[sid],
            "size": len(classes),
            "tags": dict(tag_counts),
            "topPackages": package_counts.most_common(5),
            "crossEdges": [
                {"communityId": cid, "communityName": names.get(cid, cid), "count": n}
                for cid, n in cross.most_common(5)
            ],
            "classes": sorted(records, key=lambda r: (-r["degree"], r["name"])),
        })

    metrics = build_metrics(
        [c["size"] for c in communities], args.target_max, args.small_size,
        args.small_ratio, args.cv)
    evaluation_path = division / "evaluation.json"
    if evaluation_path.exists():
        metrics["modularity"] = load_json(evaluation_path).get("modularity")

    if args.rebuild:
        for pattern in ("task_*.json", "task_*.result.json", "_manifest.json"):
            for path in task_dir.glob(pattern):
                path.unlink(missing_ok=True)

    task_dir.mkdir(parents=True, exist_ok=True)
    all_communities = [{
        "id": c["id"],
        "name": c["name"],
        "size": c["size"],
        "topTags": dict(Counter(t for t, n in c["tags"].items() for _ in range(n)).most_common(5)),
        "topPackages": c["topPackages"],
    } for c in communities]

    digest = hashlib.sha256()
    for path in (partition_path, class_info_path, tag_path):
        digest.update(path.read_bytes())
    digest.update(f"{args.target_max}|{args.small_size}|{args.small_ratio}|{args.cv}".encode())

    tasks = []
    for idx, community in enumerate(communities):
        task_data = {
            "schemaVersion": 1,
            "kind": "community-review",
            "taskIndex": idx,
            "communityId": community["id"],
            "fragmentation": metrics,
            "community": community,
            "allCommunities": all_communities,
        }
        task_path = task_dir / f"task_{idx}.json"
        write_json(task_path, task_data)
        (task_dir / f"task_{idx}.result.json").unlink(missing_ok=True)
        tasks.append({
            "taskIndex": idx,
            "communityId": community["id"],
            "communityName": community["name"],
            "size": community["size"],
            "taskFile": str(task_path),
        })

    valid = {t["taskIndex"] for t in tasks}
    for pattern in ("task_*.json", "task_*.result.json"):
        for path in task_dir.glob(pattern):
            stem = path.name.split("_", 1)[1].split(".", 1)[0]
            if stem.isdigit() and int(stem) not in valid:
                path.unlink(missing_ok=True)

    manifest = {
        "schemaVersion": 1,
        "kind": "community-review",
        "divisionDir": str(division),
        "tagResult": str(tag_path),
        "inputsHash": digest.hexdigest(),
        "targetMax": args.target_max,
        "fragmentation": metrics,
        "taskCount": len(tasks),
        "tasks": tasks,
    }
    write_json(manifest_path, manifest)
    write_json(division / "fragmentation.json", metrics)
    payload = status_payload(manifest, task_dir)
    payload.update({
        "taskDir": str(task_dir),
        "fragmentation": metrics,
        "communities": len(communities),
        "files": sum(len(c["classes"]) for c in communities),
    })
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
