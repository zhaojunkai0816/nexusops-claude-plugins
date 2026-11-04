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

## 一、架构解析与 .env（入口脚本开头）

```bash
set -euo pipefail                      # 入口脚本统一;lib 不 set
cd "$(dirname "$0")"

# .env:不存在从 example 复制;set -a 导出给 compose/子进程。
# ⚠️ .env 禁配架构敏感 *_IMAGE 行——手填 plain tag 是拉错架构走 QEMU 的事故根源;
#    .env 只放端口/口令/REGISTRY 前缀/非架构变量,镜像行全部由下方 resolve 注入。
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

# ==================== 架构解析:归一化 → 后缀 → 幂等拼装 → 注入 ====================
# 单架构镜像源(ddn-k8s)无 manifest list,架构体现在 tag 后缀:arm64 → -linuxarm64,amd64 → 原 tag。
# compose 侧架构敏感镜像行写 ${VAR:?} 守卫(见 devops:docker 的 docker-images.md 三·3),
# 本脚本是唯一注入点——直连 compose 拿不到值会显式拒启,把拉错架构的静默事故变成显式失败。
REGISTRY_DEFAULT="swr.cn-north-4.myhuaweicloud.com/ddn-k8s/docker.io"
REGISTRY="${REGISTRY:-${REGISTRY_DEFAULT}}"        # 换源只改 .env 的 REGISTRY,不改脚本

detect_arch() {
    case "$(uname -m)" in
    arm64 | aarch64) echo "arm64" ;;
    x86_64 | amd64) echo "amd64" ;;
    *) echo "未知架构: $(uname -m)" >&2; exit 1 ;;
    esac
}

arch_suffix() {
    case "$1" in
    arm64) echo "-linuxarm64" ;;
    amd64) echo "" ;;
    *) echo "不支持的镜像架构: $1" >&2; exit 1 ;;
    esac
}

# 幂等:先剥已有后缀再拼当前架构的(重复执行/换架构都安全)
with_arch() {
    local base="$1" suffix="$2"
    base="${base%-linuxarm64}"
    printf '%s%s' "${base}" "${suffix}"
}

IMAGE_ARCH="${IMAGE_ARCH:-auto}"
[ "${IMAGE_ARCH}" = "auto" ] && IMAGE_ARCH="$(detect_arch)"   # --arch=amd64 之类可强制覆盖
export IMAGE_ARCH

resolve_images() {
    local suffix; suffix="$(arch_suffix "${IMAGE_ARCH}")"
    # 每个架构敏感镜像一行:脚本内默认值带 REGISTRY 前缀,with_arch 补后缀,export 注入 compose
    MYSQL_IMAGE="$(with_arch "${MYSQL_IMAGE:-${REGISTRY}/mysql:8.0}" "${suffix}")"
    REDIS_IMAGE="$(with_arch "${REDIS_IMAGE:-${REGISTRY}/redis:7-alpine}" "${suffix}")"
    RUNTIME_IMAGE="$(with_arch "${RUNTIME_IMAGE:-${REGISTRY}/library/eclipse-temurin:17-jre-alpine}" "${suffix}")"
    BUILDER_IMAGE="$(with_arch "${BUILDER_IMAGE:-${REGISTRY}/node:20-alpine3.20}" "${suffix}")"
    NGINX_IMAGE="$(with_arch "${NGINX_IMAGE:-${REGISTRY}/nginx:stable-alpine3.23}" "${suffix}")"
    export MYSQL_IMAGE REDIS_IMAGE RUNTIME_IMAGE BUILDER_IMAGE NGINX_IMAGE
    log_info "目标镜像架构: ${IMAGE_ARCH}($(uname -m)) → MySQL=${MYSQL_IMAGE} JRE=${RUNTIME_IMAGE}"
}
resolve_images

export DOCKER_BUILDKIT=1
```

> 旧写法（case 里每架构硬编码整串镜像 ref，两份重复清单）已被本节取代——归一化 + 后缀拼装一份清单管双架构，新增镜像只加一行。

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

## 六、应用镜像交叉构建（build-image.sh 模式：arm64 本机 ↔ amd64 服务器双架构出包）

