# 模板脚手架抽离：Dockerfile 先行 + 模板项目形态

> 2026-11-13 记录，未动代码。目标：把"字节确定、每次重新生成"的脚手架产物从 markdown 代码块里抽成真文件，由脚本渲染；skill 只描述"模板里有什么、改哪里、怎么验证"。
> 本文件只留待办与边界；落地后裁定进 `docs/decisions/`。

## 一、现状盘点

内联在 markdown 代码块里、每次初始化由模型重敲的产物：

| 资产 | 现状 | 证据 |
| --- | --- | --- |
| Dockerfile（生产/dev/arm64/.dockerignore） | 全文内联，8 个代码块 | [dockerfile-templates.md](../../plugins/devops/skills/docker/references/java/dockerfile-templates.md) 111 行 |
| compose（infra + app 双文件） | 全文内联，6 个代码块 | [compose-templates.md](../../plugins/devops/skills/docker/references/compose/compose-templates.md) 204 行 |
| 部署脚本（deploy-common.sh + 薄壳 + 入口） | 全文内联，16 个代码块 | [deploy-script-templates.md](../../plugins/devops/skills/deploy/references/deploy-script-templates.md) 364 行 |
| nginx 部署配置 | 全文内联 | [deploy-templates.md](../../plugins/devops/skills/docker/references/nginx/deploy-templates.md) |
| autotest AO 基类/fixtures/数据工厂 | 内联 10 个代码块 | [structure-rules.md](../../plugins/autotest/skills/pytest-api-autotest/references/structure-rules.md) 282 行 |
| autotest `env_config.py` / `assert_utils.py` | **已是真文件**（正确形态的样例） | [assets/](../../plugins/autotest/skills/pytest-api-autotest/assets/) |
| Java checkstyle 两件 | **已是真文件**，skill 写"原样拷贝" | [checkstyle-comments.xml](../../plugins/java/skills/java-coding-style/references/checkstyle-comments.xml) |
| pom / pyproject / tsconfig / eslint / vite | 内联或半内联 | [project/references/](../../plugins/project/references/) |

结论：已有一小部分按正确形态落地（checkstyle、两个 autotest assets），**但没有统一的模板目录、没有渲染脚本、没有 CI 冒烟**——其余仍在靠模型重新生成字节。

## 二、总体架构：三层（模板库 ×2 + CLI + 插件）

```
┌─ 模板库（2 个仓，存"未渲染的原始模板"，占位符不填）
│   ├─ 项目模板库   java/ python/ react/ vue/ vanilla/     ← 必须整套一起渲染
│   └─ 收录库       docker/ deploy/ autotest/ lint/ ...    ← 单独拿走也能用
│
├─ CLI（拉归档 + 校验 sha256 + 解包 + 渲染占位符 + 三道校验 + 冒烟）
│   ├─ 阶段一：plugins/project/scripts/scaffold.py（随插件发，零安装）
│   └─ 阶段二：独立 nexusops-scaffold 包（出现 Claude Code 之外使用者再拆）
│
└─ 插件（skill/command：问 + 调 + 判错）
    └─ /project:new：AskUserQuestion 问栈/版本/3 个根变量 → 调 CLI → 判冒烟
```

| 层 | 改什么 | 发版频率 |
| --- | --- | --- |
| 项目模板库 | 版本基线、模块结构 | 低（如 Java 25→26） |
| 收录库 | 加新条目、改 Dockerfile/脚本 | 高（长尾持续收录） |
| CLI | 渲染逻辑、校验规则 | 低 |
| 插件 | 提问流程、pin 的版本号 | 随插件 |

两条关键约束：

- **模板库存的是未渲染模板**（`{{module_prefix}}-common/` 原样存在），不能直接当项目用，必须过 CLI 渲染。因此"直接拷"只适用于收录库里占位符很少的单文件（如 Dockerfile）。
- **CLI 与模板库解耦**：CLI 不 import 模板，只按 `url + ref + sha256` 拉取。模板加条目不需要发 CLI 版，只改插件里 pin 的 ref。

### 2.1 两个仓的划分

