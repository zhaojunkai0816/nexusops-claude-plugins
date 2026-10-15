# devops 插件

本地 Docker 部署规范 skill + 插件级 MCP 服务器（`.mcp.json` 注册 `uvx mcp-server-docker`，前提 uv + Docker daemon，选型与边界见 docker skill `references/mcp-docker.md`）。跨项目通用（规则真相源在本插件，不读项目本地 rules）。提炼自 nexusops devops 工作区（deploy/ 双 compose + build-lib 公共库）与 ledger（deploy.sh + 三段 compose）的真实实践。范围明确**不做生产 CI/CD**（Jenkinsfile/镜像仓库/SSH 远程发布），只覆盖本地 docker 部署与项目 Docker 资产。

## skills

- **docker**：镜像选型 / Dockerfile / compose 编排三合一。SKILL.md 是路由表 + 红线速览 + 验证清单；references 按场景分子目录，规范与全文模板分文件，按任务加载：
  - `docker-images.md`——基础/中间件镜像清单、镜像源（ddn-k8s 代理前缀、arm64 `-linuxarm64` 后缀）、版本纪律（pin 版本禁 latest、禁 digest 锁定、本地业务镜像 latest+pull_policy never 合法）。清单型，无模板。
  - `mcp-docker.md`——Docker MCP 服务器选型（`mcp-server-docker` 18 工具主配 vs `docker-mcp` 4 工具轻量替代）、mcpServers 配置写法（插件级/宿主手动/SSH 远程 DOCKER_HOST）、前提与安全边界。配置型，无模板。
  - `java/`——`dockerfile.md`（宿主构建只 COPY 模式、非 root UID 1001（alpine/ubuntu 语法坑）、挂载点预建 chown、TZ/HEALTHCHECK、ENTRYPOINT exec 收 SIGTERM、JVM 生产硬编码 dev 走 JAVA_OPTS、OCI LABEL）+ `dockerfile-templates.md`（Java 生产/dev Dockerfile 与 .dockerignore 全文）。
  - `nginx/`——`deploy.md`（React 两种进镜像模式（多阶段/宿主构建）、子路径部署、nginx.conf 六条惯例：SPA try_files、剥前缀反代两种方式、resolver 127.0.0.11、underscores_in_headers、client_max_body_size、host-gateway）+ `deploy-templates.md`（React Dockerfile ×2、nginx.conf、.dockerignore 全文）。
  - `compose/`——`compose.md`（分层拆文件、固定 project name=网络名、跨 compose external network + 脚本门控、aliases 服务发现、资源配额红线（memswap=memlimit）、healthcheck 全覆盖（各中间件写法真相源，rocketmq bash /dev/tcp）、变量纪律（兜底 vs `:?` 强制）、卷与 init SQL、rocketmq user root 坑）+ `compose-templates.md`（infra/app 双文件全文）。
- **deploy**：部署脚本。公共库+薄壳结构、脚本骨架硬约定（set -euo pipefail/颜色库/数组存命令/架构分流/.env 兜底）、健康门控与失败自动回滚、清理与网络坑（裸网络 label 毒、network rm 三步）、docker 命令惯例；`references/deploy-script-templates.md` 是 deploy-common.sh 全文 + 薄壳样例。

## 维护约定

- 每个事实只在一处陈述（真相源），他处一句话指路：探活写法/卷属主在 compose.md，版本纪律与 latest 豁免在 images.md，架构分流实现在 deploy。
- 语义类规范（镜像选型/编排分层/回滚策略）与机械可查红线都收在 skill 内，SKILL.md 速览、reference 详述两层。
- 镜像源（ddn-k8s 前缀）是团队网络环境惯例，docker-images.md 标注了「其他网络环境用官方源、规则不变」；跨项目通用。
- 版本/描述改动须同步 `plugin.json` 与根 `marketplace.json`（逐字一致）。
