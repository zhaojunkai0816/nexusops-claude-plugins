# 预装能力清单（PREREQUISITES）

本仓库插件只提供方法论、hooks、agent 与项目级配置；**外部 CLI / 仓库 / 服务需在机器或项目侧预装**。本文件是**唯一依赖清单**：CLI 型 skill 运行前先 `command -v <tool>` 检查，缺失时按本文给安装指引，**不静默跳过、不伪造结果**。

> **作用域**：本文件是**插件库自身**的外部依赖清单（插件开发、文档、插件库 CI 用）。**消费项目**由 `/project:new` 生成项目自己的 `PREREQUISITES.md`（同结构，按项目栈裁剪；`/ainmm:update` 对账），不直接引用本文件。

- 插件启用：默认**项目级** `claude plugin install <id>@nexusops-plugins --scope project` / `.claude/settings.json` 的 `enabledPlugins`（带 hook 插件不要用户级全局开，唯一例外 `ainmm` 观测采集）；ZCode 用 设置 → 插件。项目 settings 里的 `true` 只声明启用、不触发拉取；本机由 `/project:new` 自动补装（已安装跳过），队友全新机器先装一次 `ainmm` + `project`。两边不互相依赖。
- plugin-dev 已整合官方两件：`plugin-dev` / `skill-creator` 的官方版（claude-plugins-official）已 fork 重写进自研 `plugin-dev@nexusops-plugins`，**装了自研版就不要再装官方这两件**（双份上下文）；已装的先 `claude plugin uninstall` 卸载。
- 机器私有值与凭据只放项目根 `project.local.yaml`（YAML `nexusops.env` 分节，gitignore）+ `project.example.yaml`（入库模板），**不进仓库、不进 tracked 文件**；本文只写占位符。
- 不再要求 `.claude/settings.local.json`、`~/.my.cnf`、`~/.docker/config.json` 等第二个配置文件。

## 0. 通用基线

| 项 | 要求 | 用途 |
| --- | --- | --- |
| Claude Code | CLI **v2.1.287+**（Desktop v2.1.286+ / VS Code 扩展 v2.1.299+） | mod 形态：ainmm 观测/资源仪表、code-review-graph 图谱守护、autotest 覆盖率驾驶舱；旧版忽略 `modules` 静默降级 |
| ZCode | 支持插件市场 / hooks / `.mcp.json`（hooks 需 `~/.zcode/cli/config.json` 开 `hooks.enabled`） | 跨工具使用插件；mod 形态仅 Claude Code |
| git | 任意现代版本 | 所有插件；CRG post-commit hook |
| git hooks 挂载（本仓开发专属） | clone 后一次 `bash scripts/setup.sh`（含 `npm install` + `git config core.hooksPath .githooks` + 环境体检） | 本仓提交硬门：pre-commit 跑 `nexusops-rules commit`（commit / signature / security-credential 规则组）+ `repo-lint.py`（repo-* 规则组）+ `scripts/self-lint.sh`（eslint / prettier / ruff）；commit-msg 署名校验（原生 AI 署名放行，只提醒编造身份）+ Provenance-Session 溯源注入，post-commit 追加溯源台账；**校验的 CLI 缺失直接拦提交并给安装指引（必须装，不降级放行）** |
| curl | 任意现代版本 | HTTP 接口、健康检查、下载 |
| python3 / python / py + pyyaml | Python 3.11+ | 插件配置 YAML 解析（CRG / react 等）、ainmm mod 入册脚本；Windows 无 `python3` 常名，脚本按 `python3 → python → py` 择一 |
| Node.js + npm/npx | ≥ 18（antd / chrome-devtools 建议 ≥ 20） | CLI 工具、playwright-cli、lucide-icons |
| Go | 1.26+（项目 `go.mod` 的 `go` / `toolchain` 为准） | Go 后端 / CLI / worker 的构建、测试、pprof；`go vet` / `go build` / `go test -race` |
| staticcheck / golangci-lint（可选） | 项目启用才装，版本与 CI pin | Go 扩展静态检查；项目未配置时只跑 `go vet` |
| govulncheck（可选） | 最新稳定版，CI pin | Go 依赖漏洞扫描 |
| uv | 最新稳定版 | CRG CLI（`uvx`）、Python 项目工具链、autotest `uv run` |
| 本仓格式化 / 通用 lint（本仓开发专属） | 仓库根 `npm install`（Node ≥ 24；devDeps 见 `package.json`）+ uv | `.mjs`：eslint（recommended + jsdoc 注释门）+ prettier；`.py`：`uvx ruff@0.17.5`（E/F + pydocstyle D）。入口 `scripts/self-lint.sh`，pre-commit 硬门 |
| jq（本仓开发专属） | ≥ 1.6（`brew install jq`） | `scripts/update-plugins.sh` 解析 `claude plugin list / update` 的 JSON 输出 |
| 模板仓 | `nexusops-project-scaffold` 与 `nexusops-template-library`（本地 clone 或可达归档 URL） | `/project:new` 渲染 Java 后端与部署/autotest 部件；机器路径配 `project.local.yaml` 的 `REPO_NEXUSOPS_PROJECT_SCAFFOLD` / `REPO_NEXUSOPS_TEMPLATE_LIBRARY`，或由插件 `project/references/scaffold-sources.yaml` 配归档 URL |

