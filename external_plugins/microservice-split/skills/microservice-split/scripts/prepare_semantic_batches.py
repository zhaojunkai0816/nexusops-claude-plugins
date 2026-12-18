#!/usr/bin/env python3
"""
为 general-purpose 子代理准备语义分析批次。

不调用任何外部 LLM。扫描源码、计算 sha256、按文件数/字符数切批，生成:
  <outDir>/semantic-tasks/_manifest.json
  <outDir>/semantic-tasks/task_<i>.json

用法:
  python prepare_semantic_batches.py <rootDir> <outDir> --kind details|belong
      [--batch-files 12] [--batch-chars 100000] [--rebuild] [--status]
"""

import argparse
import hashlib
import io
import json
import os
import sys
from pathlib import Path

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8" and hasattr(sys.stdout, "buffer"):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
if sys.stderr.encoding and sys.stderr.encoding.lower() != "utf-8" and hasattr(sys.stderr, "buffer"):
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

SCHEMA_VERSION = 1
MAX_CONTENT_CHARS = 15000

SOURCE_CODE_EXTENSIONS = {
    ".java", ".kt", ".kts", ".scala", ".groovy",
    ".js", ".jsx", ".ts", ".tsx", ".vue", ".svelte",
    ".py", ".pyw",
    ".c", ".h", ".cpp", ".cxx", ".cc", ".hpp", ".hxx",
    ".cs", ".fs", ".vb",
    ".go", ".rs", ".rb", ".php", ".swift", ".m", ".mm",
    ".dart", ".ex", ".exs", ".erl", ".lua", ".r",
    ".sh", ".bash", ".pl", ".pm",
}

