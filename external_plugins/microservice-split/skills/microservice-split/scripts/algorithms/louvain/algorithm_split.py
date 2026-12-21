#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
algorithm_split.py — Algorithm-based microservice splitting using Louvain community detection.

Provides an alternative to LLM-based interactive splitting. Uses graph community detection
to automatically partition source files into microservices based on static dependency data.

Supported inputs (auto-detected in output_dir if not specified):
  - classInfo.json  (from Java dependency extractor, Phase 2)
  - data.json       (indexed dependency data with numeric IDs, Phase 2)

Outputs:
  - sum_microservice.json   — Files grouped by microservice (same format as LLM Phase 6)
  - partition_detail.json   — Detailed partition with metrics

Usage:
  python algorithm_split.py <output_dir>
  python algorithm_split.py <output_dir> --class-info path/classInfo.json
  python algorithm_split.py <output_dir> --data path/data.json
"""

import json, os, sys, io, math, argparse
import networkx as nx

if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

CALL_WEIGHT    = 2
INHERIT_WEIGHT = 3
MIN_SVC_SIZE   = 2

# ─── Shared Framework Class Detection ─────────────────────────────────────────
# Package path patterns that indicate shared framework classes (not business logic).
# These classes should be extracted into a common/shared library module instead of
# being assigned to any specific microservice.
SHARED_PKG_PATTERNS = [
    r"\.base\.core\.",           # e.g., com.x.base.core.project.*
    r"\.core\.entity\.",         # e.g., com.x.processplatform.core.entity.*
    r"\.core\.express\.",        # e.g., com.x.processplatform.core.express.*
    r"\.common\.date\.",         # Common date utilities
    r"\.core\.tools\.",          # Core tools (e.g., calendar.core.tools)
]

# Minimum number of different top-level packages that reference a class for it to
# be considered a "hub" shared class (detected by reference count, not just pattern).
HUB_CROSS_PKG_THRESHOLD = 3
HUB_REF_COUNT_THRESHOLD = 10


# ─── Shared Framework Class Detection ─────────────────────────────────────────

def _top_pkg(qn):
    """Extract top-level package: com.x.processplatform -> processplatform"""
    parts = qn.split(".")
    if len(parts) >= 3:
        return parts[2]
    return qn


def detect_shared_classes(ci: dict) -> set:
    """
    Detect shared framework classes that should go into a common library module.

    Two detection strategies:
    1. Package pattern matching: classes in base.core, core.entity, core.express, etc.
    2. Hub detection: classes referenced by many other classes across different
       top-level packages (high fan-in, cross-cutting).

    Returns a set of qualified names marked as shared.
    """
    import re as _re

    shared = set()

    # Strategy 1: Package pattern matching
    for qn in ci:
        for pat in SHARED_PKG_PATTERNS:
            if _re.search(pat, qn):
                shared.add(qn)
                break

    # Strategy 2: Hub detection by reference count and cross-package reach
    ref_count = {}      # qn -> number of classes referencing it
    ref_pkgs = {}       # qn -> set of top-level packages that reference it

    for qn, info in ci.items():
        caller_pkg = _top_pkg(qn)
        all_deps = list(info.get("dependencies", {}).keys()) + info.get("extendsAndImplements", [])
        for dep_qn in all_deps:
            if dep_qn not in ci:
                continue
            ref_count[dep_qn] = ref_count.get(dep_qn, 0) + 1
            if dep_qn not in ref_pkgs:
                ref_pkgs[dep_qn] = set()
            ref_pkgs[dep_qn].add(caller_pkg)

    for qn in ci:
        if qn in shared:
            continue
        count = ref_count.get(qn, 0)
        pkgs = ref_pkgs.get(qn, set())
        if count >= HUB_REF_COUNT_THRESHOLD and len(pkgs) >= HUB_CROSS_PKG_THRESHOLD:
            shared.add(qn)

    # Log results
    by_pattern = sum(1 for qn in shared if any(_re.search(p, qn) for p in SHARED_PKG_PATTERNS))
    by_hub = len(shared) - by_pattern
    print(f"[algo] Shared framework classes detected: {len(shared)} total "
          f"({by_pattern} by pattern, {by_hub} by hub detection)")

    return shared


# ─── Data Loading ─────────────────────────────────────────────────────────────

def _load_json(path: str):
    with open(path, "r", encoding="utf-8-sig") as f:
        return json.load(f)


def load_class_info(path: str) -> dict:
    """Load classInfo.json → { qualifiedName: { dependencies, extendsAndImplements, filePath, … } }"""
    data = _load_json(path)
    if not isinstance(data, dict):
        print(f"[algo] Error: classInfo.json must be a JSON object, got {type(data).__name__}")
        sys.exit(1)
    print(f"[algo] Loaded classInfo.json — {len(data)} classes")
    return data


def load_data_json(path: str) -> dict:
    """Load data.json (list of indexed objects) and convert to classInfo-like dict."""
    raw = _load_json(path)
    if not isinstance(raw, list):
        print(f"[algo] Error: data.json must be a JSON array, got {type(raw).__name__}")
        sys.exit(1)
    print(f"[algo] Loaded data.json — {len(raw)} classes")

    id_to_name = {item["id"]: item["qualifiedName"] for item in raw}
    class_info = {}
    for item in raw:
        dep_ids   = item.get("dependencies", [])
        etypes    = item.get("edge_types", [])
        deps, extends = {}, []
        for i, did in enumerate(dep_ids):
            dep_name = id_to_name.get(did)
            if dep_name is None:
                continue
            etype = etypes[i] if i < len(etypes) else "call"
            if etype == "extends":
                extends.append(dep_name)
            else:
                deps[dep_name] = etype
        class_info[item["qualifiedName"]] = {
            "dependencies": deps,
            "extendsAndImplements": extends,
            "filePath": item.get("filePath", ""),
            "typeKind": item.get("typeKind", ""),
        }
    return class_info


# ─── Graph ────────────────────────────────────────────────────────────────────

def _add_w(G, u, v, w):
    if u == v:
        return
    if G.has_edge(u, v):
        G[u][v]["weight"] += w
    else:
        G.add_edge(u, v, weight=w)


def build_graph(ci: dict, cw: int, iw: int) -> nx.Graph:
    G = nx.Graph()
    for q, info in ci.items():
        G.add_node(q, filePath=info.get("filePath", ""))
        for d in info.get("dependencies", {}):
            if d in ci:
                _add_w(G, q, d, cw)
        for p in info.get("extendsAndImplements", []):
            if p in ci:
                _add_w(G, q, p, iw)
    return G


# ─── Community Detection ──────────────────────────────────────────────────────

def detect_communities(G: nx.Graph) -> dict:
    if G.number_of_nodes() == 0:
        return {}
    try:
        import community as community_louvain
        part = community_louvain.best_partition(G, weight="weight", random_state=42)
        print("[algo] Using Louvain community detection")
        return part
    except ImportError:
        pass
    print("[algo] python-louvain unavailable — fallback to greedy_modularity")
    comms = nx.algorithms.community.greedy_modularity_communities(G, weight="weight")
    return {n: cid for cid, c in enumerate(comms) for n in c}


def assign_isolated(G, part):
    mx = max(part.values(), default=-1)
    for n in G.nodes():
        if n not in part:
            mx += 1
            part[n] = mx
    return part


def merge_small(G, part, min_sz):
    if min_sz <= 1:
        return part
    groups = {}
    for n, c in part.items():
        groups.setdefault(c, []).append(n)
    small = {c for c, ns in groups.items() if len(ns) < min_sz}
    if not small:
        return part
    for c in small:
        nw = {}
        for n in groups[c]:
            for nb in G.neighbors(n):
                nc = part.get(nb)
                if nc is not None and nc != c and nc not in small:
                    nw[nc] = nw.get(nc, 0) + G[n][nb].get("weight", 1)
        if nw:
            best = max(nw, key=nw.get)
            for n in groups[c]:
                part[n] = best
    return part


# ─── Service Naming ───────────────────────────────────────────────────────────

def _common_prefix(pkgs):
    if not pkgs:
        return ""
    split = [p.split(".") for p in pkgs]
    common = []
    for parts in zip(*split):
        if len(set(parts)) == 1:
            common.append(parts[0])
        else:
            break
    return ".".join(common)


def name_services(groups, ci):
    names = {}
    for i, (cid, classes) in enumerate(sorted(groups.items(), key=lambda x: -len(x[1]))):
        pkgs = [c.rsplit(".", 1)[0] for c in classes if "." in c]
        if pkgs:
            cp = _common_prefix(pkgs)
            if cp:
                seg = cp.split(".")[-1]
            else:
                cnts = {}
                for p in pkgs:
                    leaf = p.split(".")[-1]
                    cnts[leaf] = cnts.get(leaf, 0) + 1
                seg = max(cnts, key=cnts.get)
            name = seg[0].upper() + seg[1:] + ("Service" if not seg.endswith("Service") else "")
        else:
            name = f"Service{i}"
        base = name
        cnt = 2
        while name in names.values():
            name = f"{base}{cnt}"; cnt += 1
        names[cid] = name
    return names


# ─── Metrics ──────────────────────────────────────────────────────────────────

def compute_metrics(G, part):
    groups = {}
    for n, c in part.items():
        groups.setdefault(c, []).append(n)
    comms = [set(ns) for ns in groups.values()]
    try:
        mod = nx.algorithms.community.modularity(G, comms, weight="weight")
    except Exception:
        mod = 0.0
    tw = iw = ew = 0.0
    for u, v, d in G.edges(data=True):
        w = d.get("weight", 1); tw += w
        if part.get(u) == part.get(v):
            iw += w
        else:
            ew += w
    coh = iw / tw if tw else 0
    coup = ew / tw if tw else 0
    sizes = [len(ns) for ns in groups.values()]
    mean = sum(sizes) / len(sizes) if sizes else 0
    std = math.sqrt(sum((s - mean)**2 for s in sizes) / len(sizes)) if sizes else 0
    cv = std / mean if mean else 0
    return {"modularity": round(mod, 4), "cohesion": round(coh, 4),
            "coupling": round(coup, 4), "balance_cv": round(cv, 4),
            "sizes": sorted(sizes, reverse=True)}


# ─── Main ─────────────────────────────────────────────────────────────────────

def algorithm_split(output_dir, class_info_path="", data_path="",
                    cw=CALL_WEIGHT, iw=INHERIT_WEIGHT, min_sz=MIN_SVC_SIZE,
                    target_path=""):
    # 1. Load data
    ci = {}
    if class_info_path:
        ci = load_class_info(class_info_path)
    elif data_path:
        ci = load_data_json(data_path)
    else:
        p1 = os.path.join(output_dir, "classInfo.json")
        p2 = os.path.join(output_dir, "data.json")
        if os.path.exists(p1):
            print("[algo] Auto-detected classInfo.json")
            ci = load_class_info(p1)
        elif os.path.exists(p2):
            print("[algo] Auto-detected data.json")
            ci = load_data_json(p2)
        else:
            print("[algo] Error: No input data found. Provide --class-info or --data,\n"
                  "       or ensure classInfo.json / data.json exists in output_dir.")
            sys.exit(1)
    if not ci:
        print("[algo] Error: No classes in input"); sys.exit(1)

    # 2. Detect shared framework classes
    shared_qns = detect_shared_classes(ci)
    business_ci = {qn: info for qn, info in ci.items() if qn not in shared_qns}
    print(f"[algo] Business classes for splitting: {len(business_ci)} "
          f"(shared: {len(shared_qns)})")

    # 3. Build graph from business classes only (shared classes excluded)
    G = build_graph(business_ci, cw, iw)
    print(f"[algo] Graph: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")
    if G.number_of_nodes() == 0:
        print("[algo] Warning: empty graph"); return {}

    # 4. Community detection (on business classes only)
    part = detect_communities(G)
    part = assign_isolated(G, part)
    part = merge_small(G, part, min_sz)

    # 5. Group & name
    groups = {}
    for n, c in part.items():
        groups.setdefault(c, []).append(n)
    svc_names = name_services(groups, ci)

    # 6. Build sum_microservice.json
    result = {}
    for cid, classes in groups.items():
        sname = svc_names.get(cid, f"Service{cid}")
        files = []
        for cls in sorted(classes):
            fp = ci.get(cls, {}).get("filePath", "")
            if fp:
                fp = os.path.normpath(fp)
                if target_path and not os.path.isabs(fp):
                    fp = os.path.normpath(os.path.join(target_path, fp))
            files.append(fp or cls)
        result[sname] = files

    # 7. Add shared framework classes as __shared__ group
    shared_files = []
    for qn in sorted(shared_qns):
        fp = ci.get(qn, {}).get("filePath", "")
        if fp:
            fp = os.path.normpath(fp)
            if target_path and not os.path.isabs(fp):
                fp = os.path.normpath(os.path.join(target_path, fp))
        shared_files.append(fp or qn)
    if shared_files:
        result["__shared__"] = shared_files

    # 8. Metrics
    m = compute_metrics(G, part)
    print(f"\n{'='*60}")
    print(f"  Algorithm-based Microservice Split Result")
    print(f"{'='*60}")
    print(f"  Classes       : {len(ci)}")
    print(f"  Shared        : {len(shared_qns)}")
    print(f"  Business      : {len(business_ci)}")
    print(f"  Services      : {len(result) - (1 if '__shared__' in result else 0)}")
    print(f"  Modularity    : {m['modularity']:.4f}")
    print(f"  Cohesion      : {m['cohesion']:.4f}")
    print(f"  Coupling      : {m['coupling']:.4f}")
    print(f"  Balance CV    : {m['balance_cv']:.4f}")
    print(f"  Service sizes : {m['sizes']}")
    print(f"{'='*60}")
    if shared_files:
        print(f"  __shared__ ({len(shared_files)} files) → common library module")
    for s, fs in sorted(result.items(), key=lambda x: -len(x[1])):
        if s != "__shared__":
            print(f"  {s} ({len(fs)} files)")
    print(f"{'='*60}")

    # 9. Save
    os.makedirs(output_dir, exist_ok=True)
    out = os.path.join(output_dir, "sum_microservice.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print(f"\n[algo] Saved: {out}")

    detail = {"method": "louvain_community_detection",
              "parameters": {"call_weight": cw, "inherit_weight": iw, "min_service_size": min_sz},
              "metrics": m,
              "sharedClassCount": len(shared_qns),
              "sharedClasses": sorted(shared_qns),
              "services": {s: {"size": len(fs), "files": fs} for s, fs in result.items()}}
    dp = os.path.join(output_dir, "partition_detail.json")
    with open(dp, "w", encoding="utf-8") as f:
        json.dump(detail, f, indent=2, ensure_ascii=False)
    print(f"[algo] Saved: {dp}")
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Algorithm-based microservice splitting (Louvain)")
    p.add_argument("output_dir", help="Output dir (also default input location)")
    p.add_argument("--class-info", default="", help="classInfo.json path")
    p.add_argument("--data", default="", help="data.json path")
    p.add_argument("--call-weight", type=int, default=CALL_WEIGHT)
    p.add_argument("--inherit-weight", type=int, default=INHERIT_WEIGHT)
    p.add_argument("--min-service-size", type=int, default=MIN_SVC_SIZE)
    p.add_argument("--target-path", default="", help="Project root for resolving relative paths")
    a = p.parse_args()
    algorithm_split(a.output_dir, a.class_info, a.data,
                    a.call_weight, a.inherit_weight, a.min_service_size, a.target_path)
