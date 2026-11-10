# 预装能力清单（PREREQUISITES）

本仓库插件只提供 Claude 侧的方法论、hooks、agent 与 MCP 配置；**外部工具、仓库与服务需在机器 / 项目侧预装**。本文件按能力汇总全部外部依赖，装完重启 Claude Code 生效。

- 插件本身的启用开关见 [README.md](README.md) 的插件列表与 `/plugin` 面板，不在本文件。
- 凭据（token / 密码）一律走 `/plugin` 配置面板或进程环境，**不进仓库、不进项目文件**；本文只写占位符。

## 0. 通用基线

| 项 | 要求 | 用途 |
| --- | --- | --- |
| Claude Code | CLI **v2.1.287+**（Desktop v2.1.286+ / VS Code 扩展 v2.1.299+） | mod 形态：ainmm 观测/资源仪表、code-review-graph 图谱守护、autotest 覆盖率驾驶舱；旧版忽略 `modules` 静默降级 |
| git | 任意现代版本 | 所有插件；CRG post-commit hook |
| curl | 任意现代版本 | 健康检查、接口实测、下载 |
| python3 + pyyaml | Python 3.11+ | 插件配置 YAML 解析（CRG / project / react 等）、ainmm mod 入册脚本 |
| Node.js + npm/npx | ≥ 18（antd MCP 需 ≥ 20） | MCP server 启动、playwright-cli、lucide-icons |
| uv | 最新稳定版 | Python 项目工具链、CRG CLI、MCP（mysql / docker）、autotest 统一 `uv run` |

## 1. 语言与工程栈（项目基线）

| 栈 | 预装 | 用到的插件 |
| --- | --- | --- |
| Java 后端 | JDK 25 + Maven 3.9+ | java、jacoco、agile-dev java-developer、project:new |
| Python 后端 | Python 3.13 + uv（uv 管 ruff / mypy / pytest） | python、autotest、project:new |
| 前端 | Node 24 + pnpm | react、vue、antd、modern-web-app、project:new |
| 容器 | Docker + Docker Compose | devops、devops MCP、jacoco Docker 档、k6 Docker 兜底 |

> 版本是 `project:new` 的初始化基线；存量项目按现状，不强制升级。

## 2. 质量度量工具族（crapper / mutator / dryer）

Uncle Bob 开源 CLI 三件套，机器级安装一次、多项目复用；三库**同级**放同一目录（`mutator` 必须与 `crapper` 同级）：

```bash
TOOLS_DIR="${QUALITY_TOOLS_DIR:-$HOME/Code/open}"   # 可在 ~/.claude/.env 设 QUALITY_TOOLS_DIR 覆盖
git clone https://gitee.com/nexusops/crapper   "$TOOLS_DIR/crapper"
git clone https://gitee.com/nexusops/dryer     "$TOOLS_DIR/dryer"
git clone https://gitee.com/nexusops/mutator   "$TOOLS_DIR/mutator"
```

- **首跑自举**：三个 launcher 首次调用自动在各自仓库建 `.venv` 并 `pip install -e`（慢、需网络）。
- **语法解析包**：`tree-sitter-language-pack` 首次解析语言时从 GitHub Release 下载解析器包；GitHub 不可达报 `DownloadError` 时，把缓存 manifest（macOS `~/Library/Caches/tree-sitter-language-pack/<版本>/manifest.json`，Linux `~/.cache/tree-sitter-language-pack/<版本>/`）对应平台的 `url` 加镜像前缀（如 `https://ghfast.top/`）后重跑，下载仍按 sha256 校验。
- **探测**：`for t in crapper mutator dryer; do [ -x "$TOOLS_DIR/$t/$t" ] && echo "$t ok" || echo "$t missing"; done`
- **缺失处理**：如实反馈缺哪个工具（报名字 + 安装命令），不静默跳过、不编造分数。

## 3. 代码图谱 code-review-graph

- CLI：`uv tool install code-review-graph`（无 uv 用 `pip install --user code-review-graph`；团队既有装法是 `uvx code-review-graph` 直跑）。
- 配置解析：系统 `python3` + `pyyaml`。
- 项目侧接入：`.claude/code-review-graph.yaml` + 各仓 `register` / `build` + git post-commit hook —— 首次跑 `/code-review-graph:setup`（后续加仓可用 `/crg` 面板「接入并建图」一键）。
- 可选语义检索：`pip install "code-review-graph[embeddings]"`（或配云 provider 环境变量）。
- mod 图谱守护：Claude Code 版本见第 0 节。

## 4. 测试与覆盖率

