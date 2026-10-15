# 部署脚本自建模板（deploy-common.sh 公共库骨架 + 薄壳样例 + wait_healthy + 自动回滚）

> 触发条件：项目没有等价部署库（Grep `deploy/` 或 `*deploy*.sh` 无命中）时按本模板自建。项目名/服务清单/端口按项目改。
> 同族同构约定：公共逻辑全进 `deploy-common.sh`（被 source，不直接执行、不 set 全局标志）；每个服务一份薄壳 `build-<svc>.sh`（设变量 + 可选 pre_build 回调 + `deploy_flow "$@"`）；总入口 `deploy-app.sh`（日常）/ `deploy-infra.sh`（全量）/ `reset-db.sh`（重置）调薄壳与 compose。
> 配套：compose 与 Dockerfile 模板见 `devops:docker` 的 references/（compose/compose-templates.md、java/dockerfile-templates.md、nginx/deploy-templates.md）。

## 〇、颜色库与基础助手（lib 开头）

```bash
#!/usr/bin/env bash
# deploy-common.sh —— 部署公共库,被 deploy-*.sh / build-*.sh source,不直接执行。
# 注意:本库不 set -euo pipefail(被 source 会串改调用方 shell);入口脚本统一 set -euo pipefail。

# 颜色输出:TTY 检测降级(管道/重定向时输出空串,防日志文件进转义符)
if [[ -t 1 ]]; then
    C_RED=$'\033[31m'; C_GREEN=$'\033[32m'; C_YELLOW=$'\033[33m'
    C_CYAN=$'\033[36m'; C_RESET=$'\033[0m'
else
    C_RED=""; C_GREEN=""; C_YELLOW=""; C_CYAN=""; C_RESET=""
fi
log_info()  { echo "${C_GREEN}[INFO]${C_RESET}  $*"; }
log_warn()  { echo "${C_YELLOW}[WARN]${C_RESET}  $*"; }
log_error() { echo "${C_RED}[ERROR]${C_RESET} $*"; }
log_step()  { echo ""; echo "${C_CYAN}========== $* ==========${C_RESET}"; }
die() { log_error "$*"; exit 1; }

# 路径自定位:任意 cwd 可跑
DEPLOY_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${DEPLOY_DIR}/.." && pwd)"
COMPOSE_INFRA="${DEPLOY_DIR}/compose/docker-compose-infra.yml"
COMPOSE_APP="${DEPLOY_DIR}/compose/docker-compose-app.yml"

# compose 命令探测:v2 插件优先,降级独立二进制,都没有 die
if docker compose version >/dev/null 2>&1; then
    COMPOSE=(docker compose)
elif command -v docker-compose >/dev/null 2>&1; then
    COMPOSE=(docker-compose)
else
    die "未找到 docker compose / docker-compose"
fi
# 调用惯例:COMPOSE 是数组 → "${COMPOSE[@]}" -f "$YML" up -d(字符串拼命令遇空格拆错)

# 容器/卷清单集中声明(脚本按名精确操作的前提)
APP_CONTAINERS=( "myproject-service" "myproject-web" )
INFRA_HEALTH_CONTAINERS=( "myproject-postgres" "myproject-redis" "myproject-mq-broker" )
RESET_VOLUMES=( "myproject_pgdata" "myproject_redisdata" )   # 明确列出:重置只删这些,MQ/上传卷保留
SERVICES=( "service" "web" )                                  # 构建顺序:Maven 多模块顺序构建防 target 竞争
READY_TIMEOUT="${READY_TIMEOUT:-180}"
```

## 一、架构分流与 .env（入口脚本开头）

