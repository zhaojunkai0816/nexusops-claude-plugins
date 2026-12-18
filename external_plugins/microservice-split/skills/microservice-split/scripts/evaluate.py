"""
evaluate.py
对微服务划分结果进行评估，计算多项聚类/图分割质量指标。

评估指标：
  1. 模块度 (Modularity Q)      — 衡量社区划分质量的经典指标，范围 [-0.5, 1]，越高越好
  2. 内聚度 (Cohesion)          — 微服务内部边权重占总权重的比例，越高越好
  3. 耦合度 (Coupling)          — 微服务之间边权重占总权重的比例，越低越好
  4. 平衡性 (Balance - CV)      — 各微服务大小的变异系数，越低越均匀
  5. 服务数量 (Service Count)   — 划分出的微服务总数
  6. 最大/最小/平均服务大小

输入：
  --partition    partition.json（split.py 的输出）
  --class-info   classInfo.json（用于构建静态图）
  --output       evaluation.json（输出评估结果）

用法：
  python evaluate.py --partition partition.json --class-info classInfo.json
"""

import json
import os
import math
import sys
import io
import argparse
import networkx as nx

# Fix Windows console encoding
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')


# ─────────────────────────────────────────────────────────────────────────────
# 数据加载（与 split.py 保持一致）
# ─────────────────────────────────────────────────────────────────────────────

STATIC_CALL_WEIGHT = 2
STATIC_INHERIT_WEIGHT = 3


def load_json(path: str) -> dict | list:
    if not path or not os.path.exists(path):
        return {}
    with open(path, "r", encoding="utf-8-sig") as f:
        return json.load(f)


def build_graph(class_info: dict) -> nx.Graph:
    """构建与 split.py 完全相同的加权无向图。"""
    G = nx.Graph()

    for qname, info in class_info.items():
        G.add_node(qname)
        for dep_qname in info.get("dependencies", {}).keys():
            if dep_qname in class_info:
                _add_weight(G, qname, dep_qname, STATIC_CALL_WEIGHT)
        for parent in info.get("extendsAndImplements", []):
            if parent in class_info:
                _add_weight(G, qname, parent, STATIC_INHERIT_WEIGHT)

    return G


def _add_weight(G: nx.Graph, u: str, v: str, w: int):
    if G.has_edge(u, v):
        G[u][v]["weight"] += w
    else:
        G.add_edge(u, v, weight=w)


# ─────────────────────────────────────────────────────────────────────────────
# 评估指标
# ─────────────────────────────────────────────────────────────────────────────

def compute_modularity(G: nx.Graph, partition: dict) -> float:
    """
    计算 Newman-Girvan 模块度 Q。
    partition: { "0": [nodes], "1": [nodes], ... }
    未出现在任何分区中的节点按单例社区计入，避免 networkx 抛
    NotAPartition 后结果被兜底为假值 0.0。
    """
    communities = [set(nodes) for nodes in partition.values()]
    covered = set().union(*communities) if communities else set()
    for node in G.nodes:
        if node not in covered:
            communities.append({node})
    try:
        return nx.algorithms.community.modularity(G, communities, weight="weight")
    except Exception as e:
        print(f"[eval] 警告: 模块度计算失败({e})，结果记为 nan")
        return float("nan")


def compute_cohesion_coupling(G: nx.Graph, partition: dict):
    """
    计算内聚度和耦合度。
    内聚度 = Σ(微服务内部边权重) / Σ(所有边权重)
    耦合度 = Σ(微服务之间边权重) / Σ(所有边权重)
    """
    # 建立节点 → 服务映射
    node_to_service = {}
    for sid, nodes in partition.items():
        for n in nodes:
            node_to_service[n] = sid

    total_weight = 0.0
    intra_weight = 0.0
    inter_weight = 0.0

    for u, v, data in G.edges(data=True):
        w = data.get("weight", 1)
        total_weight += w
        su = node_to_service.get(u)
        sv = node_to_service.get(v)
        if su is not None and sv is not None and su == sv:
            intra_weight += w
        else:
            inter_weight += w

    if total_weight == 0:
        return 0.0, 0.0

    cohesion = intra_weight / total_weight
    coupling = inter_weight / total_weight
    return cohesion, coupling


