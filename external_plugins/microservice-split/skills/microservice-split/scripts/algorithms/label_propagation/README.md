# Label Propagation 标签传播微服务拆分算法

## 算法简介

基于异步标签传播算法（Asynchronous Label Propagation Algorithm, LPA）的微服务拆分。将类依赖关系建模为加权无向图，通过标签在邻居间的传播自动形成社区划分。

- **原理**：每个节点初始持有唯一标签，迭代中每个节点采纳其加权邻居中最多的标签，直到收敛。
- **特点**：
  - 仅依赖 `networkx`，无额外依赖
  - 支持**半监督模式**：可通过 `seeds.json` 预设部分类的服务归属，算法将传播这些标签到其余节点
  - 速度极快，适合大规模代码库
  - 非确定性（多次运行可能略有不同）
- **与 Louvain 的区别**：LPA 倾向产生更少、更大的社区；Louvain 优化模块化度，划分更均匀。LPA 支持半监督，Louvain 不支持。

## 前置条件

- Python 3.13+
- 依赖包：`networkx`（已在 skill 的 `pyproject.toml` 中声明，无需额外安装）
- 输入数据：`classInfo.json` 或 `data.json`（由 Phase 2 依赖提取产出）
- 可选：`seeds.json`（半监督种子标签）

## 输入格式

### 依赖数据（必需，二选一）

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

### 种子标签（可选，半监督模式）

**seeds.json**：预设部分类的服务归属，格式为 `{ "全限定类名": "服务名" }`：
```json
{
  "com.example.UserService": "UserService",
  "com.example.UserDao": "UserService",
  "com.example.OrderService": "OrderService",
  "com.example.OrderDao": "OrderService"
}
```

将 `seeds.json` 放入 `<OUTPUT_DIR>` 下可自动检测，或通过 `--seeds` 参数指定路径。

## 运行方式

```bash
# 基本运行（自动检测 OUTPUT_DIR 下的 classInfo.json 或 data.json）
uv run --project <SKILL_DIR> <ALGORITHM_DIR>/label_propagation_split.py <OUTPUT_DIR>

# 指定输入文件
uv run --project <SKILL_DIR> <ALGORITHM_DIR>/label_propagation_split.py <OUTPUT_DIR> --class-info <path/to/classInfo.json>
uv run --project <SKILL_DIR> <ALGORITHM_DIR>/label_propagation_split.py <OUTPUT_DIR> --data <path/to/data.json>

# 半监督模式（提供种子标签）
uv run --project <SKILL_DIR> <ALGORITHM_DIR>/label_propagation_split.py <OUTPUT_DIR> --seeds <path/to/seeds.json>
```

其中：
- `<SKILL_DIR>` = `${CLAUDE_PLUGIN_ROOT}/skills/microservice-split`
- `<ALGORITHM_DIR>` = `<SKILL_DIR>/scripts/algorithms/label_propagation`
- `<OUTPUT_DIR>` = `<SKILL_DIR>/results`

## 可选参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--call-weight` | 2 | 方法调用依赖的边权重 |
| `--inherit-weight` | 3 | 继承/实现依赖的边权重 |
| `--min-service-size` | 2 | 最小服务类数量，小于此值的服务将被合并到最近邻 |
| `--max-iter` | 100 | 标签传播最大迭代次数 |
| `--seeds` | （空） | 种子标签文件路径（半监督模式） |
| `--target-path` | （空） | 项目根路径，用于解析相对文件路径为绝对路径 |

## 输出

运行后在 `<OUTPUT_DIR>` 下产出：

| 文件 | 说明 |
|------|------|
| `sum_microservice.json` | 拆分结果：`{ "服务名": ["文件路径", ...] }` |
| `partition_detail.json` | 详细信息：算法参数、质量指标、半监督标记、各服务文件列表 |

### 质量指标说明

| 指标 | 含义 | 理想值 |
|------|------|--------|
| modularity | 模块化度，社区结构强度 | > 0.3 |
| cohesion | 内聚度，服务内部依赖占比 | 越高越好 |
| coupling | 耦合度，服务间依赖占比 | 越低越好 |
| balance_cv | 服务大小均衡度（变异系数） | 越低越好 |

## 使用场景建议

- **无先验知识**：直接运行，LPA 自动划分
- **有领域知识**：编写 `seeds.json` 将关键类预设到已知服务，LPA 将这些标签传播到关联类，实现半监督拆分
- **与 Louvain 对比**：两种算法产出格式一致，可分别运行后比较结果选择更优方案
