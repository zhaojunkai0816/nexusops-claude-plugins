#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
label_propagation_split.py — Algorithm-based microservice splitting using Label Propagation.

Uses the asynchronous Label Propagation Algorithm (LPA) from networkx to partition
classes into communities. LPA is semi-supervised: you can optionally "seed" certain
classes into known services, and the algorithm will propagate those labels to
neighboring nodes based on dependency weight.

Compared to Louvain:
  - Does NOT require python-louvain (networkx only)
  - Supports seed labels for semi-supervised splitting
  - Non-deterministic by default (multiple runs may differ)
  - Generally faster on very large graphs
  - Tends to produce fewer, larger communities

Supported inputs (auto-detected in output_dir if not specified):
  - classInfo.json  (from Java dependency extractor, Phase 2)
  - data.json       (indexed dependency data with numeric IDs, Phase 2)

Optional seed input:
  - seeds.json      — { "qualifiedClassName": "ServiceName", ... }

Outputs:
  - sum_microservice.json   — Files grouped by microservice (same format as LLM Phase 6)
  - partition_detail.json   — Detailed partition with metrics

Usage:
  python label_propagation_split.py <output_dir>
  python label_propagation_split.py <output_dir> --class-info path/classInfo.json
  python label_propagation_split.py <output_dir> --data path/data.json
  python label_propagation_split.py <output_dir> --seeds path/seeds.json
  python label_propagation_split.py <output_dir> --max-iter 50
