# Louvain 社区发现微服务拆分算法

## 算法简介

基于 Louvain 社区发现的微服务自动拆分算法。将类依赖关系建模为加权无向图，通过社区检测自动划分微服务边界。

- **原理**：节点 = 类，边 = 依赖关系（调用权重 2，继承权重 3）。Louvain 算法最大化模块化度，自动聚类为社区。
- **特点**：快速、确定性、零 API 成本、输出质量指标。
- **适用场景**：Java 项目快速探索、大规模代码库初步拆分。

## 前置条件

- Python 3.13+
- 依赖包：`networkx`、`python-louvain`（已在 skill 的 `pyproject.toml` 中声明）
- 输入数据：`classInfo.json` 或 `data.json`（由 Phase 2 依赖提取产出）

## 输入格式

支持两种输入格式（自动检测）：

**classInfo.json**（字典格式）：
```json
{
  "com.example.UserService": {
    "dependencies": { "com.example.UserDao": "call" },
    "extendsAndImplements": ["com.example.BaseService"],
    "filePath": "src/main/java/com/example/UserService.java"
  }
}
```

**data.json**（数组格式）：
```json
[
  {
    "id": 0,
    "qualifiedName": "com.example.UserService",
    "dependencies": [1, 2],
    "edge_types": ["call", "extends"],
    "filePath": "src/main/java/com/example/UserService.java"
  }
]
```

## 运行方式

```bash
# 基本运行（自动检测 OUTPUT_DIR 下的 classInfo.json 或 data.json）
uv run --project <SKILL_DIR> <ALGORITHM_DIR>/algorithm_split.py <OUTPUT_DIR>

# 指定输入文件
uv run --project <SKILL_DIR> <ALGORITHM_DIR>/algorithm_split.py <OUTPUT_DIR> --class-info <path/to/classInfo.json>
uv run --project <SKILL_DIR> <ALGORITHM_DIR>/algorithm_split.py <OUTPUT_DIR> --data <path/to/data.json>
```

其中：
- `<SKILL_DIR>` = `${CLAUDE_PLUGIN_ROOT}/skills/microservice-split`
- `<ALGORITHM_DIR>` = `<SKILL_DIR>/scripts/algorithms/louvain`
- `<OUTPUT_DIR>` = `<SKILL_DIR>/results`

## 可选参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--call-weight` | 2 | 方法调用依赖的边权重 |
| `--inherit-weight` | 3 | 继承/实现依赖的边权重 |
| `--min-service-size` | 2 | 最小服务类数量，小于此值的服务将被合并到最近邻 |
| `--target-path` | （空） | 项目根路径，用于解析相对文件路径为绝对路径 |

## 输出

运行后在 `<OUTPUT_DIR>` 下产出：

| 文件 | 说明 |
|------|------|
| `sum_microservice.json` | 拆分结果：`{ "服务名": ["文件路径", ...] }` |
| `partition_detail.json` | 详细信息：算法参数、质量指标、各服务文件列表 |

### 质量指标说明

| 指标 | 含义 | 理想值 |
|------|------|--------|
| modularity | 模块化度，社区结构强度 | > 0.3 |
| cohesion | 内聚度，服务内部依赖占比 | 越高越好 |
| coupling | 耦合度，服务间依赖占比 | 越低越好 |
| balance_cv | 服务大小均衡度（变异系数） | 越低越好 |

## 调参建议

- 如果服务数量过少：降低 `--call-weight` 或 `--inherit-weight`
- 如果服务数量过多：提高 `--min-service-size`
- 如果继承关系不重要：设置 `--inherit-weight 1`
