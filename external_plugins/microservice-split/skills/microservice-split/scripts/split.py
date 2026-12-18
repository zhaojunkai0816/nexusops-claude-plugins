"""
split.py
基于静态依赖（classInfo.json）使用加权无向图的 Louvain 社区发现算法，
将类划分到若干微服务中。

算法概述：
  1. 读取 classInfo.json，构建加权无向图（call=2，extends/implements=3）
  2. 使用 Louvain（python-louvain）社区发现；缺失时降级为 greedy_modularity
  3. 后处理：孤立类聚合为单个"遗留"社区；过小社区（< --min-service-size）并入边界权重最强的邻居
  4. 输出 partition.json：{ "0": ["全限定名", ...], ... }
     （另输出 partition_named.json，含按包名主特征生成的建议服务名）

用法：
  python split.py --class-info classInfo.json --output partition.json [--min-service-size 2]
"""

import json
import os
import sys
import io
import argparse
import networkx as nx

# Fix Windows console encoding
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# ─────────────────────────────────────────────────────────────────────────────
# 默认权重常量
# ─────────────────────────────────────────────────────────────────────────────
STATIC_CALL_WEIGHT    = 2   # 静态 call 依赖的基础权重
STATIC_INHERIT_WEIGHT = 3   # 继承/实现关系的基础权重（内聚性更强）


# ─────────────────────────────────────────────────────────────────────────────
# 1. 读取 classInfo.json
# ─────────────────────────────────────────────────────────────────────────────

