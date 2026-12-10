# 迁移：镜像与部署

基线见 [standards/images.md](../standards/images.md)。版本漂移按目标迁移，每项迁移单独提交，不与业务改动混在一起。

- 运行镜像：`eclipse-temurin:25-jre(-alpine)`、`node:24-alpine`。
- 数据库与中间件镜像：`postgres:18-alpine`、`mysql:8.4`、`redis:8-alpine`。
- 一处不能漏，四处一起改（只改一处会拉出混搭版本）：
  - Dockerfile 的 `FROM` / `ARG *_IMAGE` 默认值。
  - compose 的 `image:`。
  - `.env.example` 与部署脚本的镜像默认值。
- 架构后缀纪律：
  - 国内单架构源 arm64 用 `<tag>-linuxarm64`。
  - 架构敏感 `*_IMAGE` 由部署脚本 `uname -m` 解析后注入，`.env` 禁配架构敏感镜像行（见 `devops:docker` 三）。
- 冒烟：`docker compose up -d` → health 200。
- `docker image inspect <image> --format '{{.Architecture}}'` 核对架构。
