---
name: docker-file
description: Dockerfile 编写规范 + 前端部署（提炼自 nexusops devops 三服务与 ledger 实践）：两种构建产物模式（宿主构建镜像只 COPY vs 多阶段镜像内构建 + .dockerignore 保留产物瘦身）、非 root 固定 UID 1001（alpine addgroup -S vs ubuntu groupadd -r 语法坑）、挂载点预建 chown（命名卷首挂 root 属主坑）、TZ/EXPOSE/HEALTHCHECK wget 探活、ENTRYPOINT exec 收 SIGTERM（生产硬编码 JVM 参数 vs dev ENV JAVA_OPTS 可覆盖、禁同 JVM 双 agent）、OCI LABEL 版本元数据、前端 React 两种进镜像模式 + nginx.conf 规范（SPA try_files、/api 剥前缀反代、resolver 127.0.0.11 延迟解析、underscores_in_headers、host.docker.internal Linux 需 host-gateway）。当用户要「写 Dockerfile、打镜像、镜像太大、容器收不到 stop 信号、优雅停机失效、容器时区不对、容器内写文件权限拒绝、挂载卷写不了、前端怎么部署、SPA 刷新 404、反代 502、nginx 怎么配」，或 review Dockerfile/nginx 配置时使用。不要用于：React 组件与前端业务编码（查 react:react-coding-method）、compose 服务编排（查 devops:docker-compose）、构建部署脚本流程（查 devops:deploy-script）、选基础镜像与镜像源（查 devops:docker-images）、K8s 编排与生产 CI/CD 流水线。
user-invocable: false
---

# docker-file —— Dockerfile 编写规范 + 前端部署

> 范围：单镜像 Dockerfile 与前端 nginx 配置。选镜像见 `devops:docker-images`，服务编排见 `devops:docker-compose`，部署流程见 `devops:deploy-script`。
> 基础镜像与镜像源按项目现状沿用（Grep 现有 FROM 行），完整可抄模板见 [`references/docker-file-templates.md`](references/docker-file-templates.md)（Java 生产/dev 双变体 + React 两种模式 + nginx.conf 全文 + .dockerignore）。

## 一、构建产物模式（先选模式再写 Dockerfile）

| 模式 | 做法 | 适用 | 取舍 |
| --- | --- | --- | --- |
| 宿主构建 + 镜像只 COPY | 宿主 `mvn package`/`pnpm build` 产出 app.jar/dist，Dockerfile 只 `COPY` 产物 | Java 生产（构建快、上下文小、镜像层薄）；前端宿主构建变体 | 依赖宿主工具链版本一致；CI 里由流水线统一构建 |
| 多阶段镜像内构建 | `FROM node AS builder` 镜像内 `pnpm build`，第二阶段只 COPY dist | React 前端（任何机器能 build，不依赖宿主 Node） | builder 层构建慢（amd64 QEMU 仿真下 npm install 更慢），但产物层干净 |

配套红线：**`.dockerignore` 与模式配套**——只保留构建产物，其余全排除加速上下文传输：Java 版排除 `**/src`、`**/target/classes` 等 target 子目录但**保留 `target/app.jar`**；前端版排除 `node_modules`、`src`、`tests`、`coverage` 但**保留 `dist/`**（漏保留产物 → build 直接失败）。

## 二、Java 镜像规范

- **非 root 固定 UID/GID 1001**：建 `app` 用户 + 末尾 `USER app`。UID 固定（不 userid 随机）是为了挂载卷属主可预期。**基础镜像决定语法**：alpine 用 `addgroup -S -g 1001 app && adduser -S -u 1001 -G app app`；ubuntu 系（dev 版 temurin 17-jre）用 `groupadd -r -g 1001 app && useradd -r -u 1001 -g app -d /app -s /usr/sbin/nologin app`——**照抄错语法构建直接失败**。
- **挂载点必须 Dockerfile 预建 + chown**：`RUN mkdir -p /var/log/nexusops /tmp/dumps /app/uploads && chown -R app:app ...`。不预建的后果：容器以 app 跑、命名卷首挂到不存在目录时 Docker 以 **root** 建空目录 → app 无写权限 → 上传/日志静默失败（返错码才暴露，极难排查）。
- **时区**：`ENV TZ=Asia/Shanghai` + `RUN ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone`。日志时间戳与 DB 时区对齐全靠它，漏配日志时间差 8 小时。
- **EXPOSE + HEALTHCHECK**：`HEALTHCHECK --interval=30s --timeout=3s --start-period=40s --retries=3 CMD wget -q -O /dev/null http://127.0.0.1:8080/actuator/health || exit 1`。`--start-period` 给足冷启动（Spring 大堆 40s 起，加 agent 的更长）；用 wget 不用 curl（temurin alpine 自带 wget 无 curl）。
- **ENTRYPOINT 与 SIGTERM**：需要变量展开时 `ENTRYPOINT ["sh", "-c", "exec java ... $JAVA_OPTS -jar app.jar"]`——**exec 让 java 取代 sh 成为 PID 1**，`docker stop` 的 SIGTERM 才能触发 Spring 优雅停机；缺 exec 等 10s 后被 SIGKILL 硬杀（lint D02 红线）。不需要展开时直接 `ENTRYPOINT ["java", "-jar", "app.jar"]`。
- **JVM 参数两档**：生产版**硬编码固定堆**进 ENTRYPOINT（机器规格固定，参数不给人运行时改的口子）；dev 版用 `ENV JAVA_OPTS="..."` + ENTRYPOINT 展开 `$JAVA_OPTS`（本机配额不一，可整段覆盖）。配套约束见 `devops:docker-compose` 二（容器 limit 须明显大于 -Xmx）。**同一 JVM 禁挂两个 agent**（ENTRYPOINT 是替换不是叠加，挂 JaCoCo agent 时直接改写该 ENTRYPOINT 行，不是追加第二个 -javaagent）。
- **OCI LABEL**：`ARG VERSION/VCS_REF/BUILD_DATE` 注入 `org.opencontainers.image.{version,revision,created,base.name}`，构建脚本传 build-arg（`git 短 commit` / `date -u +%Y-%m-%dT%H:%M:%SZ`），线上容器可溯源。
- **多模块 jar 路径**：`COPY <module>-web/target/app.jar app.jar`（Maven finalName=app）；`.dockerignore` 保留该产物（见一）。