## 0.1 用户级目录 `~/.nexusops`（插件下载工具与可清理日志）

| 路径 | 内容 | 覆盖 |
| --- | --- | --- |
| `~/.nexusops/tools` | 插件下载的全局工具（crapper / dryer / mutator；uv 管理的工具可放 `tools/uv`） | `QUALITY_TOOLS_DIR` / `NEXUSOPS_HOME` |
| `~/.nexusops/logs` | 可清理运行日志（`metrics-install.log` 等） | `NEXUSOPS_LOG_DIR` / `NEXUSOPS_HOME` |

- 安装：`nexusops-rules metrics install`；清理：`nexusops-rules logs clean`（默认保留 30 天，`--dry-run` 演练）。
- **不搬**：系统级依赖（git / node / uv / docker 等）由系统包管理器管理；插件 vendored CLI（autotest-loop-cli fat jar）随插件分发；ainmm 观测台账是数据台账不是可清理日志，仍在 `~/.claude/observation`（迁移由观测 CLI 仓单独裁定）；上游工具自有目录（如 CRG daemon `~/.code-review-graph/`）按其约定。
- uv 管理的工具建议统一目录：`UV_TOOL_DIR=~/.nexusops/tools/uv`、`UV_TOOL_BIN_DIR=~/.nexusops/bin`（bin 需在 PATH）；第三方插件自带 CLI（如 playwright-cli）按上游安装方式，不强制搬。

## 1. CLI 型插件前置检查（核心）

> **Windows**：事件 hook 与脚本型插件经 Git for Windows（Git Bash）执行，安装 Git 时须含 Bash；Python 解释器按 `python3 → python → py` 择一（含 `--version` 可用性探测，自动跳过 WindowsApps 商店 stub）。

skill 运行前先执行「检查」列；缺失就按「安装」列引导，再继续任务。

