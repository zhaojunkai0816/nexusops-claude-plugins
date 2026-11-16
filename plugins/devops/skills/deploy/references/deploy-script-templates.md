# 部署脚本模板索引（deploy-common + 薄壳 + 入口 + 交叉构建）

> **全文已抽成真模板**，模板在 `nexusops-template-library` 的 `deploy` 条目；结构与红线见本文件。项目名/服务名/端口由渲染变量替换。

## 一、模板位置与渲染

| 文件 | 职责 |
| --- | --- |
| `scripts/deploy-common.sh` | 公共库：颜色/日志、路径、compose 探测、`load_env`、架构解析与 `resolve_images`、`wait_healthy`、`remove_network`、`reset_db` |
| `scripts/build-lib.sh` | 构建元数据、`maven_package`、`docker_build_app` |
| `scripts/build-<app>.sh` | 后端镜像薄壳 |
| `scripts/build-web.sh` | 前端镜像薄壳 |
| `scripts/build-image.sh` | `buildx --platform` 交叉构建 |
| `deploy-infra.sh` / `deploy-app.sh` / `reset-db.sh` / `deploy.sh` | 入口：infra / app / 重置 / 总入口 |
| `.env.example` | 端口/凭据占位模板（架构敏感镜像行禁写） |

渲染由 `project:new` 执行（条目 `deploy`）；变量见下表。

## 二、变量

| 变量 | 用途 |
| --- | --- |
| `project_name` / `app_name` | 容器名 / compose 项目名 / 镜像名 |
| `backend_dir` / `jar_path` | Maven 构建目录与 jar 相对路径 |
| `java_major` / `http_port` / `web_port` | 运行时与端口 |
| `frontend_dir` | 前端目录（构建 web 镜像时用） |
| `registry` | 镜像源前缀（脚本内 `REGISTRY` 可覆盖） |

## 三、硬约定（改模板前逐条核）

- **公共逻辑全进 lib，薄壳只放差异变量**；禁多服务整段复制。
- **lib 不 `set -euo pipefail`**（被 source 会串改调用方）；入口脚本必须有。
- **compose/docker 命令用 bash 数组**，禁字符串拼接。
- **`JAVA_OPTS` 等直传 compose 的变量必须兜底非空**（空串会冲掉镜像内默认值）。
- **架构敏感镜像唯一注入点 = `resolve_images`**：`uname -m` 归一化 → 后缀 → `with_arch` 幂等拼装 → export；`.env` 禁配 `*_IMAGE` 行。
- **`wait_healthy` 必须超时上限 + 容器退出即 dump 日志**（fail-fast，不傻等）。
- **部署失败自动回滚**：先记上一镜像 ref，健康门控失败按 tag 重起旧版本；无候选明说人工介入。
- **网络删除三步**（disconnect → 重试 rm → 失败 die），禁静默吞。
- **`--build-only` 路径不建网络**（裸网络无 label 会毒化 compose up）。
- **异构架构出包必须 `buildx --platform`**；多平台禁 `--load`，必须 `--push`。

## 四、冒烟

```bash
for f in <项目根>/deploy/*.sh <项目根>/deploy/scripts/*.sh; do bash -n "$f" || exit 1; done
```