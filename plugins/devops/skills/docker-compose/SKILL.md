---
name: docker-compose
description: docker-compose 编排规范（提炼自 nexusops devops 双 compose 与 ledger 三段 compose 实践）：文件组织（infra/app/react 分层拆文件/固定 project name=网络名防默认项目名漂移断网/跨 compose 用 external network + 脚本健康门控替代 depends_on）、服务发现（networks aliases/容器互访用服务名禁 localhost）、资源配额红线（memswap_limit 必须等于 mem_limit 禁吃 swap/redis --maxmemory 小于 mem_limit/JVM -Xmx 留余量）、healthcheck 全覆盖（pg_isready/redis-cli ping/bash /dev/tcp 探 rocketmq/wget 探 Java）与 depends_on condition: service_healthy、变量纪律（${VAR:-官方tag} 兜底按架构注入/${VAR:?msg} 敏感项强制/env_file 与 environment 覆盖关系）、卷与初始化（命名卷/init SQL 仅首启空卷执行/配置挂版本无关稳定路径）、rocketmq user root 坑与本地构建镜像 pull_policy never。当用户要「写 docker-compose、起中间件、服务起不来、depends_on 不生效、跨 compose 依赖、容器内存被杀 Exit 255、healthcheck 怎么写、容器互访不通、redis/postgres/rocketmq 容器编排」，或 review compose 文件时使用。不要用于：单个镜像 Dockerfile 与 nginx 配置（查 devops:docker-file）、部署脚本流程与清理逻辑（查 devops:deploy-script）、选中间件镜像版本（查 devops:docker-images）、K8s 编排。
user-invocable: false
---

# docker-compose —— 编排规范

> 范围：compose 文件怎么写（分层/网络/配额/健康检查/变量/卷）。镜像选型见 `devops:docker-images`，单镜像 Dockerfile 见 `devops:docker-file`，驱动 compose 的部署脚本见 `devops:deploy-script`。
> 完整可抄模板见 [`references/compose-templates.md`](references/compose-templates.md)（infra + app 双文件全文，含各中间件 healthcheck 与配额）。

## 一、文件组织与网络

- **按变更频率分层拆文件**：中间件一份（低频，`docker-compose-infra.yml`）、业务服务一份（高频重建，`docker-compose-app.yml`）、前端一份或并入业务。理由：日常部署只 up 业务层，不重启中间件（MQ 冷启 40s+），也不冒动数据库卷的风险。
- **`name:` 固定 project name，且 = 网络名**：`name: myproject` + 网络 `myproject`。漏配时 project name 取目录名，目录挪位置/改名 → volume/network 前缀全变 → 容器「找不到原来的网络/卷」，数据看似丢了。
- **跨 compose 依赖不用 depends_on**（不同 compose 项目互不可见）：infra compose 建网络（bridge），app compose `networks: {myproject: {external: true}}` 引用；就绪顺序由**部署脚本健康门控**保证（先 up infra 等 healthy 再 up app，见 `devops:deploy-script` 三）。同 compose 内才用 `depends_on: {svc: {condition: service_healthy}}`。
- **服务发现用 networks aliases**：每个服务 `networks: [myproject]` + 关键服务显式 `aliases: [postgres]`；容器互访一律写服务名/别名（`jdbc:postgresql://postgres:5432/...`），**禁写 localhost**（容器内 localhost 是自己）。
- **container_name 固定**：脚本要按名字 inspect/logs/精确删容器，固定名是脚本化前提；`restart: unless-stopped` 全覆盖（手动停的不拉起，其余拉起）。
- **本地构建的业务镜像**：`image: my-service:latest` + `pull_policy: never`（防 compose 误去 remote 拉）。

## 二、资源配额（红线最多的一节）

- **`memswap_limit` 必须与 `mem_limit` 相等**：单配 mem_limit 时容器吃紧仍可吃宿主（Docker Desktop VM）swap，表现为莫名 Exit 255/性能骤降，极难排查；相等 = 禁 swap，超限直接 OOM killed，现象明确（lint D10 逐 service 查）。排查口诀：`Exit=137 + OOMKilled=true` 是真 OOM（升 mem_limit 或降 -Xmx）；`Exit=255 + OOMKilled=false` 多是 Desktop VM 内存压力。
- **JVM 容器给足余量**：容器 limit 明显大于 `-Xmx`（堆 + Metaspace + 线程栈 + 直接内存；堆 3g 时容器 ≥6g）。Redis `--maxmemory` 必须小于 mem_limit（JVM/redis 自身开销之外还要留）。
- **配额全部走 `${VAR:-默认}` 变量化**（`mem_limit: ${SERVER_MEM_LIMIT:-2g}`），高低配机器同文件两档：.env.example 注释里写清每个数字的来历与低配覆盖段。