## 三、前端镜像与 nginx

- **进镜像两种模式**（与一对应）：多阶段 = builder 阶段 `npm config set registry <npmmirror> && npm i -g pnpm@9 && pnpm install --frozen-lockfile && pnpm run build`，第二阶段 `COPY --from=builder /app/dist /usr/share/nginx/html/<子路径>`；宿主构建变体 = dist 直接 COPY，**nginx 基础镜像经 `ARG NGINX_IMAGE` 注入**（部署脚本按架构传 arm64 变体 tag）。
- **子路径部署**：dist 拷到 `/usr/share/nginx/html/<项目名>/` 时，前端构建的 base 路径要与之匹配，API 前缀约定走 `/api`。
- **nginx.conf 六条惯例**（全文模板见 reference）：
  1. **SPA 路由**：`location / { try_files $uri $uri/ /index.html; }`——漏了就是刷新非根路由 404。
  2. **/api 剥前缀反代**：`proxy_pass http://upstream/;`（末尾带 `/` 剥 location 前缀）；若用变量 upstream（`set $backend "svc:8080"; proxy_pass http://$backend;`）nginx 不自动剥前缀，须显式 `rewrite ^/api/(.*)$ /$1 break;`——两者混用是反代 404 的头号来源。
  3. **`resolver 127.0.0.11`**（Docker 内嵌 DNS）+ 变量 upstream 延迟解析——后端容器没起时 nginx 也能启动（写死 upstream 名会在启动时解析失败直接退出）。
  4. **`underscores_in_headers on`**——网关注入的下划线命名可信头默认会被 nginx 丢掉。
  5. **`client_max_body_size`** 与后端上传上限对齐并留余量（nginx 默认 1m，上传直接 413）。
  6. **gzip**（text/css/json/js/xml）+ `proxy_read_timeout` 长轮询/报告类接口调大。
- **host.docker.internal 坑（Linux）**：容器内反代宿主服务用 `host.docker.internal`，macOS Docker Desktop 原生解析，**Linux 默认不解析**——`docker run` 必须加 `--add-host=host.docker.internal:host-gateway`（模板注释里标红，远程部署机是 Linux 时必查）。

## 四、坑速查（与 lint 对应）

- `FROM xxx:latest` → 禁（lint D01，见 `devops:docker-images` 四）。
- ENTRYPOINT shell 形式 / `sh -c` 缺 exec → SIGTERM 收不到（lint D02）。
- 无 HEALTHCHECK / 无 USER → lint D04/D05 提醒；「不配」的合法场景见规则文件头注释。
- 构建期报 `addgroup: unknown option -S` 或 `unknown group app` → 基础镜像 alpine/ubuntu 语法用反了（见二第一条）。
- 挂载目录写不进 / 上传失败 → 挂载点没预建 chown（见二第二条），不是应用 bug。

## 验证清单

- [ ] 构建产物模式二选一明确，.dockerignore 与之配套（产物保留、源码排除）
- [ ] 非 root UID 1001，建用户语法与基础镜像家族（alpine/ubuntu）匹配
- [ ] 所有挂载点 Dockerfile 预建 + chown
- [ ] TZ 设置、HEALTHCHECK（start-period 给足冷启动）、EXPOSE 齐全
- [ ] ENTRYPOINT 需要 sh -c 时命令前有 exec；生产 JVM 参数硬编码、dev 走 JAVA_OPTS
- [ ] JVM agent 只挂一个，改写 ENTRYPOINT 而非追加
- [ ] OCI LABEL 版本元数据齐全，构建脚本传 build-arg
- [ ] 前端：SPA try_files、剥前缀方式（尾 `/` 或 rewrite 二选一不混用）、resolver 127.0.0.11、underscores_in_headers、client_max_body_size、Linux host-gateway 六项核对
