---
name: deploy
description: 本地 Docker 部署脚本规范（跨项目通用）。当用户要「写部署脚本、一键部署、重启服务、健康检查等待、部署失败回滚、清理容器网络、构建镜像脚本、reset 数据库、看容器日志」，或涉「双架构/arm64/amd64/交叉构建/buildx --platform/镜像架构不对/QEMU 慢/platform does not match」，或 review 部署/运维 bash 脚本时使用。覆盖：公共库+薄壳结构（多服务禁复制粘贴）、脚本骨架硬约定（set -euo pipefail/架构解析注入镜像 uname -m→后缀→:? 守卫配套/.env 禁配架构敏感镜像行）、应用镜像交叉构建（buildx --platform/多平台必须 --push/身份 tag）、健康门控与失败自动回滚（wait_healthy 轮询/容器退出 dump 日志 die/prev_ref 回滚）、清理与网络坑（精确删容器/裸网络 label 毒坑）、docker 命令惯例。不要用于：compose 文件与 Dockerfile 本身（查 devops:docker）、生产 CI/CD 流水线、通用业务 bash 工具脚本。
user-invocable: false
---

# deploy —— 本地 Docker 部署脚本规范

> 范围：驱动 compose/镜像构建的本地部署 bash 脚本。compose 与 Dockerfile 见 `devops:docker`。
> **写新部署脚本、改架构解析/回滚/清理流程前必读** [`references/deploy-script-templates.md`](references/deploy-script-templates.md)（脚本结构索引、变量与硬约定全文）；只调参跑既有脚本时不必读。可渲染全文在模板库 `deploy` 条目。

## 一、结构：公共库 + 薄壳

- **两个及以上服务/两份以上脚本 → 抽公共库**：颜色日志、compose 命令探测、健康等待、构建流程、回滚全进 lib（`deploy-common.sh` / `build-lib.sh`，被 source 不直接执行）；服务脚本薄壳化——只设变量（APP_NAME/端口/内存/JAR 路径）、可选定义回调（`pre_build`）、末尾 `deploy_flow "$@"`。**多服务复制粘贴整段脚本是反模式**：改一处健康门控要同步 N 份，必然漂移。
- **lib 自身不 `set -euo pipefail`**（被 source 时会串改调用方 shell 的标志）；入口脚本统一 `set -euo pipefail`。
- **构建职责分离**：`build-<svc>.sh` 是单服务隔离调试薄壳（带头注释警告「常规部署请用总入口」），日常全量构建/部署走总入口——绕过总入口会留下无 label 裸网络等毒状态（见四）。

## 二、脚本骨架硬约定

- **开头四件套**：`set -euo pipefail` + 颜色库（`[[ -t 1 ]]` TTY 检测，非 TTY 降级为空串防日志文件进转义符）+ `log_info/log_warn/log_error/log_step/die` + 路径自定位（`BASH_SOURCE` 定位，脚本任意 cwd 可跑）。
- **compose 命令探测 + bash 数组**：`docker compose` 优先、降级 `docker-compose`、都没有 `die`；命令存**数组**（`COMPOSE=(docker compose -f "$YML")`，调用 `"${COMPOSE[@]}" up -d`）——字符串拼命令遇空格就拆错。
- **架构解析（双架构防线，细节与全文见 [`references/deploy-script-templates.md`](references/deploy-script-templates.md) 一）**：`uname -m` 归一化（`aarch64→arm64`、`x86_64→amd64`）→ 按源的架构规则拼 tag 后缀（单架构源 arm64 → `-linuxarm64`，amd64 → 原 tag）→ `with_arch` 幂等拼装 → export 注入 compose。
- **架构敏感镜像行守卫**：compose 侧架构敏感镜像行配 `${VAR:?}` 守卫（报错文案指路本入口脚本），**`.env` 禁配架构敏感 `*_IMAGE` 行**。
- **镜像源前缀收敛**：收敛为 `REGISTRY` 变量（脚本兜底国内源，换源只改 .env）。
- **交叉构建**：给异构架构出包的应用镜像走 `buildx --platform`（多平台必须 `--push`），见 deploy-script-templates 一 / 三；构建前 `export DOCKER_BUILDKIT=1`。
- **.env 惯例**：不存在则从 `.env.example` 自动复制；`set -a; source .env; set +a` 导出。**可选变量必须兜底非空**：compose 里 `JAVA_OPTS: ${JAVA_OPTS}` 这类直传，空串会把镜像内 `ENV JAVA_OPTS` 默认值**整个冲掉**（容器缺 JVM 参数起不来），脚本层 `[ -z "${JAVA_OPTS:-}" ] && export JAVA_OPTS="<默认>"`。
- **构建产物校验门禁——构建前暂停 IDE Java 语言服务**：`pgrep -f redhat.java` → `kill -STOP`，trap EXIT 保证 `kill -CONT` 恢复；kill 会 VSCode 自动重启，STOP 不会。IDE 增量编译的坏桩 class 会污染 target。判据：本机在跑 IDE Java 语言服务才执行该步——无 IDE 或 CI 环境跳过；Windows 无 `pgrep`/`kill -STOP` 同样跳过，或手动在 IDE 里停用 Java 语言服务。
- **产物抽查**：打完 jar 用 `jar tf` 抽查产物无 `Unresolved compilation` 病桩才允许部署。
- **clean 失败处理**：`mvn clean` 失败重试 + 兜底强删 target——clean 失败继续 package 会复用旧坏桩。

