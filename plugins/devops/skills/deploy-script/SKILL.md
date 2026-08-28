---
name: deploy-script
description: 本地 Docker 部署脚本规范（提炼自 nexusops deploy/ 与 ledger deploy.sh 实践）：公共库+薄壳结构（颜色日志/compose 探测/健康等待/构建流程进 lib，服务脚本薄壳化设变量+回调，多服务禁复制粘贴）、脚本骨架硬约定（set -euo pipefail/TTY 检测降级颜色库/bash 数组存 compose 命令防空格拆分/uname -m 架构分流注入镜像与 Dockerfile/.env 自动复制 source/JAVA_OPTS 兜底防空串冲掉镜像默认）、健康门控与自动回滚（wait_healthy 轮询 inspect health status/容器退出立即 dump 日志 die fail-fast/部署前记 prev_ref 失败重起旧镜像/rollback 子命令排除 latest 取历史）、清理与网络坑（network rm 先 disconnect 再重试/裸 network create 无 label 毒坑致 compose incorrect label/--build-only 不建网/精确删容器不动中间件）、docker 命令惯例（ps|grep -qx 存在性/inspect --format/清理 || true 但关键步骤显式重试后 die/顺序构建日志前缀失败聚合/子命令路由）。当用户要「写部署脚本、部署脚本、一键部署、重启服务、健康检查等待、部署失败回滚、清理容器网络、构建镜像脚本、reset 数据库、看容器日志」，或 review 部署/运维 bash 脚本时使用。不要用于：compose 服务定义本身（查 devops:docker-compose）、Dockerfile 编写（查 devops:docker-file）、生产 CI/CD 流水线、通用业务 bash 工具脚本。
user-invocable: false
---

# deploy-script —— 本地 Docker 部署脚本规范

> 范围：驱动 compose/镜像构建的本地部署 bash 脚本。compose 怎么写见 `devops:docker-compose`，Dockerfile 见 `devops:docker-file`。
> 公共库与薄壳的完整可抄骨架见 [`references/deploy-script-templates.md`](references/deploy-script-templates.md)（deploy-common.sh 全文 + wait_healthy + 自动回滚 + 薄壳样例）。

## 一、结构：公共库 + 薄壳

- **两个及以上服务/两份以上脚本 → 抽公共库**：颜色日志、compose 命令探测、健康等待、构建流程、回滚全进 lib（`deploy-common.sh` / `build-lib.sh` 模式，被 `source` 不直接执行）；服务脚本薄壳化——只设变量（APP_NAME/端口/内存/JAR 路径）、可选定义回调（`pre_build`）、末尾 `deploy_flow "$@"`。**多服务复制粘贴整段脚本是反模式**：改一处健康门控要同步 N 份，必然漂移。
- **lib 自身不 `set -euo pipefail`**（被 source 时会串改调用方 shell 的标志）；入口脚本统一 `set -euo pipefail`（lint D03 对 deploy*/build*/reset*/rollback* 命名的入口查红线，自动豁免 `*lib*.sh`/`*common*.sh`）。
- **构建职责分离**：`build-<svc>.sh` 是单服务隔离调试薄壳（带「常规部署请用 deploy-app.sh」头注释警告），日常全量构建/部署走总入口——单服务脚本绕过总入口会留下无 label 裸网络等毒状态（见四）。

## 二、脚本骨架硬约定

- **开头四件套**：`set -euo pipefail` + 颜色库（`[[ -t 1 ]]` TTY 检测，非 TTY 降级为空串防日志文件进转义符）+ `log_info/log_warn/log_error/log_step/die` + 路径自定位（`DEPLOY_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"`，脚本任意 cwd 可跑）。
- **compose 命令探测 + bash 数组**：`docker compose` 优先、降级 `docker-compose`、都没有 `die`；命令存**数组**（`COMPOSE=(docker compose -f "$YML")`，调用 `"${COMPOSE[@]}" up -d`）——字符串拼命令遇空格就拆错。
- **架构分流**：`uname -m` case（arm64|aarch64 / x86_64|amd64，else 报错退出）→ export 具体 Dockerfile 文件名与带架构后缀的镜像 env；compose 里全是 `${VAR:-官方tag}` 兜底（机器差异不进 yml）。构建前 `export DOCKER_BUILDKIT=1`。
- **.env 惯例**：不存在则从 `.env.example` 自动复制；`set -a; source .env; set +a` 导出。**可选变量必须兜底非空**：compose 里 `JAVA_OPTS: ${JAVA_OPTS}` 这类直传，空串会把镜像内 `ENV JAVA_OPTS` 默认值**整个冲掉**（容器缺 JVM 参数起不来），脚本层 `[ -z "${JAVA_OPTS:-}" ] && export JAVA_OPTS="<高配默认>"`。
- **构建产物校验门禁**：Java 构建前暂停 IDE Java 语言服务（`pgrep -f redhat.java` → `kill -STOP`，trap EXIT 保证 `kill -CONT` 恢复；kill 会 VSCode 自动重启，STOP 不会）——IDE 增量编译的坏桩 class 会污染 target；打完 jar 用 `jar tf` 抽查产物无 `Unresolved compilation` 病桩才允许部署。`mvn clean` 失败重试 + 兜底强删 target——clean 失败继续 package 会复用旧坏桩。

