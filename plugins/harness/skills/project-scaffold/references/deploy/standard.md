# 部署与镜像初始化基线

> harness:project-scaffold 的部署与镜像部件 reference。只定初始化时选什么；Dockerfile 写法细则、compose 编排规范查 `devops:docker`，部署脚本写法与模板读同目录 [deploy-scripts.md](deploy-scripts.md) 与 [deploy-script-templates.md](deploy-script-templates.md)。

## 一、镜像选型基线

| 用途 | 镜像 | 说明 |
| --- | --- | --- |
| 后端运行时 | `eclipse-temurin:25-jre` | JRE 够用（jar 宿主已构建）；国内经华为云 SWR `swr.cn-north-4.myhuaweicloud.com/ddn-k8s/docker.io/` 前缀拉，架构 tag 按宿主（arm64 后缀），经 compose `.env` 的 `RUNTIME_IMAGE` 可覆盖 |
| PostgreSQL | `postgres:18-alpine` | 同上国内源；数据 named volume 持久化 |
| 前端静态 | `nginx:<stable>-alpine`（按需） | 前端进镜像方式与 nginx.conf 惯例查 `devops:docker` 的 nginx 节 |

- 版本 pin 用 tag，禁 digest，升级走换 tag。

## 二、构建模式（后端）

- 宿主构建只 COPY：宿主机 `mvn package` 产 jar，Dockerfile 只 `COPY target/app.jar`，不在镜像内编译（宿主有 Maven/.m2 缓存，构建秒级；镜像内 Maven 拉依赖慢且重）。
- 部署脚本收口：`deploy/scripts/backend-build.sh`（宿主构建）→ compose up。

## 三、运行时安全基线（Dockerfile 六条）

1. 非 root：`useradd --system --uid 1001 appuser` + `USER appuser`。
2. exec 形式 ENTRYPOINT：java 是 1 号进程，直收 SIGTERM 优雅停机。
3. HEALTHCHECK：`curl -sf http://localhost:$SERVER_PORT/api/health`（apt 换阿里云源装 curl）。
4. 挂载点预建并 chown（named volume 首挂继承属主，非 root 才可写）。
5. `EXPOSE 8080`（SERVER_PORT 走 ENV 可覆盖）。
6. JaCoCo 覆盖率采集（按需）：agent 件 `jacoco/` 为仓库静态资产，ENTRYPOINT 挂 `-javaagent:...output=tcpserver`（用法查 `jacoco:jacoco`）。

## 四、compose 骨架要点

- 两个服务起步：`db`（PG 18 + named volume + healthcheck）+ `app`（后端镜像，depends_on db healthy）。
- `.env` 参数化：SERVER_PORT / RUNTIME_IMAGE / POSTGRES_IMAGE / DB 口令，端口冲突、换架构机器都改 .env 不改 yml。
- `.env.example` 进 git（占位值），`.env` 不进 git。

## 对账扫描面

- 读 `Dockerfile`、`docker-compose.yml`、`.env.example`。

## 冒烟验证

`docker compose up -d` 后 health 接口 200。

## 专属红线

- 镜像 tag 全 pin，禁 digest；升级走换 tag。
- 宿主构建只 COPY，镜像内不编译。
- 非 root + exec ENTRYPOINT + HEALTHCHECK + 挂载点 chown 四条齐。

## Checklist

- [ ] 镜像 tag 全 pin（temurin 25-jre / postgres 18-alpine），.env 可覆盖。
- [ ] 宿主构建只 COPY，镜像内无 Maven。
- [ ] 非 root + exec ENTRYPOINT + HEALTHCHECK + 挂载点 chown 四条齐。
- [ ] compose db/app 两服务 + healthcheck + .env.example 进 git。
- [ ] `docker compose up -d` 后 health 接口 200。