| 插件 / 能力 | 检查 | 安装（macOS / 通用） | 配置 |
| --- | --- | --- | --- |
| **mysql** | `command -v mysql \|\| command -v mariadb` | `brew install mysql-client`；Debian/Ubuntu `apt install default-mysql-client` | `project.local.yaml` 的 `MYSQL_HOST/PORT/USER/PASSWORD/DATABASE` |
| **multica** | `command -v multica`；水位阈值读取另需 `command -v nexusops-rules` | `brew install multica-ai/tap/multica`；或 `curl -fsSL https://raw.githubusercontent.com/multica-ai/multica/main/scripts/install.sh \| bash` | `multica setup` 连接 Cloud；`multica setup self-host` 连接自托管。凭据由 CLI 管理，不进仓库；`nexusops-rules` 缺失时 guardian 水位回落默认 `warn` |
| **devops（docker）** | `command -v docker` | Docker Desktop / Docker Engine；`docker version` 验证 daemon | 无（Docker 自身认证走 `docker login`） |
| **performance（k6）** | `command -v k6` 或 `docker run --rm grafana/k6 version` | `brew install k6`；或 Docker 镜像 `grafana/k6` | 无；场景参数走 `__ENV` / `.env`，真实凭据不进仓库 |
| **performance（前端指标）** | `command -v lhci \|\| npx --no-install @lhci/cli --version`；本机 Chrome | `npm i -D @lhci/cli size-limit`（项目 devDeps） | `lighthouserc.json` / `size-limit` 配置 |
| **antd** | `command -v antd` | `npm install -g @ant-design/cli`（Node ≥ 20） | 无 |
| **chrome-devtools** | `command -v chrome-devtools` | `npm install -g chrome-devtools-mcp` | 无（需本机 Chrome） |
| **code-review-graph** | `command -v code-review-graph \|\| uvx code-review-graph --version` | `uv tool install code-review-graph`（建议 `UV_TOOL_DIR=~/.nexusops/tools/uv UV_TOOL_BIN_DIR=~/.nexusops/bin`；无 uv 用 `pip install --user code-review-graph`） | 项目 `.claude/code-review-graph.yaml` |
| **playwright-cli** | `command -v playwright-cli` | `npm install -g @playwright/cli@latest`（Node ≥ 18） | 无；首次 `npx playwright install chromium` |
| **nexusops-rules**（lint / 提交守卫 / 项目规范 / 度量就绪检查，java·react·vue·autotest·security·agile-dev·ainmm 的 hook 依赖与 knowledge 的命令依赖） | `command -v nexusops-rules` | `npm install -g nexusops-rules-cli`（`~/.npmrc` 已指云效制品库；Node ≥ 24） | `NEXUSOPS_RULES_BIN` 可指定可执行文件绝对路径；`project.local.yaml` 配 `<栈>_LINT_FAILURE_MODE` / `SECURITY_GIT_GATE_FAILURE_MODE` / `AGILE_DEV_DEBT_GATE_FAILURE_MODE`（open 默认 / strict）；`metrics doctor` 需 ≥ 0.11.0；`version check` / `version plan`（Gate0 版本门禁与发版推导）需 ≥ 0.12.0；`doctor env`（环境与配置载体体检）需 ≥ 0.13.0、`doctor context`（AI 上下文体检）需 ≥ 0.16.0、`doctor gate`（注释门配置体检）需 ≥ 0.17.0；`docs index` / `docs drift`（知识库索引与保鲜漂移）需 ≥ 0.14.0；`doctor lint`（lint 圈范围配置体检）需 ≥ 1.1.0；`lint.scan_paths`（`project.yaml` 的 `nexusops.rules.lint` 按栈圈定生效目录）需 ≥ 1.1.0；`lint --respect-gitignore`（按 .gitignore 过滤构建产物噪声）需 ≥ 1.2.0；`autotest ac`（AC 覆盖矩阵）需 ≥ 2.0.0；`docs check`（知识库规范检查）需 ≥ 2.1.0（docs-file-link 需 ≥ 2.3.0、docs-story-status-field / docs-story-constraint-table 需 ≥ 2.8.0）；`version plan --module`（多模块发版推导）与 `commit --verbose`（通过摘要）需 ≥ 2.8.0；`metrics install` / `metrics gate` / `logs clean`（工具安装 / 质量硬门 / 日志清理）需 ≥ 2.2.0；`commit.credentials.allow_paths`（凭据豁免，`project.yaml` 的 `nexusops.rules.commit`）与 `doctor commit`（豁免配置体检）需 ≥ 2.5.0；java-repository-mapper-injection / java-service-mapper-injection（DDD 数据访问依赖收口）需 ≥ 2.9.0；`push`（push-protected-branch 受保护分支策略）与 `push.protected_branches` 配置需 ≥ 2.15.0；配置载体统一 `project.yaml`（顶层 `nexusops` 分节）+ `project.local.yaml` 深合并 + `env` 子命令（展平 `nexusops.env` 供 hook `eval`）需 ≥ 2.18.0；`nexusops.knowledge` 知识库分节（旧 `nexusops.ainmm` 兼容）需 ≥ 8.6.0；`session-id`（docs 文头 `originSessionId` 取宿主会话 ID）需 ≥ 3.1.0；ts-* 跨框架规则与 react/vue 规则 ID 迁移（选 react/vue/node 时自动并入）需 ≥ 4.0.0；security-credential-* 全拼规则 ID 与 exemptions.ignore 统一豁免需 ≥ 5.0.0；`autotest ac-mutation`（AC 样例变异门）需 ≥ 5.1.0；档位值 `ERROR` / `WARN` 与短码删除（lint 输出契约、hook 适配器）需 ≥ 6.0.0；`docs-prose-structure` / `docs-prose-layout`（正文可读性）需 ≥ 7.1.0；`provenance` 子命令与 `signature-unknown-identity` 规则（签名策略反转）需 ≥ 8.0.0 |

> MCP 不再随插件注册（mysql/docker/antd/chrome-devtools 已改 CLI 型）。唯一可选 MCP 是 CRG 图谱读取端，按项目 `.mcp.json` 自行配置，command 用 `uvx`。

## 2. 语言与工程栈（项目基线）