## 三、健康门控与自动回滚（部署可靠性的核心）

- **wait_healthy 轮询**：`docker inspect --format '{{.State.Health.Status}}'` 等 `healthy`，上限 `${READY_TIMEOUT:-180}s`；**每轮先查容器还在不在**——`docker ps | grep -qx` 不在（启动即崩）立即 `docker logs --tail 30` dump 后 `die`，fail-fast 不傻等满超时。
- **前置门控**：日常部署（app 层）先查 infra 就绪（网络存在 + 中间件容器全 healthy），未就绪直接退出并指路「先跑全量部署」——不带前置门控的 app up 会因网络/依赖缺失报出难懂的错误。
- **失败自动回滚**：部署前记 `prev_ref=$(docker inspect --format '{{.Config.Image}}' <容器> 2>/dev/null || echo "")`；新版本健康不过 → 删新容器、用 prev_ref 重起旧版本、exit 1。无历史版本明说「无回滚候选，请人工介入」。
- **rollback 子命令**：`docker images <image> --format ...` 列历史 tag，排除 `:latest`/`<none>`/当前运行版本，取第一个重起 + wait_healthy 验证。前提：镜像 tag 不用 latest 覆盖历史（版本号 tag 留档）。

## 四、清理与网络坑

- **精确删容器**：逐个 `docker rm -f <容器名>`（容器名清单集中声明在 lib），只动业务不动中间件；**禁 `docker rm -f $(docker ps -q)` 一把梭**。
- **network rm 三步**：先 `docker network disconnect -f` 全部挂载容器（`docker network inspect --format '{{range .Containers}}{{.Name}} {{end}}'` 枚举），再重试 `network rm` 3 次（端点释放是异步的，直接删常撞 "has active endpoints"），仍失败显式 `die` 给排查指引——**关键清理失败禁 `|| true` 静默吞**（后面 compose up 会报出难懂的 label 错）。
- **裸网络毒坑**：脚本里裸 `docker network create` 建的同名网络没有 compose label，之后 `compose up` 报 "incorrect label"。防治：**只在实际起容器时建网**（`--build-only` 只产镜像不建网）；或建网后立即 `network rm`。
- **重置（reset）语义明确**：`down -v` + 重建，且**明确列出删哪些卷**（DB/缓存卷删，MQ/上传卷按需保留），收尾提示后续动作（「业务已断连，请跑 deploy-app --skip-build 重启」）。

## 五、docker 命令与输出惯例

- **存在性判断**：`docker ps --format '{{.Names}}' | grep -qx "<name>"`；**状态读取**：`docker inspect --format '{{.State.Health.Status}}'` / `'{{.Config.Image}}'` / `'{{.State.Running}}'`——禁 `docker inspect` 裸输出再 grep 关键字（脆弱）。
- **静默边界**：防御性清理（删不存在的容器/网络）`|| true`；**决策性步骤失败必须显式 die**（构建失败/网络删不掉/健康超时），错误信息带下一步动作。
- **多服务顺序构建**：逐服务跑、`2>&1 | sed "s/^/[${svc}] /"` 日志前缀、失败计数聚合，全完再统一判定（部分失败 → die 提示已中止）；并行构建会让 Maven 模块竞争 target 互相污染，禁并行。
- **子命令路由**：`middleware|service|down|reset|logs|ps` + `--skip-build/--logs/-h` flag；`-h` 打印头注释（`sed -n '2,20p' "$0"`），头注释写全「做什么/前置/用法」。结束打印访问地址与健康检查 URL。
- **脚本内 curl 带超时**：`--max-time` 兜底（lint D07 提醒；有界轮询循环内可酌情）。

## 验证清单

- [ ] ≥2 份脚本已有公共库；服务脚本薄壳（变量 + 回调 + deploy_flow），无整段复制粘贴
- [ ] 入口脚本 set -euo pipefail；颜色库带 TTY 降级；路径自定位任意 cwd 可跑
- [ ] compose 命令探测 + bash 数组；架构分流 case 全覆盖（未知架构报错退出）；DOCKER_BUILDKIT=1
- [ ] .env 自动复制 + source；JAVA_OPTS 等直传 compose 的变量兜底非空
- [ ] wait_healthy 有超时上限、容器退出即 dump 日志 die；app 部署有 infra 前置门控
- [ ] 部署前记 prev_ref，失败自动回滚；rollback 子命令排除 latest/&lt;none&gt;/当前版本
- [ ] 容器精确删；network rm 走 disconnect+重试，关键清理失败显式 die 不静默
- [ ] --build-only 不建网（防裸网络 label 毒坑）；构建产物有校验门禁（病桩拒部署）
