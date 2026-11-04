# docker compose 全文模板（infra 中间件 + app 业务双文件）

> 触发条件：项目没有等价 compose（Grep `*compose*.yml` 无命中）时按本模板自建。项目名/服务名/端口按项目改；镜像版本与源见 [`../docker-images.md`](../docker-images.md)。
> 编排规范与红线见 [`compose.md`](compose.md)，本文件只给可抄全文，不复述规范。
> 同族同构：两文件共用同一个 project name（= 网络名）；所有 service 带 healthcheck 与 mem_limit/memswap_limit 成对相等。
> 架构敏感镜像行（中间件 `*_IMAGE`）用 `${VAR:?}` 守卫——值由部署入口脚本 `uname -m` 解析注入，直连 compose 拒启并指路（`docker-images.md` 三·3）；项目暂无入口脚本时才临时改 `${VAR:-国内源带后缀全称}` 过渡。

## 〇、infra 层模板（低频：中间件，建网络）

```yaml
name: myproject

services:
  postgres:
    # 架构敏感:由部署脚本按 uname -m 注入(arm64 → -linuxarm64 后缀);:? 守卫拦下直连 compose 拉错架构(docker-images.md 三·3)
    image: ${POSTGRES_IMAGE:?架构敏感镜像变量未由部署脚本注入(自动补 -linuxarm64 后缀)——直接 docker compose up 禁止,请走 ./deploy/scripts/deploy.sh up}
    container_name: myproject-postgres        # 固定容器名:脚本 inspect/logs/精确删的前提
    restart: unless-stopped
    networks:
      myproject:
        aliases: [postgres]                   # 服务发现别名:容器互访用 postgres,禁 localhost
    environment:
      POSTGRES_USER: postgres                 # 本地固定账号;生产用凭据注入,禁原样上生产
      POSTGRES_PASSWORD: postgres
      POSTGRES_DB: myproject_main
    volumes:
      - pgdata:/var/lib/postgresql/data       # 命名卷持久化
      - ../sql/init-db.sql:/docker-entrypoint-initdb.d/init.sql:ro
      # init SQL 仅首启空卷执行,重启不执行;只放建库,schema 演进走应用迁移(Flyway)
    ports:
      - "5432:5432"
    mem_limit: ${POSTGRES_MEM_LIMIT:-2g}
    memswap_limit: ${POSTGRES_MEMSWAP_LIMIT:-2g}   # 必须与 mem_limit 相等 = 禁 swap(超限 OOM 现象明确,好排查)
    cpus: ${POSTGRES_CPUS:-2.0}
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres -d myproject_main"]
      interval: 10s
      timeout: 3s
      retries: 5
      start_period: 20s

  redis:
    # 架构后缀规则同 postgres(:? 守卫,由部署脚本注入)
    image: ${REDIS_IMAGE:?架构敏感镜像变量未由部署脚本注入(自动补 -linuxarm64 后缀)——直接 docker compose up 禁止,请走 ./deploy/scripts/deploy.sh up}
    container_name: myproject-redis
    restart: unless-stopped
    networks:
      myproject:
        aliases: [redis]
    command:                                  # AOF:容器重建后尽量保留缓存数据
      - redis-server
      - --appendonly
      - "yes"
      - --maxmemory
      - ${REDIS_MAXMEMORY:-384mb}             # 必须小于 mem_limit(redis 自身开销之外留余量)
      - --maxmemory-policy
      - allkeys-lru
    volumes:
      - redisdata:/data
    ports:
      - "6379:6379"
    mem_limit: ${REDIS_MEM_LIMIT:-512m}
    memswap_limit: ${REDIS_MEMSWAP_LIMIT:-512m}
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 3s
      retries: 5

  # MQ 类服务三件套:user root / bash /dev/tcp 探活 / 配置挂稳定路径
  mq-namesrv:
    # 架构后缀规则同 postgres(:? 守卫,由部署脚本注入)
    image: ${MQ_IMAGE:?架构敏感镜像变量未由部署脚本注入(自动补 -linuxarm64 后缀)——直接 docker compose up 禁止,请走 ./deploy/scripts/deploy.sh up}
    container_name: myproject-mq-namesrv
    restart: unless-stopped
    networks:
      myproject:
        aliases: [namesrv]
    ports: ["9876:9876"]
    mem_limit: 256m
    memswap_limit: 256m
    healthcheck:
      # 该镜像基于 ubuntu:有 bash 无 nc/curl,且 /bin/sh 是 dash 不支持 /dev/tcp——必须显式 bash -c
      test: ["CMD-SHELL", "bash -c 'exec 3<>/dev/tcp/127.0.0.1/9876 && exec 3>&-'"]
      interval: 10s
      timeout: 3s
      retries: 5

  mq-broker:
    image: ${MQ_IMAGE:?架构敏感镜像变量未由部署脚本注入(自动补 -linuxarm64 后缀)——直接 docker compose up 禁止,请走 ./deploy/scripts/deploy.sh up}
    container_name: myproject-mq-broker
    # 官方镜像默认以非 root 用户 rocketmq 跑,而 Docker 命名卷首挂归 root——写 store/日志全失败
    # → crash-loop。必须显式 user: root(postgres/redis 镜像自 chown 不用提权,只对确认需要的提权)
    user: root
    restart: unless-stopped
    networks:
      myproject:
        aliases: [broker]
    command: sh mqbroker -n namesrv:9876 -c /home/rocketmq/conf/broker.conf
    depends_on:
      mq-namesrv:
        condition: service_healthy            # 同 compose 内依赖:等 healthy 不等 started
    volumes:
      - ../config/mq/broker.conf:/home/rocketmq/conf/broker.conf:ro   # 版本无关稳定路径,升级镜像不改挂载点
      - rmq_store:/home/rocketmq/store
    mem_limit: 1.5g                            # broker+proxy 同进程 JVM 吃内存,低于 768m 易 OOM
    memswap_limit: 1.5g
    healthcheck:
      test: ["CMD-SHELL", "bash -c 'exec 3<>/dev/tcp/127.0.0.1/10911 && exec 3>&-'"]
      interval: 10s
      timeout: 3s
      retries: 5
      start_period: 30s

networks:
  myproject:
    name: myproject        # infra 层是网络的创建者;app 层 external 引用同名
    driver: bridge

volumes:
  pgdata:
  redisdata:
  rmq_store:
```