## 三、healthcheck 与依赖顺序

- **每个 service 都配 healthcheck**（lint D08 提醒）——脚本 wait_healthy 和 service_healthy 读的都是容器级探活。各中间件写法：
  - postgres：`pg_isready -U <user> -d <db>`；redis：`redis-cli ping`
  - rocketmq：`bash -c "exec 3<>/dev/tcp/127.0.0.1/9876 && exec 3>&-"`——镜像 ubuntu 有 bash **无 nc/curl**，且 /bin/sh 是 dash 不支持 /dev/tcp，**必须 bash -c**
  - Java：`wget -q -O /dev/null http://127.0.0.1:8080/actuator/health || exit 1`；前端 nginx：`wget -q -O /dev/null http://127.0.0.1/`
- **参数给足**：`interval 5-10s / timeout 3-5s / start_period 给足冷启动（Spring 40-60s）/ retries 5-12`。start_period 太短 → 冷启动期间被判死 → 反复重启。
- **同 compose 内依赖**：`depends_on: {上游: {condition: service_healthy}}`（lint D09 提醒裸 depends_on）。broker 类「端口通 ≠ 就绪」的，再加一条 exec 验证（如 `mqadmin clusterList`）或脚本侧兜底。

## 四、变量与配置注入

- **兜底与强制两用**：`${POSTGRES_IMAGE:-postgres:16-alpine}` 兜底（镜像按架构由脚本注入）；敏感项 `${JWT_SECRET:?必须显式提供}`——**缺失直接失败，禁静默用弱默认**（本地脚本可兜底随机生成 + WARN）。
- **env_file 与 environment 的关系**：`env_file` 批量灌（引用各子仓自己的 `.env`，凭据跟仓走不进 compose），`environment:` 显式覆盖本地指向（postgres/redis 容器名等）——environment 优先级高，`.env` 里的远程 DB 值被有意压掉。
- **`pwd` 语义**：compose 的相对路径基于 compose 文件所在目录（不是执行目录），跨目录引用子仓 `.env` 用 `../../<svc>/.env`。
- **数据双模式**：默认保数据（命名卷不删）；重置 = 专门脚本删指定卷 + 重建（明确列出删哪些卷，MQ 卷/上传卷按需保留，**禁一把梭 `down -v` 删全部**）。

## 五、卷与初始化

- **持久化用命名卷**（`pgdata:/var/lib/postgresql/data`）；配置文件挂载用 `:ro` 只读 + **版本无关稳定路径**（如 broker.conf 挂到镜像约定路径，升级镜像不改挂载点）。
- **init SQL**：挂 `/docker-entrypoint-initdb.d/`——**仅首启空卷时执行**，重启/已有数据不执行；schema 演进走应用迁移工具（Flyway），init 只放建库语句。
- **挂载点属主**：应用以非 root UID 跑时，Dockerfile 预建目录 + chown（见 `devops:docker-file` 二）；镜像没条件改时的兜底是 compose 显式 `user: root`（rocketmq 场景：官方镜像以非 root rocketmq 用户跑，但命名卷归 root，写 store 全失败 crash-loop——postgres/redis 镜像自 chown 不用提权，**只对确认需要的镜像提权**）。

## 验证清单

- [ ] compose 按变更频率分层拆文件，日常部署不触碰中间件/DB 卷
- [ ] `name:` 固定且 = 网络名；跨 compose 用 external network，同 compose 才 depends_on healthy
- [ ] 容器互访全用服务名/别名，无 localhost
- [ ] 每个 service 有 healthcheck（写法与镜像能力匹配：rocketmq 必须 bash /dev/tcp）
- [ ] mem_limit 与 memswap_limit 成对且相等；redis maxmemory < mem_limit；JVM -Xmx 留足余量
- [ ] 镜像 `${VAR:-官方tag}` 兜底；敏感项 `${VAR:?msg}` 强制显式
- [ ] 命名卷 + init SQL 只放建库；配置挂载 :ro + 稳定路径
- [ ] 提权（user: root）只用在确认卷属主冲突的镜像上