## 三、健康门控与自动回滚（部署可靠性的核心）

- **wait_healthy 轮询**：`docker inspect --format '{{.State.Health.Status}}'` 等 `healthy`，上限 `${READY_TIMEOUT:-180}s`；**每轮先查容器还在不在**——不在（启动即崩）立即 `docker logs --tail 30` dump 后 `die`，fail-fast 不傻等满超时。
- **前置门控**：日常部署（app 层）先查 infra 就绪（网络存在 + 中间件容器全 healthy），未就绪直接退出并指路「先跑全量部署」——不带前置门控的 app up 会因网络/依赖缺失报出难懂的错误。
- **失败自动回滚**：部署前记 `prev_ref=$(docker inspect --format '{{.Config.Image}}' <容器>)`；新版本健康不过 → 删新容器、用 prev_ref 重起旧版本、exit 1。无历史版本明说「无回滚候选，请人工介入」。
- **rollback 子命令**：`docker images` 列历史 tag，排除 `:latest`/`<none>`/当前运行版本，取第一个重起 + wait_healthy 验证。前提：镜像 tag 不用 latest 覆盖历史（版本号 tag 留档）。

## 四、清理与网络坑

- **精确删容器**：逐个 `docker rm -f <容器名>`（容器名清单集中声明在 lib），只动业务不动中间件；**禁 `docker rm -f $(docker ps -q)` 一把梭**。
- **network rm 三步**：先 `docker network disconnect -f` 全部挂载容器（`docker network inspect` 枚举），再重试 `network rm` 3 次（端点释放是异步的，直接删常撞 "has active endpoints"），仍失败显式 `die` 给排查指引——**关键清理失败禁 `|| true` 静默吞**。
- **裸网络毒坑**：脚本裸 `docker network create` 建的同名网络没有 compose label，之后 `compose up` 报 "incorrect label"。防治：**只在实际起容器时建网**（`--build-only` 只产镜像不建网）；或建网后立即 `network rm`。
- **重置（reset）语义明确**：`down -v` + 重建，且**明确列出删哪些卷**（DB/缓存卷删，MQ/上传卷按需保留），收尾提示后续动作（「业务已断连，请跑 deploy-app --skip-build 重启」）。

## 五、docker 命令与输出惯例

- **存在性判断**：`docker ps --format '{{.Names}}' | grep -qx "<name>"`；**状态读取**：`docker inspect --format '{{.State.Health.Status}}'` / `'{{.Config.Image}}'` / `'{{.State.Running}}'`——禁 `docker inspect` 裸输出再 grep 关键字（脆弱）。
- **静默边界**：防御性清理（删不存在的容器/网络）`|| true`；**决策性步骤失败必须显式 die**（构建失败/网络删不掉/健康超时），错误信息带下一步动作。
- **多服务顺序构建**：逐服务跑、`2>&1 | sed "s/^/[${svc}] /"` 日志前缀、失败计数聚合，全完再统一判定；并行构建会让 Maven 模块竞争 target 互相污染，禁并行。
- **子命令路由**：`middleware|service|down|reset|logs|ps` + `--skip-build/--logs/-h` flag；`-h` 打印头注释（`sed -n '2,20p' "$0"`），头注释写全「做什么/前置/用法」。结束打印访问地址与健康检查 URL。
- **docker run 必须带 `--restart unless-stopped`**（容器退出/宿主重启自动拉起）；脚本内 curl 带 `--max-time` 兜底超时。

## 红线

- 禁多服务脚本整段复制粘贴（公共逻辑进 lib，薄壳只放差异变量与回调）。
- 入口脚本必须 `set -euo pipefail`；lib 内禁止（被 source 串改调用方）。
- 禁 compose/docker 命令字符串拼接（用 bash 数组）。
- 禁可选变量（JAVA_OPTS 等直传 compose 的）不兜底——空串冲掉镜像内默认值。
- 禁 wait_healthy 无超时上限、或容器退出后还傻等（退出即 dump 日志 die）。
- 禁部署失败不回滚（先记 prev_ref，失败重起旧版本；无候选明说人工介入）。
- 禁 `docker rm -f $(docker ps -q)` 一把梭删容器；禁 `docker run` 不带 `--restart`。
- 禁关键清理（network rm）失败 `|| true` 静默吞——disconnect + 重试后显式 die。
- 禁 --build-only 路径上建 docker 网络（裸网络无 label 毒化 compose up）。
- 禁并行构建 Maven 多服务（target 竞争互相污染）；顺序构建 + 日志前缀 + 失败聚合。
- 禁 curl 不带 `--max-time`（有界轮询循环内可酌情）。
- 禁 `.env` 配架构敏感 `*_IMAGE` 行（手填 plain tag = 拉错架构走 QEMU 静默降级）；镜像行由脚本注入 + compose `${VAR:?}` 守卫配套。
- 禁给异构架构出包裸 `docker build`（只产宿主架构）——`buildx --platform`；多平台禁 `--load`，必须 `--push`。