`docker build` 默认只产宿主架构——Apple Silicon 上打的 arm64 镜像无法在 amd64 服务器跑（反之亦然）。给异构架构出包走 `docker buildx build --platform`，脚本化模板：

```bash
#!/usr/bin/env bash
# build-image.sh —— 用 buildx 构建指定 CPU 架构的应用镜像
# 用法:
#   ./build-image.sh                       # 默认构建宿主架构,--load 进本地 docker images
#   ./build-image.sh linux/amd64           # 给 amd64 服务器产镜像
#   ./build-image.sh linux/arm64,linux/amd64 --push   # 多架构必须 --push 推远端
# 前提:Dockerfile 基础镜像 ARG 注入(RUNTIME_IMAGE 等,见 devops:docker 的 java/dockerfile-templates.md)
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
[ -f "${SCRIPT_DIR}/../.env" ] && { set -a; . "${SCRIPT_DIR}/../.env"; set +a; }

APP_IMAGE="${APP_IMAGE:-my-service:latest}"
HOST_PLATFORM="linux/$(uname -m | sed 's/x86_64/amd64/; s/aarch64/arm64/')"
PLATFORMS="${1:-${APP_PLATFORMS:-${HOST_PLATFORM}}}"     # 参数 > .env 的 APP_PLATFORMS > 宿主架构

# 多平台 ⟹ 必须 --push:本地 Image Store 不支持 manifest list,--load 直接报错
OUTPUT_MODE="--load"
for arg in "$@"; do [ "${arg}" = "--push" ] && OUTPUT_MODE="--push"; done
if [ "${OUTPUT_MODE}" = "--load" ] && [ "${PLATFORMS}" != "${PLATFORMS#*,}" ]; then
    echo "错误:多架构(${PLATFORMS})不支持 --load,请加 --push 推送到远端仓库后由服务器 pull" >&2
    exit 1
fi

# 身份 tag:X.Y.Z-<sha>[-dirty] —— 回答「这份产物是哪次提交编出来的」;工作区脏加 -dirty 警示不可追溯
VERSION="$(grep -m1 -oE '<version>[^<]+</version>' pom.xml 2>/dev/null | sed -E 's|</?version>||g' | tr -d '[:space:]')"
SHA="$(git rev-parse --short HEAD 2>/dev/null || echo "")"
[ -n "$(git status --porcelain 2>/dev/null)" ] && SHA="${SHA}-dirty"

TAG_ARGS=(--tag "${APP_IMAGE}")
if [ -n "${VERSION}" ] && [ -n "${SHA}" ]; then
    TAG_ARGS+=(--tag "${APP_IMAGE%%:*}:${VERSION}-${SHA}")
fi

echo "==> 目标镜像: ${APP_IMAGE}  架构: ${PLATFORMS}  输出: ${OUTPUT_MODE}"
docker buildx build \
    --platform "${PLATFORMS}" \
    "${TAG_ARGS[@]}" \
    "${OUTPUT_MODE}" \
    "$(cd "${SCRIPT_DIR}/.." && pwd)"
```

- **交叉构建的目标基础镜像要跟平台走**：`--platform linux/amd64` 时 ARG 注入的基础镜像必须是 amd64 tag（单架构源无 manifest list，buildx 不会自动选型）——`--build-arg RUNTIME_IMAGE=<amd64 全称>` 显式传。
- **中间件不在本条范围**：官方多架构镜像 `docker pull` 自动选型（本仓库用的单架构源才需要 tag 后缀，见一）；本条只管本地构建的应用镜像。
- **验证**：出包后 `docker image inspect <image> --format '{{.Architecture}}'` 核对，或 `docker buildx imagetools inspect <远端镜像>` 看 manifest list。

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
- **禁** `.env` 配架构敏感 `*_IMAGE` 行（手填 plain tag = 拉错架构走 QEMU 静默降级）；架构敏感镜像行全部由脚本 `resolve_images` 注入，compose 侧 `${VAR:?}` 守卫配套（见一与 `devops:docker` 的 docker-images.md 三·3）。
- **禁** 给异构架构出包裸 `docker build`（只产宿主架构）——必须 `buildx --platform`；多平台禁 `--load`（本地 Image Store 不支持 manifest list，必须 `--push`）。
