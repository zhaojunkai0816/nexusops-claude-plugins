# Changelog

`devops` 插件的版本变更记录，版本号与 [`plugin.json`](.claude-plugin/plugin.json) / [`marketplace.json`](../../.claude-plugin/marketplace.json) 同步；由 [`scripts/generate-changelog.sh`](../../scripts/generate-changelog.sh) 基于 git 历史生成，发版 bump 后重跑更新。

## 1.4.3 - 2026-11-28

### 变更

- 全仓 md 语法层修复，self-lint 接入 md-format 门禁第四步（第三方快照隔离）
- 全 2 skill 内容深审与格式收敛——E/A/R 手术、粗体破折号清零、超长 description 覆盖枚举收敛、PREREQUISITES 与节号脆引用改节名、红线速览与骨架节拆子节

## 1.4.2 - 2026-11-28

### 修复

- description 删除否定边界与归属路由，正文边界收敛为执行约束

## 1.4.1 - 2026-11-27

### 变更

- feat(ainmm,project,web)!: 版本管理迁 project、骨架合并为 project-scaffold、设计系统迁 web

## 1.4.0 - 2026-11-24

### 新增

- 新增 Go 服务端/CLI/worker 技能插件与 go-developer 交付角色

## 1.3.3 - 2026-11-23

### 新增

- 全量插件补全 CHANGELOG 并接线发版维护

### 文档

- 收口 living 文档墓碑句与跨插件重复表述

## 1.3.2 - 2026-11-20

### 变更

- 清理正文排版 WARN，incident 接入 devops-engineer
- 移除记忆规则生成并清理规则路径与正文日期

## 1.3.1 - 2026-11-18

### 文档

- 全量正文治理，524 处可读性 ERROR 清零

## 1.3.0 - 2026-11-17

### 修复

- skill 全量评审修复——93 skill 按 skill-judge 静态评审后全量整改 + 25 插件 minor bump

## 1.2.0 - 2026-11-16

### 新增

- 模板脚手架抽离与 Java 基线切 Spring Boot 4.1

## 1.1.1 - 2026-11-10

### 修复

- 补齐 Windows/macOS 跨平台兼容

## 1.1.0 - 2026-11-10

### 新增

- 配置统一 project.local，插件去常驻 MCP 改 CLI 型

## 1.0.6 - 2026-11-06

### 新增

- update 技能按新基线迁移存量项目，补齐镜像迁移步骤

## 1.0.5 - 2026-11-06

### 新增

- 技术栈版本基线全量刷新，删除 modern-web-app

## 1.0.4 - 2026-11-05

### 新增

- marketplace/plugin.json 描述精简为一句话说明

### 修复

- 插件去项目关联成规并清存量——known-bad-patterns 新增反模式十二（「提炼自 …」来源归属整句删，项目名与团队泛化都不留/项目文档锚点禁/条件关联用团队 base 库泛称/外部开源借鉴只在 README 保留引用尊重开源）+ plugin-development 红线 Checklist 同步；存量清理 devops·python·java·project·code-review-graph·agile-dev·ainmm 的归属句与项目名锚点（python 1.1.0→1.1.1 / java 1.9.1→1.9.2 / project 1.6.0→1.6.1 / code-review-graph 1.7.0→1.7.1；devops 1.0.3、agile-dev 1.21.3 并入未推送同版本）

## 1.0.3 - 2026-11-04

### 新增

- 全量 32 插件 icon 落位——品牌标 Simple Icons 品牌色底/自研 Lucide 九种构图配方按域配色，ICON_MISSING 全清
- devops 部署规范双架构与镜像源纪律对齐实战——架构敏感镜像变量 ${VAR:?} 守卫+部署脚本 uname -m 解析注入取代 :- 兜底（.env 禁配 *_IMAGE 行）/buildx 交叉构建模板（多平台必须 --push 禁 --load）/禁 Docker Hub 裸名与 # syntax= 指令/QEMU 静默降级识别与验证，Java·前端 Dockerfile 基础镜像 ARG 注入+alpine/pnpm musl 原生绑定补装，compose 模板镜像行改守卫形态，双架构触发词进双 SKILL description + 三开发 agent 接线摘要同步（devops 1.0.2→1.0.3 / agile-dev 1.21.2→1.21.3）

## 1.0.2 - 2026-10-20

### 新增

- 开发 agent 接线 devops:docker——镜像源环境事实入 skill，本地镜像优先+compose 兜底国内源 arm64

## 1.0.1 - 2026-10-20

### 变更

- 全量 skill description 按 skill-design 方法论修复——两段式边界+触发词前置+超长压缩

## 1.0.0 - 2026-10-19

### 文档

- mcp-docker ref 只保留 ckreiling/mcp-server-docker，去掉 docker-mcp 替代项对比

### 变更

- 全量发布 1.0.0——30 个插件版本统一升 1.0.0 里程碑

## 0.2.1 - 2026-10-15

### 新增

- 插件级 Docker MCP（.mcp.json 注册 mcp-server-docker）+ 选型配置 ref

## 0.2.0 - 2026-10-15

### 变更

- 4 skill+hook 收编为 docker/deploy 双 skill，references 按场景分子目录

## 0.1.2 - 2026-08-29

### 修复