SKIP_DIRS = {
    "node_modules", ".git", "__pycache__", ".idea", ".vscode",
    "dist", "build", "out", "target", "bin", "obj",
    ".gradle", ".mvn", ".next", ".nuxt", "vendor",
    "venv", ".venv", "env", ".env", "fuxi-static-dependency",
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


def config_paths(kind: str, out_dir: Path) -> dict:
    skill_dir = Path(__file__).resolve().parent.parent
    tags_path = skill_dir / "config" / "tags.json"
    details_path = skill_dir / "config" / "details.json"
    tree_path = out_dir / "system_tree.json"
    if not tags_path.exists() or not details_path.exists():
        raise FileNotFoundError("config/tags.json or config/details.json is missing")
    if kind == "belong" and not tree_path.exists():
        raise FileNotFoundError(f"system_tree.json not found in {out_dir}")
    return {
        "tagsPath": str(tags_path),
        "detailsPath": str(details_path),
        "systemTreePath": str(tree_path) if kind == "belong" else "",
    }


def inputs_hash(kind: str, paths: dict, batch_files: int, batch_chars: int) -> str:
    digest = hashlib.sha256()
    digest.update(f"{kind}|{SCHEMA_VERSION}|{MAX_CONTENT_CHARS}|{batch_files}|{batch_chars}".encode())
    for key in ("tagsPath", "detailsPath", "systemTreePath"):
        value = paths.get(key, "")
        if value:
            p = Path(value)
            digest.update(key.encode())
            digest.update(p.read_bytes() if p.exists() else b"")
    return digest.hexdigest()


def scan_source_files(root: Path) -> list:
    files = []
    for current, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in names:
            path = Path(current) / name
            if path.suffix.lower() in SOURCE_CODE_EXTENSIONS:
                files.append(path.resolve())
    return sorted(files, key=lambda p: p.as_posix())


def build_batches(files: list, batch_files: int, batch_chars: int) -> list:
    batches, current, current_chars = [], [], 0
    for item in files:
        cost = item["budgetChars"]
        exceeds = current and (
            len(current) >= batch_files or current_chars + cost > batch_chars)
        if exceeds:
            batches.append(current)
            current, current_chars = [], 0
        current.append(item)
        current_chars += cost
    if current:
        batches.append(current)
    return batches


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


def load_json(path: Path):
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def result_state(path: Path) -> str:
    if not path.exists():
        return "pending"
    try:
        data = load_json(path)
        return data.get("status", "unknown")
    except Exception:
        return "invalid"


def status_payload(manifest: dict, task_dir: Path) -> dict:
    items = []
    done = failed = pending = 0
    for batch in manifest.get("batches", []):
        idx = batch["batchIndex"]
        state = result_state(task_dir / f"task_{idx}.result.json")
        if state in ("success", "done"):
            done += 1
        elif state in ("partial", "failed", "invalid"):
            failed += 1
        else:
            pending += 1
        items.append({
            "batchIndex": idx,
            "files": len(batch.get("files", [])),
            "state": state,
            "taskFile": str(task_dir / f"task_{idx}.json"),
        })
    return {
        "status": "success",
        "kind": manifest.get("kind"),
        "totalBatches": len(items),
        "done": done,
        "failed": failed,
        "pending": pending,
        "batches": items,
    }


def fail(reason: str, details: str, code: int = 2):
    print(json.dumps({"status": "failed", "reason": reason, "details": details},
                     ensure_ascii=False))
    sys.exit(code)


def main():
    parser = argparse.ArgumentParser(description="Prepare semantic-analysis batches for general subagents.")
    parser.add_argument("root_dir")
    parser.add_argument("out_dir")
    parser.add_argument("--kind", choices=["details", "belong"], required=True)
    parser.add_argument("--batch-files", type=int, default=12)
    parser.add_argument("--batch-chars", type=int, default=100000)
    parser.add_argument("--rebuild", action="store_true")
    parser.add_argument("--status", action="store_true")
    args = parser.parse_args()

    root = Path(args.root_dir).resolve()
    out_dir = Path(args.out_dir).resolve()
    task_dir = out_dir / "semantic-tasks"
    manifest_path = task_dir / "_manifest.json"

    if args.status:
        if not manifest_path.exists():
            fail("manifest_not_found", f"{manifest_path}", 3)
        print(json.dumps(status_payload(load_json(manifest_path), task_dir),
                         ensure_ascii=False, indent=2))
        return

    if not root.is_dir():
        fail("root_dir_not_found", str(root), 3)
    if args.batch_files < 1 or args.batch_chars < 1000:
        fail("invalid_batch_size", "--batch-files >= 1 and --batch-chars >= 1000", 2)

    try:
        paths = config_paths(args.kind, out_dir)
    except FileNotFoundError as exc:
        fail("config_not_found", str(exc), 3)

    if args.rebuild:
        for pattern in ("task_*.json", "task_*.result.json", "_manifest.json"):
            for path in task_dir.glob(pattern):
                path.unlink(missing_ok=True)

    files = []
    for path in scan_source_files(root):
        content = read_text(path)
        rel = path.relative_to(root).as_posix()
        files.append({
            "relPath": rel,
            "absPath": str(path),
            "chars": len(content),
            "budgetChars": min(len(content), MAX_CONTENT_CHARS),
            "truncated": len(content) > MAX_CONTENT_CHARS,
            "sha256": sha256_file(path),
        })
    if not files:
        fail("no_source_files", f"no supported source files under {root}", 3)

    batches = build_batches(files, args.batch_files, args.batch_chars)
    current_hash = inputs_hash(args.kind, paths, args.batch_files, args.batch_chars)
    old_manifest = load_json(manifest_path) if manifest_path.exists() else {}
    old_tasks = {b["batchIndex"]: b for b in old_manifest.get("batches", [])}

    task_dir.mkdir(parents=True, exist_ok=True)
    manifest_batches = []
    written = reused = 0

    for idx, batch in enumerate(batches):
        task_data = {
            "schemaVersion": SCHEMA_VERSION,
            "kind": args.kind,
            "batchIndex": idx,
            "rootDir": str(root),
            "maxContentChars": MAX_CONTENT_CHARS,
            "config": paths,
            "files": batch,
        }
        task_path = task_dir / f"task_{idx}.json"
        result_path = task_dir / f"task_{idx}.result.json"
        old = old_tasks.get(idx)
        same = (
            old_manifest.get("inputsHash") == current_hash
            and old is not None
            and old.get("files") == batch
            and old.get("taskFileSha256") == hashlib.sha256(
                json.dumps(task_data, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
        )
        if same and task_path.exists():
            reused += 1
        else:
            write_json(task_path, task_data)
            result_path.unlink(missing_ok=True)
            written += 1
        manifest_batches.append({
            "batchIndex": idx,
            "files": batch,
            "chars": sum(f["budgetChars"] for f in batch),
            "taskFile": str(task_path),
            "taskFileSha256": hashlib.sha256(
                json.dumps(task_data, ensure_ascii=False, sort_keys=True).encode()).hexdigest(),
        })

    valid_indices = {b["batchIndex"] for b in manifest_batches}
    for pattern in ("task_*.json", "task_*.result.json"):
        for path in task_dir.glob(pattern):
            stem = path.name.split("_", 1)[1].split(".", 1)[0]
            if stem.isdigit() and int(stem) not in valid_indices:
                path.unlink(missing_ok=True)

    manifest = {
        "schemaVersion": SCHEMA_VERSION,
        "kind": args.kind,
        "rootDir": str(root),
        "taskDir": str(task_dir),
        "config": paths,
        "inputsHash": current_hash,
        "batchFiles": args.batch_files,
        "batchChars": args.batch_chars,
        "maxContentChars": MAX_CONTENT_CHARS,
        "fileCount": len(files),
        "batchCount": len(manifest_batches),
        "batches": manifest_batches,
    }
    write_json(manifest_path, manifest)

    payload = status_payload(manifest, task_dir)
    payload.update({
        "taskDir": str(task_dir),
        "files": len(files),
        "writtenTasks": written,
        "reusedTasks": reused,
        "batchFiles": args.batch_files,
        "batchChars": args.batch_chars,
        "filesPerBatchAvg": round(len(files) / max(len(batches), 1), 1),
    })
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
