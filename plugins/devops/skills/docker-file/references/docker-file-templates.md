# Dockerfile / nginx 自建模板（Java 生产与 dev 双变体 + React 两种模式 + nginx.conf）

> 触发条件：项目没有等价 Dockerfile（Grep `Dockerfile*` 无命中）时按本模板自建。镜像名/端口/模块路径按项目改，镜像源与版本 tag 见 `devops:docker-images`。
> 同族同构约定：多环境是「每服务多个 Dockerfile 文件」（`Dockerfile` 生产 amd64 / `Dockerfile.dev.arm64` / `Dockerfile.dev.amd64` 本机），不是单文件多 stage 参数化；文件头注释放「生产 vs dev」差异对照表。
> 配套：容器编排与资源配额见 `devops:docker-compose`；驱动构建的脚本见 `devops:deploy-script`。

## 〇、Java 生产 Dockerfile（单阶段，宿主构建产物只 COPY）

```dockerfile
# ============================================================================
# 生产镜像(amd64)。构建前提:宿主 mvn package 产出 <module>-web/target/app.jar,
# 本文件只 COPY 不在镜像内编译。构建由 deploy 脚本统一驱动(build-args 传版本元数据)。
# 与 dev 变体差异:无 JaCoCo agent / JVM 参数硬编码不可覆盖 / 基础镜像 alpine amd64。
# ============================================================================
FROM swr.cn-north-4.myhuaweicloud.com/ddn-k8s/docker.io/library/eclipse-temurin:17-jre-alpine

ARG APP_NAME="my-service"          # 镜像名,构建脚本 -build-arg 注入
ARG VERSION=1.0.0
ARG VCS_REF=unknown                # git 短 commit
ARG BUILD_DATE=unknown             # date -u +"%Y-%m-%dT%H:%M:%SZ"
LABEL org.opencontainers.image.title="${APP_NAME}" \
      org.opencontainers.image.version="${VERSION}" \
      org.opencontainers.image.revision="${VCS_REF}" \
      org.opencontainers.image.created="${BUILD_DATE}" \
      org.opencontainers.image.base.name="eclipse-temurin:17-jre-alpine"

# 非 root:alpine(BusyBox)语法;固定 UID/GID 1001 让挂载卷属主可预期
RUN addgroup -S -g 1001 app \
    && adduser -S -u 1001 -G app app \
    && mkdir -p /data/logs /tmp/dumps /app /app/uploads \
    && chown -R app:app /data/logs /tmp/dumps /app

# 挂载点已预建(命名卷首挂到不存在目录 Docker 会以 root 建,app 写不进——勿删 mkdir/chown)
WORKDIR /app
COPY --chown=app:app my-service-web/target/app.jar app.jar

ENV TZ=Asia/Shanghai
RUN ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone

EXPOSE 8080

# 探活:wget(temurin alpine 自带,无 curl);start-period 给足 Spring 冷启动
HEALTHCHECK --interval=30s --timeout=3s --start-period=40s --retries=3 \
  CMD wget -q -O /dev/null http://127.0.0.1:8080/actuator/health || exit 1

USER app

# 生产 JVM 参数硬编码(不经 JAVA_OPTS——机器规格固定,不给人运行时改的口子)。
# 固定堆参考:4C4G 服务器/1g 容器 → 堆 512m + 非堆 ~400m,留余量防 OOM Killed。
ENTRYPOINT ["java", "-server", "-Xss256k", "-Xms512m", "-Xmx512m", \
            "-XX:MetaspaceSize=128m", "-XX:MaxMetaspaceSize=256m", \
            "-Djava.net.preferIPv4Stack=true", "-XX:+DisableExplicitGC", \
            "-XX:+HeapDumpOnOutOfMemoryError", "-XX:HeapDumpPath=/tmp/dumps/heap.hprof", \
            "-Xlog:gc*:file=/tmp/dumps/gc.log:time,tags", \
            "-Djava.security.egd=file:/dev/./urandom", \
            "-jar", "app.jar"]
```

## 一、Java dev 变体（`Dockerfile.dev.arm64`，与生产的全部差异）