```bash
set -euo pipefail                      # 入口脚本统一;lib 不 set
cd "$(dirname "$0")"

# .env:不存在从 example 复制;set -a 导出给 compose/子进程
if [ ! -f deploy/.env ] && [ -f deploy/.env.example ]; then
    cp deploy/.env.example deploy/.env
fi
if [ -f deploy/.env ]; then
    set -a; source deploy/.env; set +a
fi

# 可选变量兜底非空:compose 里 JAVA_OPTS: ${JAVA_OPTS} 直传,空串会把镜像内 ENV 默认值整个冲掉
if [ -z "${JAVA_OPTS:-}" ]; then
    export JAVA_OPTS="-server -Xss256k -Xms1g -Xmx1g -XX:MetaspaceSize=256m"
fi

# 架构分流:机器差异(Dockerfile 变体/镜像 tag)全在这,compose 保持纯静态
ARCH="$(uname -m)"
case "${ARCH}" in
    arm64|aarch64)
        export DOCKERFILE="Dockerfile.dev.arm64"
        export POSTGRES_IMAGE="swr.cn-north-4.myhuaweicloud.com/ddn-k8s/docker.io/postgres:16-alpine-linuxarm64"
        export REDIS_IMAGE="swr.cn-north-4.myhuaweicloud.com/ddn-k8s/docker.io/redis:7-alpine-linuxarm64"
        ;;
    x86_64|amd64)
        export DOCKERFILE="Dockerfile.dev.amd64"
        export POSTGRES_IMAGE="swr.cn-north-4.myhuaweicloud.com/ddn-k8s/docker.io/postgres:16-alpine"
        export REDIS_IMAGE="swr.cn-north-4.myhuaweicloud.com/ddn-k8s/docker.io/redis:7-alpine"
        ;;
    *) echo "[ERROR] 不支持的架构: $ARCH (仅支持 arm64/amd64)" >&2; exit 1 ;;
esac
export DOCKER_BUILDKIT=1
```

## 二、健康门控（lib）

```bash
# infra 就绪 = 网络存在 + 关键容器全 healthy(app 部署的前置门控)
infra_ready() {
    docker network ls --format '{{.Name}}' | grep -qx "myproject" || return 1
    local c st
    for c in "${INFRA_HEALTH_CONTAINERS[@]}"; do
        st=$(docker inspect --format '{{.State.Health.Status}}' "${c}" 2>/dev/null || echo "")
        [[ "${st}" == "healthy" ]] || return 1
    done
    return 0
}

# 等待一组容器 healthy;容器退出即 dump 日志 die(fail-fast,不傻等满超时)。
# bash 3.2 无 nameref,容器清单展开传参
wait_healthy() {
    local label="$1"; shift
    local -a containers=("$@")
    log_info "等待 ${label} 全部 healthy (最多 ${READY_TIMEOUT}s)..."
    local i=0 healthy_cnt=0 c st
    while [[ ${i} -lt ${READY_TIMEOUT} ]]; do
        for c in "${containers[@]}"; do
            if ! docker ps --format '{{.Names}}' | grep -qx "${c}"; then
                echo ""
                log_error "容器 ${c} 已退出,最近日志:"
                docker logs --tail 30 "${c}" 2>&1 || true
                die "启动失败"
            fi
        done
        healthy_cnt=0
        for c in "${containers[@]}"; do
            st=$(docker inspect --format '{{.State.Health.Status}}' "${c}" 2>/dev/null || echo "")
            [[ "${st}" == "healthy" ]] && healthy_cnt=$((healthy_cnt+1))
        done
        if [[ ${healthy_cnt} -eq ${#containers[@]} ]]; then
            log_info "✅ ${label} 就绪 (耗时约 $((i+1))s)"
            return 0
        fi
        printf "."; i=$((i+1)); sleep 1
    done
    log_error "等待 ${label} 超时(${READY_TIMEOUT}s),逐容器状态:"
    for c in "${containers[@]}"; do
        docker logs --tail 20 "${c}" 2>&1 | tail -5 || true
    done
    return 1
}
```

## 三、部署 + 失败自动回滚（lib）