def load_class_info(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


# ─────────────────────────────────────────────────────────────────────────────
# 2. 构建加权无向图
# ─────────────────────────────────────────────────────────────────────────────

def build_graph(
    class_info: dict,
    static_call_weight: int = STATIC_CALL_WEIGHT,
    static_inherit_weight: int = STATIC_INHERIT_WEIGHT,
) -> nx.Graph:
    """
    将静态依赖合并为加权无向图。
    节点 = 类的全限定名
    边权重 = 静态权重之和（无向，两方向合并）
    """
    G = nx.Graph()

    # ── 添加所有类节点 ──
    for qname, info in class_info.items():
        G.add_node(qname, typeKind=info.get("typeKind", ""), filePath=info.get("filePath", ""))

    # ── 添加静态依赖边（call）──
    for qname, info in class_info.items():
        for dep_qname in info.get("dependencies", {}).keys():
            # 只在两端都出现在 classInfo 中才建边（过滤框架类）
            if dep_qname in class_info:
                _add_edge_weight(G, qname, dep_qname, static_call_weight)

    # ── 添加继承/实现边 ──
    for qname, info in class_info.items():
        for parent in info.get("extendsAndImplements", []):
            if parent in class_info:
                _add_edge_weight(G, qname, parent, static_inherit_weight)

    return G


def _add_edge_weight(G: nx.Graph, u: str, v: str, w: int):
    """向无向图 G 中 (u, v) 边累加权重 w。"""
    if G.has_edge(u, v):
        G[u][v]["weight"] += w
    else:
        G.add_edge(u, v, weight=w)


# ─────────────────────────────────────────────────────────────────────────────
# 3. 社区划分
# ─────────────────────────────────────────────────────────────────────────────

def partition_graph(G: nx.Graph, seed: int = 42) -> dict:
    """
    对图 G 进行社区划分，返回 {node: community_id} 的字典。

    优先使用 python-louvain（community 库），若未安装则降级为
    NetworkX 内置的 greedy_modularity_communities。
    """
    if G.number_of_nodes() == 0:
        return {}

    # ── 尝试 Louvain ──
    try:
        import community as community_louvain  # python-louvain
        partition = community_louvain.best_partition(G, weight="weight", random_state=seed)
        print(f"[split] 使用 Louvain 算法进行社区划分（random_state={seed}）")
        return partition
    except ImportError:
        pass

    # ── 降级：greedy modularity ──
    print("[split] python-louvain 未安装，降级使用 greedy_modularity_communities")
    communities = nx.algorithms.community.greedy_modularity_communities(G, weight="weight")
    partition = {}
    for cid, community in enumerate(communities):
        for node in community:
            partition[node] = cid
    return partition


# ─────────────────────────────────────────────────────────────────────────────
# 4. 孤立节点与过小社区处理（碎片化治理）
# ─────────────────────────────────────────────────────────────────────────────

def assign_isolated_nodes(G: nx.Graph, partition: dict) -> dict:
    """
    对图中没有出现在 partition 里的孤立节点（degree=0），聚合到同一个
    "遗留"社区，避免产生一批单类服务。
    """
    max_id = max(partition.values(), default=-1)
    isolated_id = max_id + 1
    for node in G.nodes():
        if node not in partition:
            partition[node] = isolated_id
    return partition


def group_isolated_communities(G: nx.Graph, partition: dict) -> dict:
    """
    将所有成员均为孤立节点（degree=0）的社区聚合为一个"遗留"社区
    （Louvain 会为孤立节点各分配一个社区，这里将其收敛）。
    """
    isolated_comms = set()
    for c in set(partition.values()):
        members = [n for n, cc in partition.items() if cc == c]
        if members and all(G.degree(n) == 0 for n in members):
            isolated_comms.add(c)
    if len(isolated_comms) <= 1:
        return partition
    keep_id = min(isolated_comms)
    for node in list(partition.keys()):
        if partition[node] in isolated_comms:
            partition[node] = keep_id
    return partition


def merge_small_communities(G: nx.Graph, partition: dict, min_size: int) -> dict:
    """
    将规模小于 min_size 的社区并入边界权重总和最大的邻居社区。
    无邻居的孤立社区保持原样；min_size <= 1 时关闭合并。
    返回 {node: community_id}。
    """
    if min_size <= 1:
        return partition

    node2comm = dict(partition)

    def comm_sizes() -> dict:
        s = {}
        for c in node2comm.values():
            s[c] = s.get(c, 0) + 1
        return s

    unmergeable = set()
    while True:
        sizes = comm_sizes()
        small = [c for c, n in sizes.items() if n < min_size and c not in unmergeable]
        if not small:
            break
        c = min(small, key=lambda x: (sizes[x], x))
        boundary = {}
        for u, v, data in G.edges(data=True):
            cu, cv = node2comm.get(u), node2comm.get(v)
            if cu is None or cv is None or cu == cv:
                continue
            if cu == c:
                boundary[cv] = boundary.get(cv, 0) + data.get("weight", 1)
            elif cv == c:
                boundary[cu] = boundary.get(cu, 0) + data.get("weight", 1)
        if not boundary:
            unmergeable.add(c)
            continue
        target = max(boundary, key=lambda t: (boundary[t], -t))
        for node in list(node2comm.keys()):
            if node2comm[node] == c:
                node2comm[node] = target
    return node2comm


# ─────────────────────────────────────────────────────────────────────────────
# 5. 输出格式与服务命名
# ─────────────────────────────────────────────────────────────────────────────

def partition_to_services(partition: dict) -> dict:
    """
    将 {node: community_id} 转换为 {"0": [node, ...], "1": [...], ...}
    社区 id 重新从 0 开始连续编号。
    """
    groups: dict[int, list] = {}
    for node, cid in partition.items():
        groups.setdefault(cid, []).append(node)

    # 重新编号（按组内第一个节点的字典序排列各组，保证输出稳定）
    sorted_groups = sorted(groups.values(), key=lambda g: sorted(g)[0])
    return {str(i): sorted(g) for i, g in enumerate(sorted_groups)}


def suggest_service_names(services: dict) -> dict:
    """
    按包名主特征为每个社区给出建议服务名（仅命名建议，不改变分组）。
    出现频率 > 80% 的包段视为全局前缀（如 com/org/公司名）并被排除。
    """
    from collections import Counter

    all_segments = Counter()
    total = 0
    for classes in services.values():
        for qname in classes:
            total += 1
            for seg in qname.split(".")[:-1]:
                all_segments[seg] += 1
    total = total or 1
    global_segments = {seg for seg, n in all_segments.items() if n > total * 0.8}

    names = {}
    for sid, classes in services.items():
        counter = Counter()
        for qname in classes:
            for seg in qname.split(".")[:-1]:
                if seg not in global_segments:
                    counter[seg] += 1
        token = counter.most_common(1)[0][0] if counter else "service"
        names[sid] = f"{token}-service"

    used = set()
    for sid in sorted(names, key=lambda value: int(value)):
        base = names[sid]
        name, suffix = base, 2
        while name in used:
            name = f"{base}-{suffix}"
            suffix += 1
        names[sid] = name
        used.add(name)
    return names


# ─────────────────────────────────────────────────────────────────────────────
# 主流程
# ─────────────────────────────────────────────────────────────────────────────

def split(
    class_info_path: str = "",
    output_path: str = "partition.json",
    static_call_weight: int = STATIC_CALL_WEIGHT,
    static_inherit_weight: int = STATIC_INHERIT_WEIGHT,
    min_service_size: int = 2,
    seed: int = 42,
) -> dict:
    if not class_info_path:
        raise ValueError("必须提供 --class-info")
    print(f"[split] 读取 classInfo：{class_info_path}")
    class_info = load_class_info(class_info_path)
    print(f"[split] 共 {len(class_info)} 个类/接口")

    # 构建图
    G = build_graph(class_info, static_call_weight, static_inherit_weight)
    print(f"[split] 图节点数：{G.number_of_nodes()}，边数：{G.number_of_edges()}")

    if G.number_of_nodes() == 0:
        print("[split] 警告：图中没有节点，无法划分")
        return {}

    # 社区划分
    partition = partition_graph(G, seed)

    # 补充孤立节点（聚合为单个"遗留"社区）
    partition = assign_isolated_nodes(G, partition)

    # 孤立社区聚合 + 过小社区合并（碎片化治理）
    partition = group_isolated_communities(G, partition)
    before = len(set(partition.values()))
    partition = merge_small_communities(G, partition, min_service_size)
    after = len(set(partition.values()))
    if after < before:
        print(f"[split] 小社区合并（min_service_size={min_service_size}）：{before} -> {after} 个社区")

    # 转换格式
    services = partition_to_services(partition)
    names = suggest_service_names(services)
    print(f"[split] 划分出 {len(services)} 个微服务")
    for sid, classes in services.items():
        print(f"  微服务 {sid}（建议名称: {names[sid]}，{len(classes)} 个类）：{classes}")

    # 输出（partition.json 保持 {id: [...]} 契约；另产出带建议名称的 partition_named.json）
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(services, f, indent=2, ensure_ascii=False)
    print(f"[split] 结果已写入：{output_path}")
    named_path = output_path.rsplit(".", 1)[0] + "_named.json"
    named = {names[sid]: classes for sid, classes in services.items()}
    with open(named_path, "w", encoding="utf-8") as f:
        json.dump(named, f, indent=2, ensure_ascii=False)
    print(f"[split] 命名建议已写入：{named_path}")

    return services


# ─────────────────────────────────────────────────────────────────────────────
# CLI
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    DEFAULT_CLASS_INFO = os.path.join(
        BASE_DIR, "dependency-extractor", "result", "classInfo.json"
    )
    DEFAULT_OUTPUT = os.path.join(BASE_DIR, "partition.json")

    parser = argparse.ArgumentParser(description="基于静态依赖的 Louvain 微服务划分算法")
    parser.add_argument(
        "--class-info",
        default=DEFAULT_CLASS_INFO,
        help="classInfo.json 路径（必需）",
    )
    parser.add_argument(
        "--output",
        default=DEFAULT_OUTPUT,
        help="输出的 partition.json 路径（默认：partition.json）",
    )
    parser.add_argument(
        "--static-call-weight",
        type=int,
        default=STATIC_CALL_WEIGHT,
        help=f"静态 call 边的基础权重（默认：{STATIC_CALL_WEIGHT}）",
    )
    parser.add_argument(
        "--static-inherit-weight",
        type=int,
        default=STATIC_INHERIT_WEIGHT,
        help=f"继承/实现边的基础权重（默认：{STATIC_INHERIT_WEIGHT}）",
    )
    parser.add_argument(
        "--min-service-size",
        type=int,
        default=2,
        help="小于该规模的社区并入边界权重最强的邻居（默认：2；1=关闭合并）",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Louvain random_state（默认：42）",
    )

    args = parser.parse_args()
    split(
        class_info_path=args.class_info,
        output_path=args.output,
        static_call_weight=args.static_call_weight,
        static_inherit_weight=args.static_inherit_weight,
        min_service_size=args.min_service_size,
        seed=args.seed,
    )