- lint hook 删死重 NotebookEdit matcher、D06 数组转发豁免放宽到行内任意位置引号花括号展开

## 0.1.1 - 2026-08-29

### 修复

- 体检修复 P0×6+P1 批次——lint hook 存量误报/ainmm↔agile-dev 契约断裂/伪变量入口/cases-e2e 死链，13 插件发版

## 0.1.0 - 2026-08-28

### 新增

- 新增 devops 插件——本地 Docker 部署规范（提炼自 nexusops deploy/ 与 ledger deploy 实践，明确不做生产 CI/CD）：docker-images skill（基础镜像 temurin 17-jre-alpine 生产/17-jre dev·node 20-alpine builder·nginx stable-alpine 托管 + 中间件 postgres 16-alpine/redis 7-alpine/rocketmq 5.3.3 清单；ddn-k8s 代理镜像源解国内拉不动/arm64 加 -linuxarm64 后缀/compose 兜底+脚本 uname -m 注入机器差异不进 yml；版本纪律 pin 具体版本禁 latest/禁 @sha256 digest 锁定（代理源淘汰旧 digest 报 unexpected media type）/本地业务镜像 latest+pull_policy never 合法/架构切换 down+rebuild）、docker-file skill（构建产物两种模式：宿主构建镜像只 COPY vs 多阶段镜像内 build+.dockerignore 保留产物瘦身；非 root 固定 UID/GID 1001，alpine addgroup -S vs ubuntu groupadd -r 用户语法坑；挂载点 Dockerfile 预建+chown 防命名卷首挂 root 属主写不进；TZ/EXPOSE/HEALTHCHECK wget 探活 start-period 给足冷启动；ENTRYPOINT exec 让 java 成 PID 1 收 SIGTERM 优雅停机，生产 JVM 硬编码 vs dev ENV JAVA_OPTS 可覆盖防空串冲默认，同 JVM 禁双 agent；OCI LABEL 版本溯源；前端 React 两种进镜像模式+nginx.conf 六条惯例——SPA try_files 防 404/剥前缀反代尾 / 与变量 rewrite 二选一勿混用/resolver 127.0.0.11 延迟解析防后端未起启动失败/underscores_in_headers 网关下划线头/client_max_body_size 对齐防 413/Linux host.docker.internal 需 --add-host host-gateway），附 docker-file-templates 全文模板 ref（Java 生产/dev 双变体+React 两模式+nginx.conf+.dockerignore）；docker-compose skill（infra/app 按变更频率分层拆文件/name 固定 project name=网络名防目录改名卷网前缀漂移/跨 compose external network+脚本健康门控替代 depends_on/aliases 服务发现容器互访禁 localhost/资源配额红线 memswap_limit=mem_limit 禁吃 swap 防 Exit 255·redis maxmemory<mem_limit·JVM -Xmx 留余量/healthcheck 全覆盖各中间件写法——rocketmq 镜像 ubuntu 无 nc/curl 且 dash 不支持 /dev/tcp 必须 bash -c/depends_on condition service_healthy/变量纪律 ${VAR:-官方tag} 兜底与 ${VAR:?msg} 敏感项强制/env_file+environment 覆盖关系/命名卷+init SQL 仅首启空卷执行/rocketmq 命名卷归 root 非提权 crash-loop 须 user: root 而PG/redis 自 chown 不用），附 compose-templates 全文模板 ref（infra+app 双文件）；deploy-script skill（公共库+薄壳结构多服务禁复制粘贴，lib 不 set 入口统一 set -euo pipefail/颜色库 TTY 检测降级/compose 命令探测+bash 数组防空格拆分/.env 自动复制 source+JAVA_OPTS 兜底/wait_healthy 轮询容器退出即 dump 日志 die fail-fast/app 部署 infra 前置门控/部署前记 prev_ref 失败自动回滚+rollback 子命令排除 latest/network rm 先 disconnect 再重试 3 次防 active endpoints/裸 network create 无 label 毒坑防 --build-only 不建网/精确删容器禁一把梭/顺序构建日志前缀失败聚合禁并行防 target 竞争/IDE jdt.ls SIGSTOP 防坏桩+产物病桩校验拒部署/子命令路由 -h 头注释），附 deploy-script-templates 全文模板 ref（deploy-common 骨架+wait_healthy+自动回滚+网络清理+薄壳）；PostToolUse lint hook 两档分流——B 红线档 exit 2 反馈强修（D01 FROM :latest/D02 ENTRYPOINT 缺 exec/D03 部署脚本缺 set -e，lib 与 common 豁免）、W 提醒档 hookSpecificOutput.additionalContext 注入不强制（D04 无 HEALTHCHECK/D05 无 USER root 运行/D06 docker run 缺 --restart 注释行跳过续行合并数组转发豁免/D07 curl 无超时/D08 compose 缺 healthcheck 逐 service 块查/D09 depends_on 无 service_healthy/D10 mem_limit 无 memswap_limit 逐 service 配对），rules/ 一规则一文件 4 列输出契约可扩展；nexusops devops 与 ledger 真实文件回归零 B 档误报（命中全为真实存量债：devops compose 8 处 memswap 缺失/轮询 curl/官方 nginx 镜像 root），README 两档判据与契约、plugin.json+marketplace.json 同步 0.1.0(0.1.0)、根 README 插件列表与启用样板同步
