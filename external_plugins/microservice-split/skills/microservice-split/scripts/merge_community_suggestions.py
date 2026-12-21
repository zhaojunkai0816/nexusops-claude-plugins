#!/usr/bin/env python3
"""
合并 community-refiner 的建议，生成 refinement-proposal.json。

只生成建议，不修改 partition.json。用户在 Stage 3 决定是否采纳。

用法:
  python merge_community_suggestions.py <divisionDir> [--allow-partial]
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


def main():
    parser = argparse.ArgumentParser(description="Merge Louvain community review suggestions.")
    parser.add_argument("division_dir")
    parser.add_argument("--allow-partial", action="store_true")
    args = parser.parse_args()

    division = Path(args.division_dir).resolve()
    task_dir = division / "refinement-tasks"
    manifest_path = task_dir / "_manifest.json"
    if not manifest_path.exists():
        print(json.dumps({"status": "failed", "reason": "manifest_not_found",
                          "details": str(manifest_path)}, ensure_ascii=False))
        sys.exit(3)
    manifest = load_json(manifest_path)

    community_classes = {}
    for item in manifest.get("tasks", []):
        try:
            task = load_json(Path(item["taskFile"]))
        except Exception:
            continue
        cid = task.get("community", {}).get("id")
        if cid is not None:
            community_classes[cid] = {c["name"] for c in task.get("community", {}).get("classes", [])}

    suggestions, errors, warnings = [], [], []
    seen = set()
    missing = []
    for item in manifest.get("tasks", []):
        idx = item["taskIndex"]
        result_path = task_dir / f"task_{idx}.result.json"
        if not result_path.exists():
            missing.append(idx)
            continue
        try:
            result = load_json(result_path)
        except Exception as exc:
            errors.append(f"task {idx}: invalid result json: {exc}")
            continue
        if result.get("kind") not in (None, "community-review"):
            errors.append(f"task {idx}: wrong kind {result.get('kind')!r}")
            continue
        if result.get("communityId") not in (None, item["communityId"]):
            errors.append(f"task {idx}: communityId mismatch")
            continue
        for raw in result.get("suggestions", []) or []:
            if not isinstance(raw, dict):
                errors.append(f"task {idx}: suggestion is not an object")
                continue
            stype = raw.get("type")
            confidence = raw.get("confidence", 0)
            if not isinstance(confidence, (int, float)) or isinstance(confidence, bool):
                errors.append(f"task {idx}: invalid confidence")
                continue
            if not 0 <= confidence <= 1:
                confidence = 1.0 if confidence > 1 else 0.0
            if stype == "merge":
                communities = [str(c) for c in raw.get("communities", [])]
                if len(set(communities)) < 2 or any(c not in community_classes for c in communities):
                    errors.append(f"task {idx}: invalid merge communities {communities}")
                    continue
                suggestion = {
                    "type": "merge",
                    "communities": sorted(set(communities)),
                    "proposedName": raw.get("proposedName", ""),
                    "rationale": raw.get("rationale", ""),
                    "confidence": round(float(confidence), 3),
                }
            elif stype == "move":
                src, dst = str(raw.get("from")), str(raw.get("to"))
                classes = [c for c in raw.get("classes", []) if isinstance(c, str)]
                if src not in community_classes or dst not in community_classes or src == dst:
                    errors.append(f"task {idx}: invalid move communities {src}->{dst}")
                    continue
                bad = [c for c in classes if c not in community_classes[src]]
                if bad:
                    errors.append(f"task {idx}: move classes not in source: {bad[:3]}")
                    continue
                if not classes:
                    continue
                suggestion = {
                    "type": "move",
                    "from": src,
                    "to": dst,
                    "classes": sorted(set(classes)),
                    "rationale": raw.get("rationale", ""),
                    "confidence": round(float(confidence), 3),
                }
            else:
                warnings.append(f"task {idx}: ignored suggestion type {stype!r}")
                continue
            key = json.dumps(suggestion, sort_keys=True, ensure_ascii=False)
            if key not in seen:
                seen.add(key)
                suggestions.append(suggestion)

    complete = not missing
    status = "success" if complete else ("partial_success" if args.allow_partial else "failed")
    proposal = {
        "status": status,
        "fragmented": manifest.get("fragmentation", {}).get("fragmented", False),
        "metrics": manifest.get("fragmentation", {}),
        "suggestions": suggestions,
        "missingTasks": missing,
        "errors": errors,
        "warnings": warnings,
        "note": "Suggestions only; partition.json is unchanged. User must confirm before applying.",
    }
    write_json(division / "refinement-proposal.json", proposal)
    print(json.dumps(proposal, ensure_ascii=False, indent=2))
    if not complete and not args.allow_partial:
        sys.exit(4)


if __name__ == "__main__":
    main()
