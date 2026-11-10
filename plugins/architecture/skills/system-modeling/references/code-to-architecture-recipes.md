# 从代码反推架构配方

## 入口清单

按语言/栈找这些证据，逐项记录路径与置信度：

| 证据 | 典型位置 | 证明什么 |
| --- | --- | --- |
| 构建/包清单 | `pom.xml`、`build.gradle`、`package.json`、`pyproject.toml`、`go.mod` | 模块、依赖、技术栈 |
| 服务入口 | `main`、`Application`、`app.py`、`server.ts` | 可运行单元 |
| 路由/控制器 | controller、router、handler、views | 对外接口 |
| API 契约 | OpenAPI、AsyncAPI、Protobuf、GraphQL schema | 接口与事件契约 |
| 数据访问 | repository、DAO、ORM model、migration | 数据存储与 schema |
| 消息 | 生产者/消费者、topic、queue 配置 | 异步集成 |
| 外部客户端 | HTTP client、SDK、feign、fetch wrapper | 外部系统依赖 |
| 配置 | env、yaml、config server、feature flag | 环境与开关 |
| 部署 | Dockerfile、compose、Helm、K8s、Terraform | 运行时拓扑 |
| 测试 | 集成测试、契约测试、fixture | 已验证行为与样本 |

## 反推顺序

1. **可运行单元**：几个服务/应用？各自入口在哪？
2. **对外接口**：路由/契约/事件。
3. **数据所有权**：每个服务写哪些库/表；跨库访问是风险信号。
4. **集成关系**：同步调用、异步消息、共享存储、文件交换。
5. **横切能力**：鉴权、日志、配置、任务调度。
6. **部署形态**：容器/进程/无服务器；环境。

## 置信度判定

| 证据组合 | 置信度 |
| --- | --- |
| 入口 + 路由 + 契约/测试 | high |
| 入口 + 命名/目录 + 部分路由 | medium |
| 仅目录/命名/README | low |
| 无证据但业务上应有 | unknown |

## 不要推断的事

- 目录结构 ≠ 运行时边界。
- 工具类包 ≠ 独立服务。
- 共享库 ≠ 共享数据库。
- 命名像微服务 ≠ 独立部署。
- README 架构图 ≠ 现状（可能过期）。
- 有表/字段 ≠ 有对应业务动作。

## 输出

- 证据表（证据 → 路径 → 置信度）。
- 现状模型节点/边（带 sourceRefs）。
- 未知清单与验证动作。
- 建议视图：上下文、容器、模块依赖。

## 检查

- [ ] 每个可运行单元有入口证据。
- [ ] 数据所有权有 schema/读写证据。
- [ ] 集成关系有客户端/配置/契约证据。
- [ ] 目录/README 推断已降置信度。
- [ ] 未知项已列。
