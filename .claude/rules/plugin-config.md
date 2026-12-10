# 插件配置规范

> 插件可配置行为**全部项目级**、**工具中立**，统一收口到仓库根三文件：`project.yaml`（团队共享，入库）· `project.local.yaml`（机器私有，gitignore）· `project.example.yaml`（入库模板），顶层键统一 `nexusops:` 按消费方分节。

> **工具原生 / 外部服务载体不纳入**（MCP 的 `.mcp.json`、数据库连接等由各自工具管）。不用 frontmatter、不用 bash sed/awk 解析 YAML。裁定背景见 [`docs/decisions/adr-20261117-plugin-form-and-config.md`](../../docs/decisions/adr-20261117-plugin-form-and-config.md)。

## 一、载体选型（项目级、跨工具）

| 场景 | 载体 | 解析方式 |
| --- | --- | --- |
| 团队共享配置（CLI 运行配置 / 规则豁免 / 插件开关 / 知识库索引） | `project.yaml`（入库） | 统一由 `nexusops-plugins` CLI（Node + YAML 库）读 |
| 机器私有值（CLI 绝对路径 / 仓库路径 / 本机开关覆盖） | `project.local.yaml`（gitignore） | 同上；深合并覆盖 `project.yaml` |
| 模板 | `project.example.yaml`（入库） | 只放占位符 / 空值 |
| MCP 配置（工具原生） | `.mcp.json` / `.mcp.json.example` | Claude Code / ZCode 原生，**不纳入统一** |
| 工具自管配置 | 各工具自己的文件（数据库连接等） | 工具自己读，**不纳入统一** |

- **统一单文件**：我们自己的配置不再散在 `.claude/<plugin>.yaml` / `project.local`（KEY=value）/ 插件私有环境变量里——全部进 `project.yaml`（共享）与 `project.local.yaml`（机器私有）。
- **顶层键 `nexusops` 固定**，分节键固定：
  - `project`：跨插件共享项目名（`name` 缺省 git 仓名）
  - `preset`：规则预设引用（预设名优先：机器级 `~/.nexusops/preset` 一份多项目复用；目录、包名备用。`false` / 省略 = 不加载技术栈规则）
  - `rules`：CLI 运行配置（含 `css_prefix`）
  - `version`：版本模块单开关（`enabled`；启用接 version-freeze 门禁，不生成 rules/versioning.md）
  - `exemptions`：nexusops-knowledge docs 与 repo-lint 共读
  - `knowledge`：知识库索引与保鲜
  - `refactor`：refactor 插件 scope / commands / baseline
  - `autotest_loop`：覆盖率闭环采集（`unit` / `auto`，各挂 `java` / `web`）
  - `mutation`：变异测试（源码变异按栈 `source.backend` / `source.web`；AC 样例路径 `ac.examples` / `ac.runner`）
  - `code_review_graph`：CRG 写入端（`enabled` / `repos`；读取端 MCP 配置仍归项目 `.mcp.json`）
  - `env`：机器私有 KEY→value 展平，供 hook `eval`
- 新增消费方按此模式扩展。
- **不建用户级自造配置文件**：`~/.claude/nexusops.*` 等一律不建；用户级只留 Claude Code 官方 `~/.claude/settings.json`。

## 二、`project.yaml`（团队共享，入库）

- 纯 YAML、无 `---` 包裹；键名 snake_case（与既有 CLI 配置键一致）；数组深合并时**整体替换、不拼接**。
- 完整分节结构见仓库根 [`project.example.yaml`](../../project.example.yaml)：
  - `project`：跨插件共享项目信息（`name`；空 = git 仓名）
  - `preset`：规则预设引用（预设名优先，目录、包名备用；`false` / 省略 = 不加载技术栈规则）
  - `rules`：lint.scan_paths / commit.credentials.allow_paths / push.protected_branches / ac
  - `exemptions`：`ignore` 统一豁免（规则 ID + 路径 glob）；`docs` / `repo_lint` 两组结构化豁免（tombstone.exempt_headings / skip_commands、repo_lint.allow / skill_wiring_exempt）
  - `knowledge`：enabled / index / freshness.exclude
  - `autotest_loop`：覆盖率闭环采集（`unit` / `auto`，各挂 `java` / `web`；`tests` 指向测试报告）
  - `mutation`：变异测试（源码变异按栈：`source.backend.engine` / `scope` / `exclude` / `floor` / `exemptions`、`source.web.engine`；AC 样例 `ac.examples` / `ac.runner`，相对自动化测试工程）
  - `code_review_graph`：CRG 写入端（`enabled` / `repos` 目录名列表 / 路径覆盖；缺省仓库根 = `project.yaml` 所在目录，绝对路径放 `project.local.yaml`）
  - `env`：机器私有 KEY→value
