---
name: docker-images
description: 本地 Docker 部署常用镜像清单与选型规范：基础镜像（Java 生产 temurin 17-jre-alpine/dev 17-jre ubuntu 系/前端 builder node 20-alpine/nginx stable-alpine 托管）+ 中间件镜像（postgres 16-alpine/redis 7-alpine/rocketmq 5.3.3/dashboard）+ 镜像源（华为云 ddn-k8s 代理前缀解国内拉不动/arm64 加 -linuxarm64 后缀/compose 兜底脚本注入）+ 版本纪律（pin 具体版本禁 latest/禁 @sha256 digest 锁定/本地业务镜像 latest+pull_policy never 合法/架构切换 down+rebuild）。当用户要「选基础镜像、用什么 Java/Node/nginx/postgres/redis/rocketmq 镜像和版本、镜像拉不下来、国内镜像源、arm64/Apple Silicon 镜像」，或写 Dockerfile/compose 挑镜像时使用。不要用于：Dockerfile 指令写法（查 devops:docker-file）、compose 服务编排（查 devops:docker-compose）、部署脚本流程（查 devops:deploy-script）。
user-invocable: false
---

# docker-images —— 常用镜像清单与选型规范

> 范围：选镜像（基础镜像/中间件镜像/镜像源/版本纪律）。Dockerfile 指令怎么写见 `devops:docker-file`，compose 编排见 `devops:docker-compose`，部署脚本见 `devops:deploy-script`。
> 镜像源一节是 nexusops 团队网络环境的惯例（国内直连 Docker Hub 不稳）；其他网络环境直接用官方源即可，**规则不变、只换前缀**——agent 运行时按项目现状（Grep 现有 Dockerfile/compose 的 FROM/image 行）沿用该项目既有源，不强行换源。

## 一、基础镜像清单

| 用途 | 镜像 | 关键差异 |
| --- | --- | --- |
| Java 生产 | `eclipse-temurin:17-jre-alpine` | alpine 系，建用户用 BusyBox 语法 `addgroup -S` / `adduser -S` |
| Java dev（本机 dogfood） | `eclipse-temurin:17-jre` | **ubuntu 系**（部分镜像源的 arm64 变体已由 alpine 换 ubuntu），建用户须用 shadow 语法 `groupadd -r` / `useradd -r`——照抄 alpine 语法直接报错 |
| 前端 builder | `node:20-alpine3.20` | 多阶段构建的编译阶段，产物 dist 由下一阶段 COPY；pnpm 经 `npm install -g pnpm@9` 装 |
| 前端托管 | `nginx:stable-alpine3.23` | 用 **stable** 不用 mainline/latest；托管静态资源 + 反代 |

选型判据：**运行时镜像选 jre 不选 jdk**（不编译只要跑，体积差一倍）；builder 阶段才用全量工具链。同服务多环境（生产 amd64 / 本机 arm64）拆多个 Dockerfile 文件（`Dockerfile` / `Dockerfile.dev.arm64` / `Dockerfile.dev.amd64`），文件头注释放对照表，部署脚本按架构选文件。

## 二、中间件镜像清单（本地 compose 常用）

| 中间件 | 镜像 | compose healthcheck 配套 |
| --- | --- | --- |
| PostgreSQL | `postgres:16-alpine` | `pg_isready -U <user> -d <db>` |
| Redis | `redis:7-alpine` | `redis-cli ping` |
| RocketMQ | `apache/rocketmq:5.3.3` | `bash -c "exec 3<>/dev/tcp/127.0.0.1/9876 && exec 3>&-"`——该镜像基于 ubuntu，**有 bash 无 nc/curl**，且 /bin/sh 是 dash 不支持 /dev/tcp，**必须显式 bash -c**；namesrv 9876 / broker 10911 |
| RocketMQ 控制台 | `apacherocketmq/rocketmq-dashboard:latest` | `wget -q -O /dev/null http://127.0.0.1:8082` |

RocketMQ 额外两个坑：官方镜像默认以非 root 用户 `rocketmq` 跑，而 Docker 命名卷首挂归 root，写 store/日志全失败 → crash-loop，compose 里必须显式 `user: root`（postgres/redis 镜像启动会自 chown 数据目录，不用提权）；broker 就绪不能只看端口通，用 `docker exec <broker> sh mqadmin clusterList -n namesrv:9876` 验证注册。

## 三、镜像源与架构

- **国内拉不动官方源 → ddn-k8s 代理前缀**：`swr.cn-north-4.myhuaweicloud.com/ddn-k8s/docker.io/<官方路径>:<tag>`（华为云 SWR 对 Docker Hub 官方镜像的转发缓存），全仓库统一此前缀。
- **arm64 机器（Apple Silicon）**：同源 tag 加 `-linuxarm64` 后缀（如 `postgres:16-alpine-linuxarm64`）；amd64 用原 tag。
- **注入方式（机器差异不进 compose）**：compose 里镜像写 `${POSTGRES_IMAGE:-postgres:16-alpine}`（env 可覆盖，兜底官方多架构 tag）；部署脚本 `uname -m` case 分流后 `export` 具体架构镜像。compose 保持纯静态，换机器不改 yml。

## 四、版本纪律

- **基础/中间件镜像 pin 具体版本 tag，禁 `:latest`**——latest 指向随时间漂移，同 Dockerfile 两次构建产物不可复现，问题无法归因（lint D01 红线）。dashboard 这类无版本化 tag 的看板工具是唯一例外（不承载状态，漂移可接受）。
- **禁 `@sha256:<digest>` 锁定**：ddn-k8s 是转发缓存、滚动淘汰旧 digest，锁 digest 会在 BuildKit 报 `unexpected media type`；要可复现就 pin 版本 tag，不要锁 digest。
- **本地构建的业务镜像 `name:latest` + `pull_policy: never` 合法**：镜像不进 registry，latest 指本地最新一次构建；`pull_policy: never` 防 compose 误去 remote 拉。这层豁免只对 compose 的 `image:` 生效，**Dockerfile 的 `FROM :latest` 仍然禁**（lint D01 只查 FROM）。
- **架构切换 = down + rebuild**：业务镜像名不带架构后缀（arm64/amd64 同名），切架构必须删容器重建，不能混用旧镜像。

## 验证清单

- [ ] 基础/中间件镜像全部 pin 具体版本 tag（`:latest` 仅限 dashboard 类无版本化 tag 的工具）
- [ ] 无 `@sha256:` digest 锁定
- [ ] compose 中间件镜像带 `${VAR:-官方tag}` 兜底，架构差异由部署脚本注入而非写死在 yml
- [ ] 本机为 arm64 时确认镜像带 `-linuxarm64` 后缀（或该 tag 官方多架构可直接用）
- [ ] 项目沿用既有镜像源（Grep 现有 FROM/image 行确认），不擅自混用两个源