def compute_balance(partition: dict) -> dict:
    """
    计算各微服务大小的统计信息。
    返回 { mean, std, cv, min, max, sizes }
    cv = std / mean（变异系数，越小越均匀）
    """
    sizes = [len(nodes) for nodes in partition.values()]
    n = len(sizes)
    if n == 0:
        return {"mean": 0, "std": 0, "cv": 0, "min": 0, "max": 0, "sizes": []}

    mean = sum(sizes) / n
    variance = sum((s - mean) ** 2 for s in sizes) / n
    std = math.sqrt(variance)
    cv = std / mean if mean > 0 else 0

    return {
        "mean": round(mean, 2),
        "std": round(std, 2),
        "cv": round(cv, 4),
        "min": min(sizes),
        "max": max(sizes),
        "sizes": sorted(sizes, reverse=True),
    }


# ─────────────────────────────────────────────────────────────────────────────
# 主流程
# ─────────────────────────────────────────────────────────────────────────────

def evaluate(
    partition_path: str,
    class_info_path: str = "",
    output_path: str = "evaluation.json",
) -> dict:
    # 1. 读取划分结果
    print(f"[eval] 读取划分结果：{partition_path}")
    partition = load_json(partition_path)
    if not partition:
        print("[eval] 错误：partition.json 为空或不存在")
        return {}

    total_classes = sum(len(v) for v in partition.values())
    num_services = len(partition)
    print(f"[eval] 共 {num_services} 个微服务，{total_classes} 个类")

    # 2. 构建图（用于计算图相关指标）
    class_info = load_json(class_info_path) if class_info_path else {}

    G = build_graph(class_info)
    print(f"[eval] 评估图节点数：{G.number_of_nodes()}，边数：{G.number_of_edges()}")

    # 3. 计算指标
    modularity = compute_modularity(G, partition)
    cohesion, coupling = compute_cohesion_coupling(G, partition)
    balance = compute_balance(partition)

    result = {
        "service_count": num_services,
        "total_classes": total_classes,
        "modularity": round(modularity, 4),
        "cohesion": round(cohesion, 4),
        "coupling": round(coupling, 4),
        "balance_cv": balance["cv"],
        "balance_detail": balance,
        "services": {
            sid: {"size": len(nodes), "classes": nodes}
            for sid, nodes in partition.items()
        },
    }

    # 4. 打印
    print(f"\n{'='*60}")
    print(f"  微服务划分评估报告")
    print(f"{'='*60}")
    print(f"  微服务数量      : {num_services}")
    print(f"  类总数          : {total_classes}")
    print(f"  模块度 (Q)      : {result['modularity']:.4f}  (范围 [-0.5, 1], 越高越好)")
    print(f"  内聚度          : {result['cohesion']:.4f}  (越高越好)")
    print(f"  耦合度          : {result['coupling']:.4f}  (越低越好)")
    print(f"  平衡性 CV       : {result['balance_cv']:.4f}  (越低越均匀)")
    print(f"  服务大小分布    : {balance['sizes']}")
    print(f"  最大/最小/平均  : {balance['max']} / {balance['min']} / {balance['mean']}")
    print(f"{'='*60}")

    # 5. 输出
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print(f"\n[eval] 评估结果已写入：{output_path}")

    return result


# ─────────────────────────────────────────────────────────────────────────────
# CLI
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

    parser = argparse.ArgumentParser(
        description="微服务划分结果评估（模块度、内聚度、耦合度、平衡性）"
    )
    parser.add_argument(
        "--partition",
        default=os.path.join(BASE_DIR, "partition.json"),
        help="partition.json 路径",
    )
    parser.add_argument(
        "--class-info",
        default="",
        help="classInfo.json 路径（用于构建评估图）",
    )
    parser.add_argument(
        "--output",
        default=os.path.join(BASE_DIR, "evaluation.json"),
        help="评估结果输出路径（默认：evaluation.json）",
    )
    args = parser.parse_args()

    evaluate(
        partition_path=args.partition,
        class_info_path=args.class_info,
        output_path=args.output,
    )