- 规则豁免唯一载体：`nexusops-knowledge docs check`、`nexusops-plugins lint` 与 `scripts/repo-lint.py` 读**同一份** `nexusops.exemptions`，**禁**两套写法或硬编码在实现里。统一入口优先用 `exemptions.ignore`（`rule` + `paths` + `reason`），各消费方只消费本域规则（nexusops-knowledge docs check 消费 `docs-*`，nexusops-plugins 消费栈规则 `java-*` 等，repo-lint 消费 `repo-*`），异域条目静默跳过。

## 三、机器私有与模板文件

机器私有值进 `project.local.yaml`（gitignore），模板为入库的 `project.example.yaml`。

- `project.local.yaml` 与 `project.yaml` **同结构**，读取时**深合并覆盖**（local 优先）；缺文件 = 无覆盖，不报错。
- `project.example.yaml` 入库、只放占位符 / 空值，**禁**真实凭据；`.gitignore` 排除 `project.local.yaml`，`project.yaml` / `project.example.yaml` 入库。

## 四、解析责任（硬约束）

- **统一由 CLI 解析**：`nexusops-plugins`（Node）读 `project.yaml` 并深合并 `project.local.yaml`。bash hook **不解析 YAML**（`source` 读不了、sed/awk 解析 YAML 是红线）——hook 退化为哑启动器调 CLI 拿决策；shell 取值两条统一入口：`nexusops-plugins env`（展平 `nexusops.env` 为 `KEY=value` 供 `eval`）、`nexusops-plugins config <点分路径>`（任意配置项按路径取值，插件/agent 的统一读取入口，不再各自描述怎么翻 YAML）。
- **发现顺序**：从当前目录向上找 `project.yaml`（到 git 根 / 文件系统根为止）取首个命中；`project.local.yaml` 与 `project.yaml` 同目录。
- **可执行文件覆盖**：沿用历史环境变量名 `NEXUSOPS_RULES_BIN`，值指向 `nexusops-plugins` 可执行文件；host 侧用 `NEXUSOPS_HOST_BIN`。两个名字是稳定契约，不随命令改名。
- **缺失语义**：`project.yaml` 缺失 → CLI 内置默认，不阻塞；分节 `enabled: false` / 缺失 → 该节静默跳过；YAML 语法错 → 工具脚本如实报，hook 调 CLI 失败按失败静默处理（见 [`plugin-authoring.md`](plugin-authoring.md) 失败静默节）。

## 五、必备字段与失败处理（硬约束）

- 分节含 `enabled`：`true` 启用，缺省 / `false` 静默跳过。
- `project.yaml` / `project.local.yaml` 由用户按需创建，缺失不阻塞；hook 读不到 → 按失败静默处理（见 [`plugin-authoring.md`](plugin-authoring.md)）；工具脚本失败如实报并给排查方向。
- 凭据只放 `project.local.yaml`（gitignore）或插件自带 MCP/LSP 的 `userConfig`（`sensitive: true` 进安全存储）；**禁**进 git、文档用占位符。

## 六、前置依赖

- 解析：`nexusops-plugins` CLI（Node ≥ 24），无额外依赖。

## 红线

- **禁**用户级自造配置文件（`~/.claude/nexusops.*` 等）；用户级只用官方 settings。
- **禁**插件依赖某一家工具的 settings 注入（`.claude/settings.local.json` / `.zcode`）读配置——统一走 `project.yaml` / `project.local.yaml`。
- **禁**凭据进插件 git 仓库或项目 tracked 文件（放 `project.local.yaml`，gitignore；占位符写文档）。
- **禁**bash hook 解析 YAML（`source` / sed / awk）——统一交 CLI，shell 取值走 `nexusops-plugins env`。
- **禁**配置用 frontmatter（`.local.md` + `---`）。
- **禁**committed `.mcp.json` / 配置模板写绝对路径/明文 token（用标准命令 `uvx` + `project.local.yaml`）。
- **禁**脚本因配置缺失/格式错报错或阻塞 Claude（hook 按失败静默处理，见 [`plugin-authoring.md`](plugin-authoring.md)；工具脚本如实报）。

## Checklist（写可配置插件时）

- [ ] 自己的配置进 `project.yaml`（共享）/ `project.local.yaml`（机器私有），顶层 `nexusops:` 分节。
- [ ] 模板 `project.example.yaml` 入库只放占位符；`.gitignore` 排除 `project.local.yaml`。
- [ ] 解析交 `nexusops-plugins` CLI；hook 不 `source` / 不 sed 解析 YAML；shell 取值用 `nexusops-plugins env`。
- [ ] 规则豁免进 `nexusops.exemptions`（优先 `ignore`：规则 ID + 路径 glob + reason），CLI 与 repo-lint 共读同一份，无硬编码。
- [ ] MCP / 数据库等工具原生载体不纳入统一，保持各自文件。
- [ ] 分节含 `enabled`，缺省 / `false` 静默跳过；缺失不阻塞；hook 失败静默见 [`plugin-authoring.md`](plugin-authoring.md)。
- [ ] README 写清载体格式 + 字段语义 + 依赖（nexusops-plugins CLI）。
