# 基础/中间件镜像选型与版本纪律

> 触发条件：选基础/中间件镜像、镜像拉不动、arm64/Apple Silicon、版本 pin 纪律。清单型 reference，无模板。
> 镜像源一节是 nexusops 团队网络环境的惯例（国内直连 Docker Hub 不稳）；其他网络环境直接用官方源，**规则不变、只换前缀**——按项目现状（Grep 现有 Dockerfile/compose 的 FROM/image 行）沿用既有源，不强行换源。
> 配套：Java Dockerfile 见 [`java/dockerfile.md`](java/dockerfile.md)，前端部署见 [`nginx/deploy.md`](nginx/deploy.md)，compose 编排见 [`compose/compose.md`](compose/compose.md)，部署脚本见 `devops:deploy`。

## 一、基础镜像清单

| 用途 | 镜像 | 关键差异 |
| --- | --- | --- |
| Java 生产 | `eclipse-temurin:17-jre-alpine` | alpine 系，建用户用 BusyBox 语法 `addgroup -S` / `adduser -S` |
| Java dev（本机 dogfood） | `eclipse-temurin:17-jre` | **ubuntu 系**（部分镜像源的 arm64 变体已由 alpine 换 ubuntu），建用户须用 shadow 语法 `groupadd -r` / `useradd -r`——照抄 alpine 语法直接报错 |
| 前端 builder | `node:20-alpine3.20` | 多阶段构建的编译阶段，产物 dist 由下一阶段 COPY；pnpm 经 `npm install -g pnpm@9` 装 |
| 前端托管 | `nginx:stable-alpine3.23` | 用 **stable** 不用 mainline/latest；托管静态资源 + 反代 |

选型判据：**运行时镜像选 jre 不选 jdk**（不编译只要跑，体积差一倍）；builder 阶段才用全量工具链。同服务多环境（生产 amd64 / 本机 arm64）拆多个 Dockerfile 文件（`Dockerfile` / `Dockerfile.dev.arm64` / `Dockerfile.dev.amd64`），文件头注释放对照表，部署脚本按架构选文件。

## 二、中间件镜像清单（本地 compose 常用）

| 中间件 | 镜像 |
| --- | --- |
| PostgreSQL | `postgres:16-alpine` |
| MySQL | `mysql:8.0`（本地已有 ddn-k8s arm64 全称；init 仅建库，字符集 utf8mb4） |
| Redis | `redis:7-alpine` |
| RocketMQ | `apache/rocketmq:5.3.3`（基于 ubuntu：有 bash 无 nc/curl，探活写法见 [`compose/compose.md`](compose/compose.md) 三；默认以非 root 用户 rocketmq 跑，卷属主处理见 [`compose/compose.md`](compose/compose.md) 五） |
| RocketMQ 控制台 | `apacherocketmq/rocketmq-dashboard:latest`（无版本化 tag 的看板工具，唯一 latest 豁免） |

## 三、镜像源与架构

- **国内拉不动官方源 → ddn-k8s 代理前缀**：`swr.cn-north-4.myhuaweicloud.com/ddn-k8s/docker.io/<官方路径>:<tag>`（华为云 SWR 对 Docker Hub 官方镜像的转发缓存），全仓库统一此前缀。
- **arm64 机器（Apple Silicon）**：同源 tag 加 `-linuxarm64` 后缀（如 `postgres:16-alpine-linuxarm64`）；amd64 用原 tag。
- **本地已有镜像优先（防现场拉取）**：新项目选镜像先跑 `docker images` 查本机已拉清单，命中满足版本纪律的镜像（同用途、pin 版本相同或兼容）直接引用其完整 `repository:tag` 全称（保留原源前缀，不重打 tag）——零拉取秒起；未命中再按上面清单 + ddn-k8s 前缀拉。本机已拉清单是环境事实，优先级高于清单默认 tag。
- **机器差异不进 yml**：compose 镜像变量兜底默认写**国内源 arm64 变体全称**（如 `${POSTGRES_IMAGE:-swr.cn-north-4.myhuaweicloud.com/ddn-k8s/docker.io/postgres:16-alpine-linuxarm64}`）——dev 机裸跑 `docker compose up` 直起、不碰 Docker Hub（bosssoft-rule-engine 定稿实践）；amd64 或直连官方源在 `.env` 覆盖，服务器部署也可由部署脚本 `uname -m` 分流后 export 注入（见 `devops:deploy`）。compose 保持纯静态，换机器不改 yml。

## 四、版本纪律

- **基础/中间件镜像 pin 具体版本 tag，禁 `:latest`**——latest 指向随时间漂移，同 Dockerfile 两次构建产物不可复现，问题无法归因。dashboard 这类无版本化 tag 的看板工具是唯一例外（不承载状态，漂移可接受）。
- **禁 `@sha256:<digest>` 锁定**：ddn-k8s 是转发缓存、滚动淘汰旧 digest，锁 digest 会在 BuildKit 报 `unexpected media type`；要可复现就 pin 版本 tag，不要锁 digest。
- **本地构建的业务镜像 `name:latest` + `pull_policy: never` 合法**：镜像不进 registry，latest 指本地最新一次构建；`pull_policy: never` 防 compose 误去 remote 拉。这层豁免只对 compose 的 `image:` 生效，**Dockerfile 的 `FROM :latest` 仍然禁**。
- **架构切换 = down + rebuild**：业务镜像名不带架构后缀（arm64/amd64 同名），切架构必须删容器重建，不能混用旧镜像。

## 检查清单

- [ ] 基础/中间件镜像全部 pin 具体版本 tag（`:latest` 仅限 dashboard 类无版本化 tag 的工具）
- [ ] 无 `@sha256:` digest 锁定
- [ ] compose 中间件镜像带 `${VAR:-国内源arm64全称}` 兜底（不指 Docker Hub 官方源），架构差异由 .env 或部署脚本注入而非写死新 yml
- [ ] 本机为 arm64 时确认镜像带 `-linuxarm64` 后缀（或该 tag 官方多架构可直接用）
- [ ] 新项目脚手架已先查 `docker images` 本地清单（命中即用全称零拉取）
- [ ] 项目沿用既有镜像源（Grep 现有 FROM/image 行确认），不擅自混用两个源
