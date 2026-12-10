# 插件配置规范

> 插件可配置行为全部项目级、工具中立，收口三文件：`project.yaml`（共享，入库）/ `project.local.yaml`（机器私有，gitignore）/ `project.example.yaml`（模板，入库），顶层 `nexusops:` 分节。

> 工具原生 / 外部服务载体不纳入（MCP 的 `.mcp.json`、数据库连接等由各工具自管）；禁 frontmatter 配置；禁 bash sed/awk 解析 YAML。裁定背景见 [`adr-20261117-plugin-form-and-config.md`](../../docs/decisions/adr-20261117-plugin-form-and-config.md)。

## 一、载体

| 场景 | 载体 | 解析 |
| --- | --- | --- |
| 团队共享（CLI 运行配置 / 规则豁免 / 插件开关 / 知识库索引） | `project.yaml`（入库） | `nexusops-plugins` CLI |
| 机器私有（绝对路径 / 仓库路径 / 本机覆盖） | `project.local.yaml`（gitignore） | 同上，深合并覆盖 |
| 模板 | `project.example.yaml`（入库） | 只放占位符 / 空值 |
| MCP / 工具自管 | `.mcp.json` / 工具自己的文件 | 工具原生，不纳入统一 |

- 统一单文件：不再散在 `.claude/<plugin>.yaml`、`project.local`（KEY=value）、插件私有环境变量。
- 分节与字段唯一真相源是仓库根 `project.example.yaml`；本文件不复制字段表。
- 不建用户级自造配置文件（`~/.claude/nexusops.*`）；用户级只用官方 settings。

## 二、共享与机器私有

- `project.yaml`：纯 YAML、无 `---` 包裹；键名 snake_case；数组深合并时整体替换、不拼接。
- `project.local.yaml` 与 `project.yaml` 同结构，读取时深合并覆盖（local 优先）；缺文件是无覆盖，不报错。
- `project.example.yaml` 只放占位符 / 空值，禁真实凭据；`.gitignore` 排除 `project.local.yaml`。
- 规则豁免唯一载体 `nexusops.exemptions`：docs check、`nexusops-plugins lint`、`repo-lint` 读同一份；优先 `exemptions.ignore`（规则 ID + 路径 glob + reason），各消费方只消费本域规则，异域静默跳过。

## 三、解析责任（硬约束）

- 统一由 `nexusops-plugins` CLI 解析并深合并；bash hook 不解析 YAML（`source` / sed / awk 是红线），hook 退化为哑启动器调 CLI。
- shell 取值两条统一入口：`nexusops-plugins env`（展平 `nexusops.env` 供 `eval`）、`nexusops-plugins config <点分路径>`。
- 发现顺序：从当前目录向上找 `project.yaml` 取首个命中；`project.local.yaml` 同目录。
- 可执行文件覆盖：`NEXUSOPS_RULES_BIN`（CLI）、`NEXUSOPS_HOST_BIN`（host），名字是稳定契约不改。
- 缺失语义：`project.yaml` 缺失 → CLI 内置默认，不阻塞；分节含 `enabled`，`true` 启用、缺省 / `false` 静默跳过；YAML 语法错 → 工具如实报，hook 按失败静默。
- 凭据只放 `project.local.yaml` 或插件 `userConfig`（`sensitive: true` 进安全存储）；禁进 git，文档用占位符。

## 红线

- 禁用户级自造配置文件；禁依赖某一家工具的 settings 注入读配置。
- 禁凭据进插件 git 仓库或 tracked 文件。
- 禁 bash hook 解析 YAML；禁配置用 frontmatter。
- 禁 committed `.mcp.json` / 配置模板写绝对路径或明文 token。
- 禁脚本因配置缺失 / 格式错报错或阻塞 Claude（hook 失败静默；工具脚本如实报并给排查方向）。