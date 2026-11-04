# Java Dockerfile 全文模板（生产 amd64 + dev arm64/amd64 + .dockerignore）

> 触发条件：项目没有等价 Dockerfile（Grep `Dockerfile*` 无命中）时按本模板自建。镜像名/端口/模块路径按项目改；镜像源与版本 tag 见 [`../docker-images.md`](../docker-images.md)。
> 编写规范与红线见 [`dockerfile.md`](dockerfile.md)，本文件只给可抄全文，不复述规范。

## 〇、Java 生产 Dockerfile（单阶段，宿主构建产物只 COPY）

```dockerfile
# ============================================================================
# 生产镜像。构建前提:宿主 mvn package 产出 <module>-web/target/app.jar,
# 本文件只 COPY 不在镜像内编译。构建由 deploy 脚本统一驱动(build-args 传版本元数据)。
# 与 dev 变体差异:无 JaCoCo agent / JVM 参数硬编码不可覆盖 / 基础镜像默认 amd64。
# ⚠️ 禁加 `# syntax=` 指令(去 Docker Hub 拉 BuildKit frontend,国内网络超时卡死构建)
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

多文件变体适用于**机型固定**的场景（本机 dev + 固定 amd64 生产机，各写各的）；**跨架构交付**（arm64 机给 amd64 服务器出包、或同一镜像发双架构）用单文件 ARG 注入形态，二选一：

```dockerfile
# 基础镜像 ARG 注入(默认 amd64 全称;目标架构由构建方覆盖)
ARG RUNTIME_IMAGE=swr.cn-north-4.myhuaweicloud.com/ddn-k8s/docker.io/library/eclipse-temurin:17-jre-alpine
FROM ${RUNTIME_IMAGE}
```

注入方式二选一：compose `build.args: {RUNTIME_IMAGE: ${RUNTIME_IMAGE:?...}}`（部署脚本 `uname -m` 解析后注入，守卫语义见 `../docker-images.md` 三·3）；或 `docker buildx build --platform linux/amd64 --build-arg RUNTIME_IMAGE=<amd64 全称>`（多平台 `--push`，见 `devops:deploy` 的 deploy-script-templates）。注意 ARG 值换架构后基础镜像家族可能变（arm64 变体多为 ubuntu 系）——建用户语法跟家族走（见一）。

## 二、.dockerignore 模板（与宿主构建模式配套）

```gitignore
# 镜像只 COPY target/app.jar,其余全排除加速上下文;注意保留 app.jar 本体
**/src
**/target/classes
**/target/generated-sources
**/target/maven-status
**/.git
*.md
docs/
deploy/
```

## 三、自建后验证

- [ ] 模板按项目改完后实际 `docker build` 一次验证可构建（含 .dockerignore 未排掉产物），再交付。