```dockerfile
# 与生产的差异逐条:
# ① 基础镜像:arm64 变体(镜像源的 arm64 tag 基础镜像多为 ubuntu 系)——建用户必须换 shadow 语法
FROM swr.cn-north-4.myhuaweicloud.com/ddn-k8s/docker.io/library/eclipse-temurin:17-jre-linuxarm64
#    ^ ubuntu 系:groupadd/useradd 而非 addgroup -S/adduser -S(BusyBox 语法在 ubuntu 直接报错)
RUN groupadd -r -g 1001 app \
    && useradd -r -u 1001 -g app -d /app -s /usr/sbin/nologin app \
    && mkdir -p /var/log/nexusops/my-service /tmp/dumps /app /app/uploads \
    && chown -R app:app /var/log/nexusops/my-service /tmp/dumps /app
# ② JVM 参数走 ENV JAVA_OPTS(本机配额不一,compose/.env 可整段覆盖;脚本保证非空——空串会冲掉这里的默认)
ENV JAVA_OPTS="-server -Xss256k \
-Xms512m -Xmx512m \
-XX:MetaspaceSize=128m -XX:MaxMetaspaceSize=256m \
-Djava.net.preferIPv4Stack=true -XX:+DisableExplicitGC \
-XX:+HeapDumpOnOutOfMemoryError -XX:HeapDumpPath=/tmp/dumps/heap.hprof \
-Xlog:gc*:file=/tmp/dumps/gc.log:time,tags \
-Djava.security.egd=file:/dev/./urandom"
# ③ 本机覆盖率:挂 JaCoCo agent(生产镜像不带)。替换不是叠加——同 JVM 禁两个 agent,
#    挂它就改写本 ENTRYPOINT;不需要覆盖率时删掉 -javaagent 段即可
# ④ ENTRYPOINT:sh -c 展开 JAVA_OPTS + exec 成 PID 1(收 SIGTERM 优雅停机)
ENTRYPOINT ["sh", "-c", "exec java -javaagent:/opt/jacoco/jacocoagent.jar=destfile=/var/log/nexusops/my-service/jacoco.exec,append=false,output=tcpserver,address=*,port=6300,dumponexit=true $JAVA_OPTS -jar app.jar"]
# agent jar 的进来方式二选一:COPY vendor 到镜像 / 构建期 ARG 版本 + ADD 远程 maven central URL 后 chmod 444
```

dev.amd64 与 dev.arm64 仅 FROM 一行不同（官方多架构 tag），其余逐字一致。

## 二、React 多阶段 Dockerfile（镜像内构建，任何机器可 build）

```dockerfile
# ============================= 第一阶段:pnpm 编译 React =============================
FROM swr.cn-north-4.myhuaweicloud.com/ddn-k8s/docker.io/node:20-alpine3.20 AS builder
WORKDIR /app
# 先只拷清单装依赖——源码改动不击穿 install 层缓存
COPY package.json pnpm-lock.yaml ./
RUN npm config set registry https://registry.npmmirror.com \
    && npm install -g pnpm@9 \
    && pnpm install --frozen-lockfile
COPY . .
RUN pnpm run build

# ============================= 第二阶段:nginx 托管静态资源 =============================
FROM swr.cn-north-4.myhuaweicloud.com/ddn-k8s/docker.io/nginx:stable-alpine3.23
COPY nginx.conf /etc/nginx/nginx.conf
COPY --from=builder /app/dist /usr/share/nginx/html/myapp   # 子路径部署:与前端构建 base 路径匹配
EXPOSE 80
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD wget -q -O /dev/null http://127.0.0.1/ || exit 1
CMD ["nginx", "-g", "daemon off;"]   # 前台跑,daemon off 必须
```

## 三、React 宿主构建变体（dist 在宿主产出，镜像只 COPY）

```dockerfile
# dist 由部署脚本在宿主 pnpm build 产出(缺产物直接报错,不在镜像内 build)。
# NGINX_IMAGE 由部署脚本按宿主架构注入(arm64 → *-linuxarm64 变体 tag;amd64 → 默认 tag)
ARG NGINX_IMAGE=swr.cn-north-4.myhuaweicloud.com/ddn-k8s/docker.io/nginx:stable-alpine3.23
FROM ${NGINX_IMAGE}
COPY nginx.conf /etc/nginx/nginx.conf
COPY dist /usr/share/nginx/html
EXPOSE 80
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD wget -q -O /dev/null http://127.0.0.1/ || exit 1
CMD ["nginx", "-g", "daemon off;"]
```