- **Python 测试**：`uv` + `pytest`（项目内 dev 依赖，`uv sync` 安装）；接口自动化额外依赖看项目 `pyproject.toml`。
- **Playwright**：`npm install -g @playwright/cli@latest`（Node ≥ 18）；首次 `open` 提示缺浏览器时按提示 `npx playwright install chromium`。
- **Allure 报告 CLI**（可选）：`brew install allure`（只影响本地看报告）。
- **autotest-loop CLI**：随 autotest 插件分发 jar，需 **JRE 8+**；备选全局 `npm i -g nexusops-autotest-loop-cli`（易与插件 jar 漂移，默认不用）。
- **JaCoCo**：Maven 插件（项目内 `jacoco-maven-plugin`），无需全局 CLI；agent runtime jar 与分析端同 0.8.x 系列。
- **UI 运行时覆盖率**（可选，`live-` 轮）：独立仓 `nexusops-fe-coverage-agent`（CDP 拉取 / 页内 beacon 上报 → collector 聚合），用到时按其 README 部署。

## 5. 性能验证

- **k6**：`brew install k6`，或 Docker 镜像 `grafana/k6`。
- **Lighthouse CI**：项目内 `npm i -D @lhci/cli`。
- 栈专项工具：JMH / async-profiler / arthas（Java）、cProfile / py-spy / tracemalloc（Python）、浏览器 Profiler（前端）、EXPLAIN（数据库）——按任务临时装，无全局要求。

## 6. 部署与数据库

- **Docker MCP**：`uvx mcp-server-docker`，前提 `uv` + Docker daemon 运行中。
- **MySQL MCP**：`uvx mysql_mcp_server`，前提 `uv` + 可连的 MySQL 服务；连接信息在 `/plugin` 配置面板填 `MYSQL_USER` / `MYSQL_PASSWORD` / `MYSQL_DATABASE` / host / port。
- **Redis / PostgreSQL / RocketMQ 等中间件**：按项目 compose 起，不要求全局安装客户端。

## 7. MCP 与浏览器

| MCP | 启动方式 | 额外前提 |
| --- | --- | --- |
| mysql | `uvx mysql_mcp_server` | uv、MySQL 服务、连接配置 |
| docker | `uvx mcp-server-docker` | uv、Docker daemon |
| yuque | `npx -y yuque-mcp` | Node；语雀 Personal Token（`/plugin` 配置） |
| antd | `npx -y @ant-design/cli mcp` | Node ≥ 20、antd CLI ≥ 6.3.5 |
| chrome-devtools | `npx chrome-devtools-mcp@1.9.0` | Node；本机 Chrome / Chromium |

## 8. 前端辅助

- **lucide-icons**：插件目录内装依赖（Node ≥ 18）：
  `cd "${CLAUDE_PLUGIN_ROOT}/skills/lucide-icons/scripts" && npm install`
  可选离线图标源 `npm install lucide-static`；插件更新后需重跑一次。
- **@ant-design/cli**（可选全局）：`npm install -g @ant-design/cli`，供 antd 插件 Setup 走 CLI；MCP 本身走 npx，不依赖全局安装。

## 9. 可选增强

- **架构图渲染**（diagramming 插件可选；architecture 依赖它出图）：`graphviz`（`brew install graphviz`）用于 DOT → SVG/PNG；`structurizr-cli` 用于 Structurizr DSL 校验/导出。两者未装不影响交付——图源文件照常落盘，缺失时如实说明即可。
- **uml-viewer**（第四库）：动态 UML 可视化，需 Clojure CLI + Java 21+；不进交付链，需要看图再装。
- **外部 skill 依赖**（agile-dev 可选增强）：见 [plugins/agile-dev/README.md](plugins/agile-dev/README.md)「可选外部 skill 依赖」。

## 10. 一键体检

```bash
git --version; curl --version | head -1
python3 --version; python3 -c "import yaml; print('pyyaml', yaml.__version__)"
node --version; npm --version; uv --version
java -version 2>&1 | head -1; mvn -v 2>/dev/null | head -1
docker version --format '{{.Server.Version}}' 2>/dev/null || echo "docker daemon 未运行"
which code-review-graph || uvx code-review-graph --version
TOOLS_DIR="${QUALITY_TOOLS_DIR:-$HOME/Code/open}"
for t in crapper mutator dryer; do [ -x "$TOOLS_DIR/$t/$t" ] && echo "$t ok" || echo "$t missing"; done
command -v playwright-cli || echo "playwright-cli missing"
```

## 11. 装不上怎么办

- **缺什么报什么**：把缺失工具名 + 安装命令反馈给用户，不静默跳过、不伪造结果、不阻塞其余流程。
- **网络受限**：GitHub 用镜像前缀（`https://ghfast.top/<原地址>`）或团队 gitee 镜像；pip 配镜像源（如清华源）；npm 配团队 registry。
- **装完重启 Claude Code**：插件与 MCP 配置变更均需重启生效。