```bash
# 部署 = 记回滚候选 → 删旧 → 起新 → 健康门控 → 失败自动回滚
deploy_container() {
    local image_tag="$1" container="$2" prev_ref
    prev_ref=$(docker inspect --format='{{.Config.Image}}' "${container}" 2>/dev/null || echo "")
    log_info "回滚候选: ${prev_ref:-(无历史版本)}"
    docker rm -f "${container}" >/dev/null 2>&1 || true          # 防御性清理,静默
    docker run -d --name "${container}" --restart unless-stopped \
        --network myproject "${image_tag}"
    if wait_for_one "${container}"; then
        log_info "✅ 部署成功"
    else
        log_warn "新版本未就绪,自动回滚"
        docker rm -f "${container}" >/dev/null 2>&1 || true
        if [[ -n "${prev_ref}" ]]; then
            docker run -d --name "${container}" --restart unless-stopped \
                --network myproject "${prev_ref}"
            sleep 3
            log_error "部署失败,已回滚到 ${prev_ref} (请检查新版本日志)"
            exit 1
        fi
        die "部署失败,且无历史版本可回滚,请人工介入"
    fi
}

# --rollback 子命令:列历史 tag,排除 latest/<none>/当前运行版本,取第一个
do_rollback() {
    local container="$1" image="$2" cur_ref candidates prev_ref
    cur_ref=$(docker inspect --format='{{.Config.Image}}' "${container}" 2>/dev/null || echo "")
    candidates=$(docker images "${image}" --format '{{.Repository}}:{{.Tag}}' \
                 | grep -v ':latest$' | grep -v ':<none>$' || true)
    [[ -n "${cur_ref}" && -n "${candidates}" ]] && candidates=$(echo "${candidates}" | grep -vFx "${cur_ref}" || true)
    prev_ref=$(echo "${candidates}" | head -1)
    [[ -n "${prev_ref}" ]] || die "没有可回滚的历史镜像 (仅 latest 或无镜像)"
    docker rm -f "${container}" >/dev/null 2>&1 || true
    docker run -d --name "${container}" --restart unless-stopped --network myproject "${prev_ref}"
    wait_for_one "${container}" && log_info "✅ 回滚成功: ${prev_ref}"
}
# 前提:镜像 tag 不用 latest 覆盖历史(版本号 tag 留档),否则无候选可回滚
```

## 四、网络清理与重置（lib + reset 脚本）

```bash
# 网络删除三步:disconnect 全部挂载容器 → 重试 rm 3 次 → 仍失败 die(给排查指引,禁静默吞)。
# 背景:docker rm -f 后端点释放是异步的,直接 rm 常撞 "has active endpoints";
# 而残留无 label 裸网络会让后续 compose up 报 "incorrect label"(难懂)。
remove_network() {
    local net="$1" attached net_removed=0
    attached=$(docker network inspect "${net}" \
        --format '{{range .Containers}}{{.Name}} {{end}}' 2>/dev/null || true)
    for c in ${attached}; do
        docker network disconnect -f "${net}" "${c}" >/dev/null 2>&1 || true
    done
    for _ in 1 2 3; do
        if docker network rm "${net}" >/dev/null 2>&1; then net_removed=1; break; fi
        sleep 1
    done
    [[ ${net_removed} -eq 1 ]] || die "网络 ${net} 删除失败,请手动排查: docker network inspect ${net}"
}

# reset:删指定卷重建(明确列出删哪些;禁一把梭 down -v 删全部——MQ/上传卷按需保留)
reset_db() {
    docker network ls --format '{{.Name}}' | grep -qx "myproject" || die "网络不存在,先跑全量部署"
    docker rm -f myproject-postgres myproject-redis >/dev/null 2>&1 || true
    local v
    for v in "${RESET_VOLUMES[@]}"; do
        docker volume rm "${v}" >/dev/null 2>&1 || true
    done
    "${COMPOSE[@]}" -f "${COMPOSE_INFRA}" up -d postgres redis
    wait_healthy "数据库" myproject-postgres myproject-redis || die "数据库重置失败"
    log_warn "业务服务 DB 连接已断,请跑: ./deploy/deploy-app.sh --skip-build 重启业务"
}
```

## 五、服务薄壳样例（build-<svc>.sh）