## 四、nginx.conf 全文模板（SPA + /api 剥前缀反代）

```nginx
user root;                    # 容器内托管静态资源,root 简化卷权限(不承载写场景)
worker_processes 1;
events { worker_connections 1024; }
http {
    underscores_in_headers on;          # 网关注入的下划线可信头默认会被丢,必须显式开
    client_max_body_size 20m;           # 与后端上传上限对齐并留余量(nginx 默认 1m,上传直接 413)
    sendfile on;
    keepalive_timeout 65;
    gzip on;
    gzip_vary on;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml;

    server {
        listen 80 default_server;
        server_name _;
        root /usr/share/nginx/html;
        index index.html;

        # Docker 内嵌 DNS;proxy_pass 用变量延迟解析 upstream——后端容器没起时 nginx 也能启动
        # (写死 upstream 名,启动时解析失败直接退出)
        resolver 127.0.0.11 ipv6=off valid=30s;

        # 业务 API:变量 upstream + 显式 rewrite 剥 /api 前缀。
        # 坑:proxy_pass 用变量时 nginx 不自动剥 location 前缀,必须 rewrite;
        # 若不用变量(写死 upstream)则改用「proxy_pass http://svc:8080/;」尾 / 剥前缀,二选一勿混用
        location /api/ {
            set $backend "my-service:8080";
            rewrite ^/api/(.*)$ /$1 break;
            proxy_pass http://$backend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            proxy_http_version 1.1;
            proxy_read_timeout 300s;     # 长轮询/报告类接口防过早断开
            proxy_send_timeout 300s;
        }

        # SPA:未命中静态文件回 index.html(React Router);漏了刷新非根路由 404
        location / {
            try_files $uri $uri/ /index.html;
        }
    }
}
```

反代宿主服务（不经 Docker 网络）时：`set $backend "host.docker.internal:8080"`，且 **Linux 上 docker run 必须加 `--add-host=host.docker.internal:host-gateway`**（macOS Docker Desktop 原生解析，Linux 默认不解析——远程部署机必查）。

## 五、.dockerignore 模板（与构建产物模式配套）

```gitignore
# Java 版(镜像只 COPY target/app.jar,其余全排除加速上下文;注意保留 app.jar 本体)
**/src
**/target/classes
**/target/generated-sources
**/target/maven-status
**/.git
*.md
docs/
deploy/
```

```gitignore
# 前端版(多阶段:dist 由 builder 产出,不进上下文;宿主构建变体须删掉 dist/ 这行保留产物)
node_modules
src
tests
test-results
coverage
.claude
```

## 红线

- **禁** FROM `:latest`（版本漂移不可复现）；**禁** `@sha256:` digest 锁定（代理源淘汰旧 digest 直接构建失败）。
- **禁** ENTRYPOINT shell 形式或 `sh -c` 缺 `exec`——SIGTERM 收不到，优雅停机全失效。
- **禁** 建用户语法与基础镜像家族错配（alpine `addgroup -S` / ubuntu `groupadd -r`，抄错构建直接失败）。
- **禁** 挂载点不预建 chown——命名卷首挂 root 属主，app 写不进，应用层报错极难归因。
- **禁** 同一 JVM 挂两个 agent（ENTRYPOINT 是替换不是叠加）。
- **禁** 生产镜像 JVM 参数走可覆盖的 `ENV JAVA_OPTS`（生产固定规格，参数硬编码）。
- **禁** .dockerignore 排掉构建产物本身（`target/app.jar` / `dist/`）——构建直接失败。
- **禁** nginx 反代「变量 upstream」与「proxy_pass 尾 `/`」两种剥前缀方式混用——前缀剥两次或不剥，404。
- **禁** Linux 部署反代宿主服务不加 `--add-host=host.docker.internal:host-gateway`。
