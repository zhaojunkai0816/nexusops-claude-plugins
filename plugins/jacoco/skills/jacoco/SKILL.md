---
name: jacoco
description: "JaCoCo 覆盖率采集与 Maven 报告/门禁。当用户要跑 Java 覆盖率、挂 javaagent、 jar/Docker 采集 .exec、单元/运行时测试覆盖、jacoco:check、ratchet、target/site/jacoco 时使用。"
user-invocable: false
---

# jacoco — 覆盖率采集与 Maven 报告

## 选档

| 场景 | 档位 |
| --- | --- |
| 只跑单元测试 | 档 1 |
| 服务已启动，打接口 / UI / 脚本流量 | 档 2 |
| `java -jar` 长驻进程 | 档 3 |
| 容器内 JVM | 档 4 |
| 不确定 | 默认档 1 |

## 硬约束（四档共通）

1. `.exec` 与 `classfiles` 必须来自同一次构建，即同一 commit 的同一次 `mvn package` 产物。失配类不是缺口，勿补测。
2. 单元测试产物与长驻进程 dump 产物分属不同 label，勿混用。
3. 长驻进程的 agent 不随父 pom `prepare-agent` 自动出现。必须显式 `-javaagent`，jar 与 Docker ENTRYPOINT 都一样。
4. 控制口（`output=tcpserver` 的 port）只在内网 / 本机可达。禁对公网裸奔。
5. `classfiles` 用业务模块 `target/classes`，勿用 `test-classes` 冒充生产类。

Agent 常用键：`destfile`、`output`（取值 `file`、`tcpserver`、`none`）、`address`、`port`、`includes` / `excludes`（ant 风格包名）。官方参数见 JaCoCo 文档。

## 外部依赖（档 2 / 3 / 4）

插件内置的只有分析端 CLI，不含 agent runtime jar 与 dump 工具。

- agent runtime jar 取 `org.jacoco.agent:0.8.12`。
- 解出 `org.jacoco.agent-0.8.12-runtime.jar` 供 `-javaagent` 挂。
- 版本与内置 CLI 解析端同 0.8.x 系列，`.exec` 格式向下兼容，建议同版本。

```bash
mvn dependency:get -Dartifact=org.jacoco:org.jacoco.agent:0.8.12
```

- dump 工具仅在 `tcpserver` 模式需要。`output=file` 靠进程正常退出落盘，可不用。
- 取官方 `org.jacoco.cli` nodeps 包后执行 dump。

```bash
mvn dependency:get -Dartifact=org.jacoco:org.jacoco.cli:0.8.12:nodeps
java -jar org.jacoco.cli-0.8.12-nodeps.jar dump --address <host> --port <port> --destfile <out.exec>
```

## 档 1 — 单元测试（Maven Surefire）

跑 `mvn test` 插桩，产出模块 `target/jacoco.exec` 或约定路径。报告在 `target/site/jacoco/`，内含 HTML `index.html` 与 CSV `jacoco.csv`。

在父 POM 或共享 BOM 父工程配置 `jacoco-maven-plugin`：`prepare-agent` 绑定 test，加 `report`。子模块继承即可。

需要统一 `.exec` 时，用插件 `merge` 或项目已有的 merge 模块合成一份。`classfiles` 见硬约束 5。

## 档 2 — 运行时测试（打正在跑的 JVM）

被测服务已启动并挂 agent。用接口 / UI / 脚本打流量后 dump 得到 `.exec`。

顺序：构建 classfiles → 带 agent 启动进程 → 打流量 → dump `.exec` → 停进程（可选）。

- Agent 建议 `output=tcpserver`，测完用官方 `jacococli dump` 拉到文件。
- `output=file` 加 `destfile=…` 在进程正常退出时落盘。`kill -9` 可能丢数据。
- `includes` 收窄到业务包，减小噪声与体积。
- dump 时刻在一轮运行时套件结束后。中途 dump 只反映到当前为止的探针。
- `classfiles` 同源见硬约束 1。

dump 拒连按顺序排查：

1. 核 agent 是否真挂上，见硬约束 3。
2. 核控制口 `port` 与容器端口映射。
3. 控制口仅内网 / 本机可达，禁公网。

## 档 3 — jar 直接运行

`java -jar` 长驻进程可采集。

```bash
java \
  -javaagent:<path/to/org.jacoco.agent-runtime.jar>=destfile=<coverage.exec>,output=tcpserver,address=*,port=<port>,includes=<pkg.*> \
  -jar <app.jar>
```

- runtime agent jar 与分析端 JaCoCo 主版本对齐，常见 0.8.x。
- Spring Boot 等 fat jar 的 `classfiles` 用同次构建的 `target/classes` 或解出的 class。
- 勿用机器上的旧 jar，同源见硬约束 1。
- 重启进程会清空内存探针。要对比前后轮次就分别 dump 并换 label。
- `address=*` 仅当监听面可控，即本机或容器网络。生产对外暴露另做网络策略，本 skill 默认内网。
- `output=file` 适合短生命周期 CLI 式进程。服务型进程优先 `tcpserver` 加显式 dump。

## 档 4 — Docker 运行

容器内 JVM 挂 agent，宿主机或同网络侧 dump。

1. 镜像内放入 agent jar，或挂载只读卷。
2. `ENTRYPOINT` / `CMD` 在 `java` 前插入同档 3 的 `-javaagent=…`。
3. `EXPOSE` 或 compose `ports` 映射 agent 控制口，不映射到公网。
4. 从宿主机执行 `jacococli dump --address <host> --port <mapped> --destfile <out.exec>`。
5. 可选：`destfile` 指到挂载卷，依赖优雅停机落盘，弱于 tcpserver。

最小可跑片段：

```dockerfile
FROM eclipse-temurin:21-jre
WORKDIR /app
COPY target/app.jar app.jar
COPY org.jacoco.agent-0.8.12-runtime.jar jacocoagent.jar
EXPOSE 8080 6300
ENTRYPOINT ["java", \
  "-javaagent:/app/jacocoagent.jar=destfile=/tmp/coverage.exec,output=tcpserver,address=*,port=6300", \
  "-jar", "/app/app.jar"]
```

```bash
docker build -t jacoco-demo .
docker run --rm -p 8080:8080 -p 6300:6300 jacoco-demo
java -jar org.jacoco.cli-0.8.12-nodeps.jar dump --address 127.0.0.1 --port 6300 --destfile coverage.exec
```

- 多副本各自 dump，勿假定共享一份内存探针。
- 镜像内的 class 与宿主机拿去分析的 `classfiles` 必须同源构建，见硬约束 1。
- 控制口不要映射到公网。

## Maven HTML 与门禁（ratchet）

原则：新增或修改的服务类，覆盖率不得下降。

避免对全模块设统一硬阈值。零测模块会被「第一个测试仍 <1%」卡死。

做法：记录基线，后续只要求不低于基线。需要时对成熟模块临时跑：

```bash
mvn -f <module>/pom.xml jacoco:check -Djacoco.minimum=<0..1>
```

常驻硬阈值等模块整体有稳定基线后再考虑。

## 收尾

- 本轮档位与 label 写进产物路径或文件名，便于下游区分。
- 需要门禁时保留 ratchet 基线或本次 `jacoco:check` 输出作为证据。

## 相关

- 解析 / suggest / diff：`autotest:autotest-loop-cli`
- 补测闭环：`autotest:autotest-loop`
- 官方 agent 参数：JaCoCo Agent 文档（`output` / `destfile` / `includes`）
