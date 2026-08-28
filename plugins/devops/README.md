# devops 插件

本地 Docker 部署规范 skill + PostToolUse lint hook。跨项目通用（规则真相源在本插件 reference，不读项目本地 rules）。提炼自 nexusops devops 工作区（deploy/ 双 compose + build-lib 公共库）与 ledger（deploy.sh + 三段 compose）的真实实践。范围明确**不做生产 CI/CD**（Jenkinsfile/镜像仓库/SSH 远程发布），只覆盖本地 docker 部署与项目 Docker 资产。

## 组成

- **skills/**：docker-images（镜像清单与选型）+ docker-file（Dockerfile + 前端部署/nginx）+ docker-compose（编排）+ deploy-script（部署脚本）。方法论与红线靠 skill，细节与全文模板在各自 references/。
- **hooks/**：PostToolUse lint——Edit/Write 落盘 `Dockerfile*` / `*.sh` / `*compose*.yml|yaml` 后自动跑机械可查的死规则，按档分流：B 红线违规把清单反馈给 Claude 即时修复（exit 2，非阻塞，编辑已落盘），W 提醒违规经 `additionalContext` 注入（Claude 知悉，不强制修）。

## skills

- **docker-images**：基础/中间件镜像清单、镜像源（ddn-k8s 代理前缀、arm64 `-linuxarm64` 后缀）、版本纪律（pin 版本禁 latest、禁 digest 锁定、本地业务镜像 latest+pull_policy never 合法）。本身就是清单，无 reference。
- **docker-file**：构建产物两种模式（宿主构建 COPY vs 多阶段）、非 root UID 1001（alpine/ubuntu 用户语法坑）、挂载点预建 chown、TZ/HEALTHCHECK/ENTRYPOINT exec 收 SIGTERM、JVM 参数两档、OCI LABEL、.dockerignore；前端 React 两种进镜像模式 + nginx.conf 六条惯例（SPA try_files、剥前缀反代两种方式、resolver 127.0.0.11、underscores_in_headers、client_max_body_size、Linux host-gateway）。+ docker-file-templates（Java 生产/dev 双变体 + React 两模式 + nginx.conf + .dockerignore 全文）。
- **docker-compose**：分层拆文件、固定 project name=网络名、跨 compose external network + 脚本门控、aliases 服务发现、资源配额红线（memswap=memlimit）、healthcheck 全覆盖（各中间件写法，rocketmq bash /dev/tcp）、变量纪律（兜底 vs `:?` 强制）、卷与 init SQL、rocketmq user root 坑。+ compose-templates（infra/app 双文件全文）。
- **deploy-script**：公共库+薄壳结构、骨架硬约定（set -euo pipefail/TTY 颜色库/数组存命令/架构分流/.env 兜底）、健康门控与失败自动回滚、清理与网络坑（裸网络 label 毒、network rm 重试）、docker 命令惯例、构建产物校验门禁。+ deploy-script-templates（deploy-common.sh 全文 + 回滚 + 薄壳样例）。

## lint 规则（rules/ 一规则一文件）

| 码 | 档 | 规则 |
| --- | --- | --- |
| D01 | B | Dockerfile 基础镜像 `FROM :latest`（版本漂移不可复现），pin 具体版本 tag；`:latest-xxx` 带后缀真实 tag 不误伤 |
| D02 | B | ENTRYPOINT 收不到 SIGTERM：shell 形式，或 JSON 数组 `sh -c` 缺 `exec`（PID 1 问题）；多行 JSON 扫不到（宁漏勿扰） |
| D03 | B | 部署脚本缺 `set -e`：文件名 deploy*/build*/reset*/rollback* 或路径含 /deploy/ 的 .sh；`*lib*.sh`/`*common*.sh`（被 source 的库）豁免 |
| D04 | W | Dockerfile 无 HEALTHCHECK（纯构建/初始化镜像不需要，故 W） |
| D05 | W | Dockerfile 无 USER 非 root（rocketmq 等必须 root 属主卷合法，故 W） |
| D06 | W | `docker run` 缺 `--restart`（`--rm` 一次性/数组转发参数豁免；注释行跳过；续行合并后判） |
| D07 | W | curl 缺 `--max-time`/`--connect-timeout` 兜底超时（有界轮询循环内可酌情；注释行跳过） |
| D08 | W | compose service 缺 healthcheck（按 2 空格缩进逐 service 块查；数据卷/init 服务不需要，故 W） |
| D09 | W | compose `depends_on` 无 `condition: service_healthy`（纯顺序依赖合法，故 W） |
| D10 | W | compose service 有 `mem_limit` 无 `memswap_limit`（吃 swap → 莫名 Exit 255；逐 service 配对） |

规则分两档：**B 红线**（exit 2 → stderr，Claude 当场修）/ **W 提醒**（additionalContext 注入，Claude 知悉可酌情处理）。判据——误报面大或修复路径不确定（探活端点因项目而异/个别镜像必须 root）的规则用 W；FROM latest、缺 exec、缺 set -e 这类修复确定且后果重的用 B。

## 新增规则

往 `hooks/scripts/rules/` 丢一个脚本，文件名建议 `<规则码>-<slug>.sh`（`_` 前缀不参与发现），遵循契约：

- 入参：待检文件路径
- 输出：命中行 `<行号>\t<规则码>\t<提示>\t<档位>`（第 4 列档位 `B`=红线 / `W`=提醒，缺省 B；无命中无输出）
- 恒 `exit 0`

总入口 `devops-lint.sh` 自动发现并聚合，零改动。规则自带文件类型过滤（`Dockerfile*` / `*.sh` / `*compose*.yml|yaml`）。

## 手动全量扫描

```bash
bash <插件目录>/hooks/scripts/devops-lint.sh <Dockerfile | *.sh | *compose*.yml | dir>
```

退出码 0=干净或仅提醒（W）、1=有红线（B）违规；输出 `file:line: [Dxx] 提示`。目录递归自动跳过 `.git/` / `node_modules/` / `target/` / `dist/` 等。

## 维护约定

- hook 失败静默（exit 0），绝不阻塞 Claude——红线（B 档）反馈经 PostToolUse exit 2 送 stderr、提醒（W 档）经 `hookSpecificOutput.additionalContext` 注入，均非阻断。
- lint 只收**模式匹配可查、无需语义理解**的规则；语义类规则（镜像选型/编排分层/回滚策略）进 skill，不塞 lint。
- D01 的 latest 豁免边界：只查 Dockerfile 的 FROM，不查 compose 的 `image: xxx:latest`（本地构建业务镜像 + pull_policy never 是合法场景）。
- 镜像源（ddn-k8s 前缀）是团队网络环境惯例，skill 里标注了「其他网络环境用官方源、规则不变」；lint 规则与镜像源无关，跨项目通用。
- 版本/描述改动须同步 `plugin.json` 与根 `marketplace.json`（逐字一致）。
