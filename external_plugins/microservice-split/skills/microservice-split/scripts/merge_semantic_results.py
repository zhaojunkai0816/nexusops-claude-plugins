#!/usr/bin/env python3
"""
合并 general-purpose 子代理的语义分析结果。

读取 <outDir>/semantic-tasks/_manifest.json 与 task_<i>.result.json，
校验覆盖率/哈希/字段后生成与旧 LLM 脚本一致的:
  details: tag_result.json, sum_detail.json
  belong : microservice_result.json, sum_microservice.json
同时写出 _merge_report.json。

用法:
  python merge_semantic_results.py <outDir> --kind details|belong [--allow-partial]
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


def sha256_file(path: Path) -> str:
    import hashlib
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def norm(path: str, root: str) -> str:
    value = path if os.path.isabs(path) else os.path.join(root, path)
    return os.path.normcase(os.path.abspath(value))


def fail(reason: str, details: str, code: int = 3):
    print(json.dumps({"status": "failed", "reason": reason, "details": details},
                     ensure_ascii=False))
    sys.exit(code)


def tree_index(tree: dict) -> dict:
    index = {}
    for subsystem in tree.get("system", {}).get("subsystems", []):
        name = subsystem.get("name", "")
        domains = {}
        for domain in subsystem.get("domains", []):
            domains[domain.get("name", "")] = {
                cap.get("name", "") for cap in domain.get("capabilities", [])
            }
        index[name] = domains
    return index


def validate_details(entry, tags: set, fields: dict, errors: list, warnings: list, path: str):
    if not isinstance(entry, dict):
        errors.append(f"{path}: result is not an object")
        return None
    tag = entry.get("tag")
    if tag not in tags:
        errors.append(f"{path}: invalid tag {tag!r}")
        return None
    required = fields.get(tag, [])
    missing = [name for name in required if name not in entry]
    if missing:
        errors.append(f"{path}: missing fields {missing} for tag {tag}")
        return None
    if not isinstance(entry.get("overview"), str) or not entry["overview"].strip():
        errors.append(f"{path}: overview is empty")
        return None
    extra = set(entry) - set(required) - {"tag"}
    if extra:
        warnings.append(f"{path}: dropped extra fields {sorted(extra)}")
    result = {"tag": tag}
    for name in required:
        result[name] = entry[name]
    return result


def validate_belong(entry, index: dict, errors: list, warnings: list, path: str):
    if not isinstance(entry, dict):
        errors.append(f"{path}: result is not an object")
        return None
    required = ["matched", "confidence", "subsystem", "domains", "capabilities", "unmatched_reason"]
    missing = [name for name in required if name not in entry]
    if missing:
        errors.append(f"{path}: missing fields {missing}")
        return None
    if not isinstance(entry["matched"], bool):
        errors.append(f"{path}: matched must be boolean")
        return None
    confidence = entry["confidence"]
    if isinstance(confidence, bool) or not isinstance(confidence, (int, float)):
        errors.append(f"{path}: confidence must be a number")
        return None
    confidence = int(confidence)
    if not 0 <= confidence <= 100:
        errors.append(f"{path}: confidence out of range")
        return None

    subsystem = entry["subsystem"] if isinstance(entry["subsystem"], str) else ""
    domains = entry["domains"] if isinstance(entry["domains"], list) else []
    capabilities = entry["capabilities"] if isinstance(entry["capabilities"], list) else []
    domains = [d for d in domains if isinstance(d, str)]
    capabilities = [c for c in capabilities if isinstance(c, str)]
    matched = entry["matched"]

    if matched:
        if subsystem not in index:
            errors.append(f"{path}: unknown subsystem {subsystem!r}")
            return None
        allowed_domains = index[subsystem]
        kept_domains = []
        for domain in domains:
            if domain in allowed_domains:
                kept_domains.append(domain)
            else:
                warnings.append(f"{path}: dropped unknown domain {domain!r}")
        allowed_caps = set()
        for caps in allowed_domains.values():
            allowed_caps.update(caps)
        kept_caps = []
        for capability in capabilities:
            if capability in allowed_caps:
                kept_caps.append(capability)
            else:
                warnings.append(f"{path}: dropped unknown capability {capability!r}")
        domains, capabilities = kept_domains, kept_caps
    else:
        subsystem, domains, capabilities = "", [], []

    return {
        "matched": matched,
        "confidence": confidence,
        "subsystem": subsystem,
        "domains": domains,
        "capabilities": capabilities,
        "unmatched_reason": entry["unmatched_reason"] if isinstance(entry["unmatched_reason"], str) else "",
    }


def main():
    parser = argparse.ArgumentParser(description="Merge semantic-analysis subagent results.")
    parser.add_argument("out_dir")
    parser.add_argument("--kind", choices=["details", "belong"], required=True)
    parser.add_argument("--allow-partial", action="store_true")
    args = parser.parse_args()

    out_dir = Path(args.out_dir).resolve()
    task_dir = out_dir / "semantic-tasks"
    manifest_path = task_dir / "_manifest.json"
    if not manifest_path.exists():
        fail("manifest_not_found", f"{manifest_path}")

    manifest = load_json(manifest_path)
    if manifest.get("kind") != args.kind:
        fail("kind_mismatch", f"manifest kind={manifest.get('kind')}, requested={args.kind}")

    config = manifest.get("config", {})
    tags_data = load_json(Path(config["tagsPath"]))
    details_data = load_json(Path(config["detailsPath"]))
    tags = set(tags_data.get("tags", []))
    details_fields = {
        tag: list(spec.get("details", {}).keys())
        for tag, spec in details_data.items()
    }
    tree = load_json(Path(config["systemTreePath"])) if args.kind == "belong" else {}
    index = tree_index(tree) if args.kind == "belong" else {}

    root = manifest.get("rootDir", "")
    errors, warnings = [], []
    merged = {}
    missing_batches, incomplete_batches = [], []

    for batch in manifest.get("batches", []):
        idx = batch["batchIndex"]
        result_path = task_dir / f"task_{idx}.result.json"
        if not result_path.exists():
            missing_batches.append(idx)
            continue
        try:
            result = load_json(result_path)
        except Exception as exc:
            errors.append(f"batch {idx}: invalid result json: {exc}")
            missing_batches.append(idx)
            continue
        if result.get("kind") not in (None, args.kind):
            errors.append(f"batch {idx}: result kind={result.get('kind')}")
            continue
        if result.get("batchIndex") not in (None, idx):
            errors.append(f"batch {idx}: result batchIndex={result.get('batchIndex')}")
            continue

        result_files = result.get("files", {})
        if not isinstance(result_files, dict):
            errors.append(f"batch {idx}: files must be an object")
            missing_batches.append(idx)
            continue
        lookup = {}
        for key, value in result_files.items():
            lookup[norm(key, root)] = (key, value)
        for item in batch.get("files", []):
            expected = norm(item["absPath"], root)
            if expected not in lookup:
                errors.append(f"{item['absPath']}: missing from batch {idx} result")
                continue
            try:
                if sha256_file(Path(item["absPath"])) != item["sha256"]:
                    errors.append(f"{item['absPath']}: file changed after task creation")
                    continue
            except OSError as exc:
                errors.append(f"{item['absPath']}: cannot read: {exc}")
                continue
            raw = lookup[expected][1]
            if args.kind == "details":
                valid = validate_details(raw, tags, details_fields, errors, warnings, item["absPath"])
            else:
                valid = validate_belong(raw, index, errors, warnings, item["absPath"])
            if valid is not None:
                merged[item["absPath"]] = valid

        for err in result.get("errors", []) or []:
            warnings.append(f"batch {idx}: {err}")
        if result.get("status") in ("partial", "failed"):
            incomplete_batches.append(idx)

    expected_count = sum(len(b.get("files", [])) for b in manifest.get("batches", []))
    coverage = len(merged) / expected_count if expected_count else 0.0
    complete = len(merged) == expected_count and not missing_batches

    outputs = []
    if complete or args.allow_partial:
        ordered = sorted(merged)
        if args.kind == "details":
            tag_result = {path: merged[path] for path in ordered}
            sum_detail = {tag: [] for tag in tags_data.get("tags", [])}
            for path in ordered:
                tag = merged[path]["tag"]
                sum_detail.setdefault(tag, []).append(merged[path]["overview"])
            sum_detail = {tag: values for tag, values in sum_detail.items() if values}
            write_json(out_dir / "tag_result.json", tag_result)
            write_json(out_dir / "sum_detail.json", sum_detail)
            outputs = [str(out_dir / "tag_result.json"), str(out_dir / "sum_detail.json")]
        else:
            microservice_result = {path: merged[path] for path in ordered}
            grouped = {}
            for path in ordered:
                sub = merged[path]["subsystem"] or ""
                grouped.setdefault(sub, []).append(path)
            ordered_names = [name for name in index if name in grouped]
            if "" in grouped:
                ordered_names.append("")
            grouped = {name: sorted(grouped[name]) for name in ordered_names}
            write_json(out_dir / "microservice_result.json", microservice_result)
            write_json(out_dir / "sum_microservice.json", grouped)
            outputs = [str(out_dir / "microservice_result.json"), str(out_dir / "sum_microservice.json")]

    status = "success" if complete else ("partial_success" if args.allow_partial and merged else "failed")
    report = {
        "status": status,
        "kind": args.kind,
        "totalFiles": expected_count,
        "mergedFiles": len(merged),
        "coverage": round(coverage, 4),
        "missingBatches": sorted(missing_batches),
        "incompleteBatches": sorted(set(incomplete_batches)),
        "errors": errors,
        "warnings": warnings,
        "outputs": outputs,
    }
    write_json(out_dir / "_merge_report.json", report)
    print(json.dumps(report, ensure_ascii=False, indent=2))

    if not complete and (not args.allow_partial or not merged):
        sys.exit(4)


if __name__ == "__main__":
    main()