| 栈 | 预装 | 用到的插件 |
| --- | --- | --- |
| Java 后端 | JDK 25 + Maven 3.9+ | java、jacoco、agile-dev java-developer、/project:new |
| Python 后端 | Python 3.13 + uv（uv 管 ruff / mypy / pytest） | python、autotest、/project:new |
| Go 后端 | Go 1.26+（项目 `go.mod` 为准）+ 可选 staticcheck / golangci-lint / govulncheck | go、autotest、/ainmm:update 对账 |
| 前端 | Node 24 + pnpm | react、vue、antd、modern-web-app、ui、web、/project:new |
| 容器 | Docker + Docker Compose | devops、jacoco Docker 档、k6 Docker 兜底 |

> 性能取证可选工具：JMH 作为项目测试依赖引入，async-profiler / arthas 用于 JVM 取证，py-spy 用于 Python 在线采样，Go pprof 内置；前端 Lighthouse CI / size-limit 装项目 devDeps。

> 版本是 `project:project-scaffold` 的初始化基线；存量项目按现状，不强制升级。

## 3. 质量度量工具族（crapper / mutator / dryer）——质量硬门必需

Uncle Bob 开源 CLI 三件套，**质量硬门必需依赖**（缺任一即停，不降级人工判读）；机器级安装一次、多项目复用，三库**同级**放同一目录（`mutator` 必须与 `crapper` 同级）。默认装到 `~/.nexusops/tools`：

```bash
nexusops-rules metrics install   # 缺啥装啥，已装跳过（CLI ≥ 2.2.0；团队 gitee 镜像）
```

CLI 不可用时手工安装：

```bash
TOOLS_DIR="${QUALITY_TOOLS_DIR:-$HOME/.nexusops/tools}"   # NEXUSOPS_HOME 可改根；QUALITY_TOOLS_DIR 可改工具目录
git clone https://gitee.com/nexusops/crapper   "$TOOLS_DIR/crapper"
git clone https://gitee.com/nexusops/dryer     "$TOOLS_DIR/dryer"
git clone https://gitee.com/nexusops/mutator   "$TOOLS_DIR/mutator"
```

- **首跑自举**：三个 launcher 首次调用自动在各自仓库建 `.venv` 并 `pip install -e`（慢、需网络）。
- **语法解析包**：`tree-sitter-language-pack` 首次解析语言时从 GitHub Release 下载解析器包；GitHub 不可达报 `DownloadError` 时，把缓存 manifest（macOS `~/Library/Caches/tree-sitter-language-pack/<版本>/manifest.json`，Linux `~/.cache/tree-sitter-language-pack/<版本>/`）对应平台的 `url` 加镜像前缀（如 `https://ghfast.top/`）后重跑，下载仍按 sha256 校验。
- **探测**：`for t in crapper mutator dryer; do [ -x "$TOOLS_DIR/$t/$t" ] && echo "$t ok" || echo "$t missing"; done`
- **缺失处理**：缺任一即报缺失并停止，引导安装；不降级人工判读、不伪造通过。
- **硬门执行**：`nexusops-rules metrics gate`（需 CLI ≥ 2.2.0）——CRAP < 10 / 重复 < 0.8；核心逻辑 `--mutation` 要求幸存 0。

## 4. 代码图谱 code-review-graph

- CLI：`uv tool install code-review-graph`（建议 `UV_TOOL_DIR=~/.nexusops/tools/uv UV_TOOL_BIN_DIR=~/.nexusops/bin`；无 uv 用 `pip install --user code-review-graph`；团队既有装法是 `uvx code-review-graph` 直跑）。
- 配置解析：系统 `python3` / `python` / `py`（按解析链择一）+ `pyyaml`。
- 项目侧接入：`.claude/code-review-graph.yaml` + 各仓 `register` / `build` + git post-commit hook —— 首次跑 `/code-review-graph:setup`（后续加仓可用 `/crg` 面板「接入并建图」一键）。
- 可选 MCP 读取端：项目 `.mcp.json` 加 `code-review-graph serve`（command 用 `uvx`），`.mcp.json.example` 入库、`.mcp.json` 本地 gitignore。
- 可选语义检索：`pip install "code-review-graph[embeddings]"`（或配云 provider 环境变量）。
- mod 图谱守护：Claude Code 版本见第 0 节。

## 5. 测试与覆盖率