"""

import json, os, sys, io, math, argparse
import networkx as nx

if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

CALL_WEIGHT    = 2
INHERIT_WEIGHT = 3
MIN_SVC_SIZE   = 2
MAX_ITER       = 100


# ─── Data Loading ─────────────────────────────────────────────────────────────

def _load_json(path: str):
    with open(path, "r", encoding="utf-8-sig") as f:
        return json.load(f)


def load_class_info(path: str) -> dict:
    data = _load_json(path)
    if not isinstance(data, dict):
        print(f"[lpa] Error: classInfo.json must be a JSON object, got {type(data).__name__}")
        sys.exit(1)
    print(f"[lpa] Loaded classInfo.json — {len(data)} classes")
    return data


def load_data_json(path: str) -> dict:
    raw = _load_json(path)
    if not isinstance(raw, list):
        print(f"[lpa] Error: data.json must be a JSON array, got {type(raw).__name__}")
        sys.exit(1)
    print(f"[lpa] Loaded data.json — {len(raw)} classes")

    id_to_name = {item["id"]: item["qualifiedName"] for item in raw}
    class_info = {}
    for item in raw:
        dep_ids = item.get("dependencies", [])
        etypes  = item.get("edge_types", [])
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


# ─── Label Propagation ───────────────────────────────────────────────────────

def detect_communities_lpa(G: nx.Graph, seeds: dict = None, max_iter: int = MAX_ITER) -> dict:
    """
    Asynchronous Label Propagation with optional seed labels.
    Seeds: { node_name: "ServiceLabel" } — pre-assigned labels that won't change.
    """
    if G.number_of_nodes() == 0:
        return {}

    # If seeds provided, use semi-supervised approach
    if seeds:
        # Assign initial labels: seeded nodes get their label, others get unique int
        label_map = {}  # label_string -> int
        node_labels = {}
        counter = 0

        # First, map seed labels to integers
        for node, label in seeds.items():
            if node in G:
                if label not in label_map:
                    label_map[label] = counter
                    counter += 1
                node_labels[node] = label_map[label]

        # Assign unique labels to unseeded nodes
        for node in G.nodes():
            if node not in node_labels:
                node_labels[node] = counter
                counter += 1

        frozen = set(seeds.keys()) & set(G.nodes())
        print(f"[lpa] Semi-supervised mode: {len(frozen)} seed nodes, {len(label_map)} seed labels")

        # Iterative propagation
        import random
        nodes = list(G.nodes())
        for iteration in range(max_iter):
            random.shuffle(nodes)
            changed = False
            for node in nodes:
                if node in frozen:
                    continue
                # Weighted vote from neighbors
                votes = {}
                for nb in G.neighbors(node):
                    w = G[node][nb].get("weight", 1)
                    lbl = node_labels[nb]
                    votes[lbl] = votes.get(lbl, 0) + w
                if votes:
                    best = max(votes, key=votes.get)
                    if node_labels[node] != best:
                        node_labels[node] = best
                        changed = True
            if not changed:
                print(f"[lpa] Converged after {iteration + 1} iterations")
                break
        else:
            print(f"[lpa] Reached max iterations ({max_iter})")

        return node_labels

    # No seeds: use networkx built-in LPA
    try:
        communities = nx.algorithms.community.asyn_lpa_communities(G, weight="weight", seed=42)
        part = {}
        for cid, comm in enumerate(communities):
            for node in comm:
                part[node] = cid
        print(f"[lpa] Label Propagation produced {len(set(part.values()))} communities")
        return part
    except Exception as e:
        print(f"[lpa] LPA failed: {e}, falling back to greedy modularity")
        comms = nx.algorithms.community.greedy_modularity_communities(G, weight="weight")
        return {n: cid for cid, c in enumerate(comms) for n in c}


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


def name_services(groups, ci, seeds_reverse=None):
    """Name services. If seeds were used, prefer seed-based names."""
    names = {}
    for i, (cid, classes) in enumerate(sorted(groups.items(), key=lambda x: -len(x[1]))):
        # Check if any seed label maps to this community
        if seeds_reverse and cid in seeds_reverse:
            name = seeds_reverse[cid]
        else:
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

def label_propagation_split(output_dir, class_info_path="", data_path="",
                            seeds_path="", cw=CALL_WEIGHT, iw=INHERIT_WEIGHT,
                            min_sz=MIN_SVC_SIZE, max_iter=MAX_ITER,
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
            print("[lpa] Auto-detected classInfo.json")
            ci = load_class_info(p1)
        elif os.path.exists(p2):
            print("[lpa] Auto-detected data.json")
            ci = load_data_json(p2)
        else:
            print("[lpa] Error: No input data found. Provide --class-info or --data,\n"
                  "      or ensure classInfo.json / data.json exists in output_dir.")
            sys.exit(1)
    if not ci:
        print("[lpa] Error: No classes in input"); sys.exit(1)

    # 2. Load seeds (optional)
    seeds = None
    if seeds_path and os.path.exists(seeds_path):
        seeds = _load_json(seeds_path)
        print(f"[lpa] Loaded {len(seeds)} seed labels from {seeds_path}")
    elif not seeds_path:
        sp = os.path.join(output_dir, "seeds.json")
        if os.path.exists(sp):
            seeds = _load_json(sp)
            print(f"[lpa] Auto-detected seeds.json — {len(seeds)} seed labels")

    # 3. Build graph
    G = build_graph(ci, cw, iw)
    print(f"[lpa] Graph: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")
    if G.number_of_nodes() == 0:
        print("[lpa] Warning: empty graph"); return {}

    # 4. Community detection via Label Propagation
    part = detect_communities_lpa(G, seeds, max_iter)
    # Assign isolated nodes
    mx = max(part.values(), default=-1)
    for n in G.nodes():
        if n not in part:
            mx += 1
            part[n] = mx
    part = merge_small(G, part, min_sz)

    # 5. Group & name
    groups = {}
    for n, c in part.items():
        groups.setdefault(c, []).append(n)

    # Build reverse seed map for naming
    seeds_reverse = None
    if seeds:
        label_to_cid = {}
        for node, label in seeds.items():
            if node in part:
                cid = part[node]
                if cid not in label_to_cid:
                    label_to_cid[cid] = label
        seeds_reverse = label_to_cid

    svc_names = name_services(groups, ci, seeds_reverse)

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

    # 7. Metrics
    m = compute_metrics(G, part)
    print(f"\n{'='*60}")
    print(f"  Label Propagation Microservice Split Result")
    print(f"{'='*60}")
    print(f"  Classes       : {len(ci)}")
    print(f"  Services      : {len(result)}")
    print(f"  Modularity    : {m['modularity']:.4f}")
    print(f"  Cohesion      : {m['cohesion']:.4f}")
    print(f"  Coupling      : {m['coupling']:.4f}")
    print(f"  Balance CV    : {m['balance_cv']:.4f}")
    print(f"  Service sizes : {m['sizes']}")
    if seeds:
        print(f"  Seed labels   : {len(seeds)} (semi-supervised)")
    print(f"{'='*60}")
    for s, fs in sorted(result.items(), key=lambda x: -len(x[1])):
        print(f"  {s} ({len(fs)} files)")
    print(f"{'='*60}")

    # 8. Save
    os.makedirs(output_dir, exist_ok=True)
    out = os.path.join(output_dir, "sum_microservice.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print(f"\n[lpa] Saved: {out}")

    detail = {"method": "label_propagation",
              "parameters": {"call_weight": cw, "inherit_weight": iw,
                             "min_service_size": min_sz, "max_iterations": max_iter,
                             "semi_supervised": seeds is not None},
              "metrics": m,
              "services": {s: {"size": len(fs), "files": fs} for s, fs in result.items()}}
    dp = os.path.join(output_dir, "partition_detail.json")
    with open(dp, "w", encoding="utf-8") as f:
        json.dump(detail, f, indent=2, ensure_ascii=False)
    print(f"[lpa] Saved: {dp}")
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Label Propagation microservice splitting")
    p.add_argument("output_dir", help="Output dir (also default input location)")
    p.add_argument("--class-info", default="", help="classInfo.json path")
    p.add_argument("--data", default="", help="data.json path")
    p.add_argument("--seeds", default="", help="seeds.json path (optional, for semi-supervised)")
    p.add_argument("--call-weight", type=int, default=CALL_WEIGHT)
    p.add_argument("--inherit-weight", type=int, default=INHERIT_WEIGHT)
    p.add_argument("--min-service-size", type=int, default=MIN_SVC_SIZE)
    p.add_argument("--max-iter", type=int, default=MAX_ITER)
    p.add_argument("--target-path", default="", help="Project root for resolving relative paths")
    a = p.parse_args()
    label_propagation_split(a.output_dir, a.class_info, a.data, a.seeds,
                            a.call_weight, a.inherit_weight, a.min_service_size,
                            a.max_iter, a.target_path)