判据：**能被单独拿走使用的 → 收录库；必须整套一起渲染才有意义的 → 项目模板库。**

```
nexusops-templates（收录库，长尾、条目独立、逐条目冒烟）
├── docker/    files/ + template.yaml   # Dockerfile.prod / .dev.arm64 / .dockerignore
├── deploy/    files/ + template.yaml   # deploy-common.sh / build-<svc>.sh / 入口
├── autotest/  files/ + template.yaml   # conftest / AO 基类 / fixtures / factories / env_config / assert_utils
├── lint/      files/ + template.yaml
└── ...                                 # 后续 Rust/Go/各种配置持续收录

nexusops-project-scaffold（项目模板库，固定几套、整栈冒烟）
├── java/       pom + DDD 五模块目录 + 包结构 + 启动类
├── python/     pyproject + FastAPI 壳 + 分层目录
├── react/ vue/ vanilla/
└── template.yaml
```

**两仓互不依赖**——项目模板库不内嵌收录库条目、不 pin 对方版本；由 skill 层分别 pin，初始化时先渲染骨架、再拉选中部件：

```yaml
# project:new 的 sources 声明
sources:
  scaffold:  { ref: v2.1.0, url: ..., sha256: ... }
  templates: { ref: v1.4.0, url: ..., sha256: ... }
```

两条消费路径：

1. `scaffold.py render <item> --var k=v --out .` —— 整包渲染（收录库条目 / 项目模板均可）。
2. **直接拷**：收录库里的 `docker/files/Dockerfile.prod` 就是能用的文件，只要一个文件时直接 `cp`，不走脚本。

## 三、参数化模型（占位符）

三个面都要处理，只做文本替换会漏掉目录名：

| 面 | 例子 | 处理 |
| --- | --- | --- |
| 文件内容 | `artifactId>order-service</artifactId>` | 文本替换 |
| 文件/目录名 | `{{module_prefix}}-common/` → `order-common/` | 先重命名目录树，再写内容 |
| 派生值 | 包名/端口/DB 名/镜像名 | 由根变量推导，不重复问用户 |

**根变量（用户只提供这几个）**

| 变量 | 例子 | 来源 |
| --- | --- | --- |
| `project_name` | `order-service` | AskUserQuestion，建议值由目录名推断 |
| `group_id` | `com.nexusops` | AskUserQuestion，有默认 |
| `module_prefix` | `order` | 默认从 `project_name` 派生（去 `-service` 等后缀），可覆盖 |

**派生规则（必须显式定义）**

```
artifact_id   = project_name                     # kebab 合法
module_dirs   = {{module_prefix}}-{common,domain,infrastructure,biz,web}
java_package  = {{group_id}}.{{module_prefix|slug}}   # 坑：package 段禁 '-'
package_path  = com/nexusops/order
image_name    = project_name
db_name       = snake(project_name)
python_module = snake(project_name)
class_prefix  = Pascal(project_name)
```

**语法**：Cookiecutter 式，内容与路径共用 `{{var}}`；渲染器两遍——先遍历目录树重命名，再写文件内容。条件部件不做模板内逻辑（无 `{{#if}}`），按"拉哪些条目"组合。

**三道校验**

- [ ] 变量完整性：声明未给值 / 给了未声明 → 非零退出。
- [ ] 残留占位符：渲染后扫描全部产物，命中 `{{` → 非零退出。
- [ ] 标识符合法性：Java package 段 `^[a-z][a-z0-9]*$`（禁 `-`）、Python 模块 `^[a-z][a-z0-9_]*$`、Docker 镜像 `^[a-z0-9][a-z0-9._-]*$`、目录名禁 `/ \` 与空格。

**交互**：确认栈与版本基线后，用 AskUserQuestion 填 3 个根变量 → `scaffold.py --dry-run` 打印文件树 + 替换表 → 确认后落盘 → 冒烟验证。

## 四、CLI 化评估（仅新项目）

结论：**新项目场景可接近 100% CLI 化**——"不做存量 merge"砍掉了唯一无法确定化的环节。

| 环节 | 归属 |
| --- | --- |
| 拉归档 + checksum + 解包（无 `.git`） | CLI |
| 变量推导 / 三道校验 / 目录树重命名 + 内容渲染 / dry-run | CLI |
| 冒烟（`mvn validate` / `uv run ruff` / `pnpm build` / `docker compose config` / `bash -n`） | CLI |
| 目标目录非空拒绝 | CLI |
| 选栈 / 版本基线 / 部件 | AskUserQuestion（仓库规则强制，不进 CLI） |
| 冒烟失败原因判断与返工 | agent |

**命令面**（脚本阶段即以 CLI 形态设计，便于后续拆独立包）：

```
nexusops-scaffold list [--json]
nexusops-scaffold info <stack>
nexusops-scaffold render --stack java --parts backend \
  --project-name order-service --group-id com.nexusops \
  --module-prefix order --out . --dry-run