- **Python 测试**：`uv` + `pytest`（项目内 dev 依赖，`uv sync` 安装）；接口自动化额外依赖看项目 `pyproject.toml`。
- **Go 测试**：标准工具链 `go test`（含 `-race`，需 CGO 可用的平台）；覆盖率 `go test -coverprofile`，无需额外全局 CLI。集成测试按项目 build tag 跑。
- **Playwright**：`npm install -g @playwright/cli@latest`（Node ≥ 18）；首次 `open` 提示缺浏览器时按提示 `npx playwright install chromium`。
- **Allure 报告 CLI**（可选）：`brew install allure`（只影响本地看报告）。
- **autotest-loop CLI**：随 autotest 插件分发 jar，需 **JRE 8+**；备选全局 `npm i -g nexusops-autotest-loop-cli`（易与插件 jar 漂移，默认不用）。
- **JaCoCo**：Maven 插件（项目内 `jacoco-maven-plugin`），无需全局 CLI；agent runtime jar 与分析端同 0.8.x 系列。
- **UI 运行时覆盖率**（可选，`live-` 轮）：独立仓 `nexusops-fe-coverage-agent`（CDP 拉取 / 页内 beacon 上报 → collector 聚合），用到时按其 README 部署。

## 6. 部署与数据库（CLI）

- **Docker**：`command -v docker`；Docker Desktop / Engine，`docker version` 验证 daemon。部署与 compose 规范在 `devops` skill，不注册 MCP。
- **MySQL**：`command -v mysql || command -v mariadb`；`brew install mysql-client` / `apt install default-mysql-client`。连接信息只放 `project.local.yaml`（`MYSQL_*`），不写 `~/.my.cnf`。
- **Redis / PostgreSQL / RocketMQ 等中间件**：按项目 compose 起，不要求全局安装客户端；需要临时排查时按需装对应 CLI。

## 7. 浏览器工具（CLI）

- **chrome-devtools**：`npm install -g chrome-devtools-mcp`，提供 `chrome-devtools` 命令；需本机 Chrome / Chromium。**插件默认不启用**；需要深度取证时在项目层启用，MCP 形态按项目 `.mcp.json` 自行配置（插件层不注册）。适合性能 trace / 内存堆快照 / Lighthouse / 网络 / cookie 深度取证。
- **playwright-cli**：`npm install -g @playwright/cli@latest`；跨 Chromium / Firefox / WebKit，适合日常自动化与 E2E。
- 两者都不注册常驻 MCP；chrome-devtools 默认不启用，需要 MCP 形态时按项目 `.mcp.json` 自行配置。

## 8. 前端辅助

- **lucide-icons**：插件目录内装依赖（Node ≥ 18）：
  `cd "${CLAUDE_PLUGIN_ROOT}/skills/lucide-icons/scripts" && npm install`
  可选离线图标源 `npm install lucide-static`；插件更新后需重跑一次。
- **@ant-design/cli**：`npm install -g @ant-design/cli`（Node ≥ 20），提供 `antd` 命令；antd 插件 skill 直接调 CLI，不注册 MCP。

## 8.1 安全测试与审查（security 插件）

- `/security:pentest` **核心工具必装**（缺失时命令 fail-closed，`pentest-preflight.mjs` exit 2）；阶段工具在进入对应阶段前必装，缺失记 `skipped(工具缺失)`。
- `/security:audit` 的扫描器为**可选增强**，缺失记 `SKIP(未验: 工具缺失)`，不阻塞静态审查。
- 插件**不代装、不内置二进制**；工具仅用于**已获书面授权**的目标。机器私有值（`SECLISTS_DIR` / `FOFA_KEY`）只放项目 `project.local.yaml`，不进 git。

核心工具：

| 工具 | 检查 | 安装（macOS / Debian·Go） | 用途 / 身份核对 |
| --- | --- | --- | --- |
| curl | `curl --version` | 系统自带 / `apt install curl` | HTTP 请求与复现 |
| nmap | `nmap --version` | `brew install nmap` / `apt install nmap` | 端口与服务识别 |
| nuclei | `nuclei -version` | `brew install nuclei` / `go install github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest`；模板 `nuclei -update-templates` | 模板化漏洞扫描 |
| ffuf | `ffuf -V` | `brew install ffuf` / `go install github.com/ffuf/ffuf/v2@latest` | 目录/参数爆破 |
| sqlmap | `sqlmap --version` | `brew install sqlmap` / `apt install sqlmap` | SQL 注入验证（`--risk=1 --level=1` 起步） |
| subfinder | `subfinder -version` | `brew install subfinder` / `go install github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest` | 子域枚举 |
| httpx | `httpx -version` / `httpx -h` | `brew install httpx` / `go install github.com/projectdiscovery/httpx/cmd/httpx@latest` | HTTP 存活与指纹；**必须是 ProjectDiscovery 版**（`/usr/bin/httpx` 可能是 Python 库 CLI） |
| jq | `jq --version` | `brew install jq` / `apt install jq` | JSON 处理 |
| SecLists | `[ -f "$SECLISTS_DIR/Discovery/Web-Content/common.txt" ]` | `brew install seclists` 或 `git clone https://github.com/danielmiessler/SecLists`；`project.local.yaml` 配 `SECLISTS_DIR` | 目录爆破字典 |