## 一、app 层模板（高频重建：业务服务；网络 external 引用）

```yaml
name: myproject

services:
  my-service:
    image: my-service:latest                 # 本地构建镜像不进 registry
    pull_policy: never                       # 防 compose 误去 remote 拉 latest
    # 若走 compose build(而非脚本 docker build),架构敏感基础镜像同样经 build.args + :? 守卫注入:
    # build:
    #   context: ../../my-service-repo
    #   args:
    #     RUNTIME_IMAGE: ${RUNTIME_IMAGE:?架构敏感镜像变量未由部署脚本注入——请走 ./deploy/scripts/deploy.sh up}
    container_name: myproject-my-service
    restart: unless-stopped
    networks:
      myproject:
        aliases: [my-service]
    env_file:
      - ../../my-service-repo/.env           # 凭据跟子仓走,compose 不存密钥;路径基于本文件所在目录
    environment:                             # environment 优先级高于 env_file:本地指向有意压掉 .env 里的远程配置
      DB_HOST: postgres                      # 容器互访用服务名,禁 localhost
      DB_PORT: "5432"
      DB_NAME: myproject_main
      REDIS_HOST: redis
      REDIS_PORT: "6379"
      SPRING_PROFILES_ACTIVE: dev            # 需要切 profile 时显式注入,不依赖镜像内默认
    ports:
      - "8080:8080"
    volumes:
      - service_logs:/var/log/nexusops/my-service   # 日志卷(路径与 Dockerfile/logback 约定一致)
    mem_limit: ${SERVICE_MEM_LIMIT:-1g}
    memswap_limit: ${SERVICE_MEMSWAP_LIMIT:-1g}
    cpus: ${SERVICE_CPUS:-2.0}
    healthcheck:
      test: ["CMD-SHELL", "wget -q -O /dev/null http://127.0.0.1:8080/actuator/health || exit 1"]
      interval: 10s
      timeout: 3s
      start_period: 40s                      # Spring 冷启动给足;太短会被判死反复重启
      retries: 5

  my-web:                                    # 同 compose 内的服务依赖:condition: service_healthy
    image: my-web:latest
    pull_policy: never
    container_name: myproject-my-web
    restart: unless-stopped
    networks: [myproject]
    depends_on:
      my-service:
        condition: service_healthy
    ports:
      - "80:80"
    mem_limit: 256m
    memswap_limit: 256m
    healthcheck:
      test: ["CMD-SHELL", "wget -q -O /dev/null http://127.0.0.1/ || exit 1"]
      interval: 10s
      timeout: 3s
      retries: 6

# app 层不 depends_on 中间件(不同 compose 项目互不可见):
# 就绪顺序由部署脚本健康门控保证——先 up infra 等 healthy,再 up app(见 devops:deploy)
networks:
  myproject:
    external: true
    name: myproject

volumes:
  service_logs:
```

## 二、敏感项强制模板（按需加进 service 的 environment）

```yaml
    environment:
      APP_JWT_SECRET: ${APP_JWT_SECRET:?必须显式提供 JWT 密钥(>= 32 字节随机;export 或写 .env)}
      # ${VAR:?msg} 缺失直接失败,禁静默弱默认;本地开发可由部署脚本兜底随机生成 + WARN
```