nexusops-scaffold verify --stack java --dir .
```

`render` 内部顺序：解析变量 → 校验 → 取模板 → **渲染到临时目录** → 扫残留占位符 → 目标非空拒绝 → 移入 `--out`（中途失败不留半套骨架）。

**模板来源与缓存**：

```
~/.nexusops/templates/<repo>/<ref>/      # 解包后模板
~/.nexusops/cache/<repo>/<ref>.tar.gz    # 归档缓存
```

插件 pin `ref` + `sha256`；命中缓存不重复下载；`--template-source /local/path` 支持内网/离线；下载失败非零退出，**不降级为凭记忆生成**。

**落地位置分阶段**：

1. 阶段一（现在）：`plugins/project/scripts/scaffold.py`，零安装、随插件发版，接口按 CLI 形态设计。
2. 阶段二（出现 Claude Code 之外的使用者时）：拆独立 `nexusops-scaffold` 包，调用方不改。
3. **不并入 `nexusops-rules`**——职责不符（离线 lint/度量工具不应承担网络拉取与模板渲染），且模板迭代会连带 CLI 发版。

## 五、决策记录

### 已定

- [x] **两仓拆分**：项目模板库 + 收录库，按"能否单独拿走使用"划分，两仓互不依赖。
- [x] **过渡期同仓两目录**：先在插件仓内用 `plugins/project/templates/`（项目模板）与 `plugins/devops/templates/`（收录）验证渲染链路；拆仓时只搬目录、改 `sources` 的 url/ref，不改 `template.yaml` 结构与 `scaffold.py` 逻辑。
- [x] **CLI 阶段一放插件脚本**：`plugins/project/scripts/scaffold.py`，零安装、随插件发版，接口按 CLI 形态设计（子命令 + 参数 + `--json`）。
- [x] **脚本语言 Python**：纯 stdlib 无依赖，Windows 按 `python3 → python → py` 解析链；不引入 Jinja，条件部件用"拉哪些条目"组合而非模板内 `{{#if}}`。
- [x] **范围只做新项目**：不做存量 merge、不做幂等对账；目标目录非空直接拒绝。
- [x] **不并入 `nexusops-rules`**：职责不符（离线 lint/度量工具不承担网络拉取与模板渲染），且模板迭代会连带 CLI 发版。
- [x] **占位符语法**：Cookiecutter 式 `{{snake_case}}`，内容与路径共用；渲染后扫残留 `{{` 失败。
- [x] **静态服务现阶段不做**：托管平台归档 URL 已满足（Gitee 实测 `…/repository/archive/<ref>.tar.gz` 返回 200 且不含 `.git`）；确有需求再上 OSS + CDN，checksum pin 在插件里、解包开 `filter="data"`。

### 待定

- [ ] **版本基线真相源落位**：每栈一份 `baseline.yaml` 作为唯一真相源，`project:new` 的"逐项确认版本基线"与 `scaffold.py` 都读它，reference 版本表退化成索引。
- [ ] **阶段二拆 CLI 的触发条件**：出现 Claude Code 之外的使用者（CI 初始化、Cursor/Codex 直跑）时拆独立 `nexusops-scaffold` 包。
- [ ] **模板仓最终托管位置**：Codeup（同环境优先，需确认归档 URL 形态）/ Gitee（已实测支持）作为备选。

## 六、任务拆分

### A. Dockerfile 模板化（先做，最小闭环；属收录库）

- [ ] 新建收录库 `docker/` 条目，把 [dockerfile-templates.md](../../plugins/devops/skills/docker/references/java/dockerfile-templates.md) 全文落成真文件：
  - `files/Dockerfile.prod`、`files/Dockerfile.dev.arm64`、`files/.dockerignore`
  - 占位符：`{{app_name}}`、`{{jar_path}}`、`{{http_port}}`、`{{java_major}}`、`{{base_image}}`
- [ ] `template.yaml` 声明变量、默认值、必填项、目标路径映射。
- [ ] `scaffold.py` 实现 `render` 子命令：读 template.yaml → 校验变量 → 渲染到临时目录 → 扫残留占位符 → 目标非空拒绝 → 移入 `--out`。
- [ ] 改 [dockerfile-templates.md](../../plugins/devops/skills/docker/references/java/dockerfile-templates.md) 为索引：模板在哪、变量怎么填、哪些按项目改、何时不该用；不再内联全文。
- [ ] 同步 [dockerfile.md](../../plugins/devops/skills/docker/references/java/dockerfile.md) 的引用指向（规范留原地，全文移走）。
- [ ] CI 冒烟：渲染到临时目录 → `docker build` 或至少 `dockerfile` 语法校验（`hadolint` / buildx `--check`）。

### B. 部署脚本 + compose 模板化

- [ ] `templates/deploy/files/`：deploy-common.sh + build-<svc>.sh + deploy-app.sh / deploy-infra.sh / reset-db.sh。
- [ ] `templates/docker/files/compose-infra.yml`、`compose-app.yml`（变量：`{{project_name}}`、服务清单、端口、`*_IMAGE`）。
- [ ] 注意保留现有同族同构约定：公共逻辑全进 deploy-common.sh、`${VAR:?}` 架构守卫、healthcheck + mem_limit/memswap_limit 成对。
- [ ] CI 冒烟：`bash -n` 全脚本 + `docker compose config` 渲染校验。

### C. 项目模板库形态（整体）

- [ ] 拆仓时**一仓只放模板**（归档只能整仓下载）；过渡期按已定方案用同仓两目录。
- [ ] 项目模板库按栈建 `java/ python/ react/ vue/ vanilla/`，每栈一份 `baseline.yaml` 作为版本基线单一真相源。
- [ ] 改 [project:new](../../plugins/project/skills/new/SKILL.md) 第 3 步"逐部件对表落骨架"：从"照文档敲"改为"渲染骨架 + 拉选中部件"；确认与冒烟步骤不变。
- [ ] 每栈 CI 整栈冒烟（`mvn validate` / `uv run ruff check` / `pnpm build`）——**没有这步不做**，烂模板是静默失败。
- [ ] 收录库每条目 CI 轻量冒烟（`docker compose config` / `bash -n` / 对应语法检查）。

### D. 规则按需化（第二期，不阻塞 A/B/C）

- [ ] 给 `.claude/rules/` 条目加 `applies_when`（栈/文件信号），`/ainmm:initialize` 只实例化命中的。
- [ ] 预防性规则保持常驻（规则价值峰值在债产生之前）；按需只针对补救性规则（迁移/拆解类）。

## 七、验收标准

- [ ] 新项目初始化落下的 Dockerfile/compose/deploy 与模板文件逐字节一致（除声明变量外）。
- [ ] 渲染产物通过对应冒烟：`docker compose config`、`bash -n`、栈构建命令。
- [ ] reference 文档不再内联超过 ~40 行的可执行产物（索引 + 说明为主）。
- [ ] 未替换占位符 / 缺必填变量 → 脚本非零退出并指明缺哪个。
- [ ] 存量项目误用模板 → skill 有明确拦截话术。

## 八、明确不做

- 不为模板新建静态服务（现阶段托管平台归档 URL 够用）。
- 不把判断流程（选栈、确认版本、冒烟、metrics doctor）搬进 CLI——那是 agent 的活。
- 不把模板塞进 `nexusops-rules-cli`（那是 lint/度量规则，职责不同）。
- 不做存量项目的自动 merge。