阶段工具（按需）：

| 阶段 | 工具 |
| --- | --- |
| 外网侦察 | dnsx / naabu / katana / FOFA（`FOFA_KEY` 可选） |
| Web 验证 | dalfox / commix / nikto / gobuster / feroxbuster / whatweb |
| 受控利用 | msfconsole / nc·ncat / socat / openssl |
| 隧道访问 | chisel / frp（frpc+frps）/ suo5 / ligolo-ng（至少一个） |
| 内网渗透 | fscan / gogo（至少一个）/ netexec·nxc / hydra |
| WebShell | 冰蝎 / 哥斯拉 / 蚁剑（用户自备，插件不下载） |
| 浏览器 | playwright-cli（见 §7） |
| 安全审查（可选） | gitleaks（密钥）、semgrep（SAST）、trivy（依赖/容器）、`npm audit` / `pip-audit` / `mvn dependency-check:check` |

## 9. 可选增强

- **架构图渲染**（diagramming 插件可选；architecture 依赖它出图）：`graphviz`（`brew install graphviz`）用于 DOT → SVG/PNG；`structurizr-cli` 用于 Structurizr DSL 校验/导出。两者未装不影响交付——图源文件照常落盘，缺失时如实说明即可。
- **uml-viewer**（第四库）：动态 UML 可视化，需 Clojure CLI + Java 21+；不进交付链，需要看图再装。
- **外部 skill 依赖**（agile-dev 可选增强）：见 [plugins/agile-dev/README.md](plugins/agile-dev/README.md)「可选外部 skill 依赖」。
- **AST 精查随 CLI 打包**：`nexusops-rules` 内置 web-tree-sitter WASM（java/python 语法），J06/J11/J15/J16/J18/J19/J20/J25 与 pytest AST 规则无需单独安装；解析失败自动回退正则（只少进不退）。

## 10. 一键体检

首选 CLI 体检（确定性、毫秒级；覆盖二进制 / node 基线 / 私有载体跟踪 / .gitignore / 模板 / mcp example，需 CLI ≥ 0.13.0）：

```bash
nexusops-rules doctor env --bin curl,uv,uvx,java,mvn,docker,mysql,antd,chrome-devtools,code-review-graph,playwright-cli
nexusops-rules metrics doctor   # 质量度量三库（crapper/mutator/dryer）
```

CLI 未装时手工核对：

```bash
git --version; curl --version | head -1
for py in python3 python py; do command -v "$py" >/dev/null 2>&1 && { "$py" --version; "$py" -c "import yaml; print('pyyaml', yaml.__version__)"; break; }; done
node --version; npm --version; uv --version
java -version 2>&1 | head -1; mvn -v 2>/dev/null | head -1
docker version --format '{{.Server.Version}}' 2>/dev/null || echo "docker daemon 未运行"
command -v mysql || command -v mariadb || echo "mysql client missing"
command -v antd || echo "antd missing"
command -v chrome-devtools || echo "chrome-devtools missing"
which code-review-graph || uvx code-review-graph --version
TOOLS_DIR="${QUALITY_TOOLS_DIR:-$HOME/.nexusops/tools}"
for t in crapper mutator dryer; do [ -x "$TOOLS_DIR/$t/$t" ] && echo "$t ok" || echo "$t missing"; done
command -v playwright-cli || echo "playwright-cli missing"
```

## 11. 装不上怎么办

- **缺什么报什么**：把缺失工具名 + 安装命令反馈给用户，不静默跳过、不伪造结果、不阻塞其余流程。
- **CLI 型 skill 先检查再干活**：`command -v <tool>` 为空就先给安装指引；用户确认装好后再继续。
- **网络受限**：GitHub 用镜像前缀（`https://ghfast.top/<原地址>`）或团队 gitee 镜像；pip 配镜像源（如清华源）；npm 配团队 registry。
- **装完重启会话**：插件与 MCP 配置变更均需重启 Claude Code / ZCode 生效。