```bash
#!/usr/bin/env bash
# ⚠️ 常规本地部署请用 deploy/deploy-app.sh。本脚本仅单服务隔离调试(常规部署走总入口,
#    绕过会在 build_images 阶段留下无 label 裸网络,毒化后续 compose up)。
set -euo pipefail

# —— 服务差异全部在这几个变量(其余逻辑全在 build-lib.sh) ——
APP_NAME="my-service"
HOST_PORT="${HOST_PORT:-8080}"
CONTAINER_PORT="8080"
NETWORK_ALIAS="my-service"
CONTAINER_MEMORY="${CONTAINER_MEMORY:-1g}"
CONTAINER_CPUS="${CONTAINER_CPUS:-2.0}"
JAR_FILE="my-service-web/target/app.jar"

# 差异化 run 参数:先取公共部分,再追加本服务特有项(动态作用域回填 RUN_ARGS)
build_run_args() {
    local image_ref="$1"
    build_common_run_args                     # lib 提供:-d --name -p --restart --memory --cpus -v 日志卷 -e JAVA_OPTS
    RUN_ARGS+=(--network "${NETWORK}" --network-alias "${NETWORK_ALIAS}")
    local env_file="${PROJECT_DIR}/.env"
    if [[ -f "${env_file}" ]]; then
        RUN_ARGS+=(--env-file "${env_file}")  # 凭据跟子仓 .env;缺失 warn 跳过不阻断(容器可能起不来,提示到位即可)
    else
        log_warn "未找到 ${env_file},跳过 --env-file (容器缺 DB 等凭据,可能无法启动)"
    fi
    RUN_ARGS+=("${image_ref}")
}

source "$(dirname "${BASH_SOURCE[0]}")/build-lib.sh"
deploy_flow "$@"     # lib 主流程:parse_args(--test/--build-only/--logs/--rollback/-h) → 构建产物校验 → docker build → 部署/回滚
```

lib 侧 `deploy_flow` 骨架：

```bash
ACTION="deploy"    # deploy | rollback
deploy_flow() {
    parse_args "$@"                                            # for+case,未知参数报错 exit 1
    [[ "${ACTION}" == "rollback" ]] && do_rollback
    env_check                                                  # docker 存在/网络(--build-only 跳过——只产镜像不建网,防裸网络毒坑)
    maven_package                                              # 暂停 IDE jdt.ls(kill -STOP,trap EXIT 恢复 CONT) → clean 重试 → package → 产物病桩校验(jar tf 扫 Unresolved compilation)
    docker_build                                               # buildkit + --build-arg VERSION/VCS_REF/BUILD_DATE
    [[ "${BUILD_ONLY}" == true ]] && { log_info "仅构建完成"; exit 0; }
    deploy_container                                           # 三、的带自动回滚部署
}
```

## 红线

- **禁** 多服务脚本整段复制粘贴（公共逻辑进 lib，薄壳只放差异变量与回调）。
- **禁** lib 内 `set -euo pipefail`（被 source 串改调用方）；入口脚本必须有。
- **禁** compose/docker 命令用字符串拼接（用 bash 数组）。
- **禁** 可选变量（JAVA_OPTS 等直传 compose 的）不兜底——空串冲掉镜像内默认值。
- **禁** wait_healthy 无超时上限、或容器退出后还傻等（退出即 dump 日志 die）。
- **禁** 部署失败不回滚（先记 prev_ref，失败重起旧版本；无候选明说人工介入）。
- **禁** `docker rm -f $(docker ps -q)` 一把梭删容器（逐个精确删，清单集中在 lib）；禁 `docker run` 不带 `--restart`。
- **禁** 关键清理（network rm）失败 `|| true` 静默吞——disconnect + 重试后显式 die。
- **禁** --build-only 路径上建 docker 网络（裸网络无 label 毒化 compose up）。
- **禁** 并行构建 Maven 多服务（target 竞争互相污染）；顺序构建 + 日志前缀 + 失败聚合。
