---
name: jacoco
description: >
  JaCoCo 覆盖率采集与 Maven 报告/门禁。当用户要跑 Java 覆盖率、挂 javaagent、
  jar/Docker 采集 .exec、单元/运行时测试覆盖、jacoco:check、ratchet、target/site/jacoco
  时使用。不要用于：分析 .exec 与 CLI 用法（查 autotest:autotest-loop-cli）、补测闭环（查 autotest:autotest-loop）、Python 覆盖率（查 autotest:pytest-unit-test）。
user-invocable: false
---

# jacoco — 覆盖率采集与 Maven 报告

## 这个 skill 解决什么

指导 **如何产出同源 `.exec`（及 Maven HTML）**，以及 ratchet 门禁。  
**不**解析/建议补测（→ **autotest:autotest-loop-cli** / **autotest:autotest-loop**）。  
**不**描述任何具体业务仓或平台 Job 规程。

## 安装本插件

在 Claude Code 中（marketplace 已按团队约定添加后）：

```text
/plugin install jacoco@nexusops-plugins
```

更新：`/plugin marketplace update` 后**重启**会话。  
本插件只管采集（产出 `.exec` 与 Maven HTML），**不含分析端 CLI**——分析/补测的 CLI（`nexusops-autotest-loop-cli`，需 JRE 8+）随 autotest 插件分发并挂 PATH：`/plugin install autotest@nexusops-plugins`，用法查 `autotest:autotest-loop-cli`。

## 硬约束（四档共通）

1. **`.exec` 与 `classfiles` 必须同一次构建**（同一 commit / 同一 `mvn package` 产物）。失配类勿当缺口补测。  
2. **单元测试产物**与**长驻进程 dump 产物**勿混同一分析 label。  
3. 长驻进程的 agent **不会**因父 pom 写了 `prepare-agent` 自动出现——必须显式 `-javaagent`（jar / Docker ENTRYPOINT）。  
4. 控制口（`output=tcpserver` 的 port）**仅内网/本机**；禁止对公网裸奔。

Agent 官方参数见 JaCoCo 文档；常用键 `destfile` / `output`（`file`｜`tcpserver`｜`none`）/ `address` / `port` / `includes`｜`excludes`（ant 风格包名）。

**外部依赖获取**（档 2/3/4 需要；插件内置的只有分析端 CLI，不含 agent runtime jar 与 dump 工具）：

- **agent runtime jar**：`mvn dependency:get -Dartifact=org.jacoco:org.jacoco.agent:0.8.12`（解出 `org.jacoco.agent-0.8.12-runtime.jar` 供 `-javaagent` 挂），或从 Maven Central 直下。版本与内置 CLI 解析端同 0.8.x 系列（`.exec` 格式向下兼容，建议同版本）。
- **dump 工具**（仅 `tcpserver` 模式需要；`output=file` 靠进程正常退出落盘可不用）：官方 `org.jacoco.cli` nodeps 包——`mvn dependency:get -Dartifact=org.jacoco:org.jacoco.cli:0.8.12:nodeps` 后 `java -jar org.jacoco.cli-0.8.12-nodeps.jar dump --address <host> --port <port> --destfile <out.exec>`。

---

## 档 1 — 单元测试（Maven Surefire）

### 目标

`mvn test` 过程中插桩，得到模块 `target/jacoco.exec`（或约定路径）与 `target/site/jacoco/`。

### 接入

父 POM（或共享 BOM 父工程）配置 `jacoco-maven-plugin`：`prepare-agent`（绑定 test）+ `report`。子模块继承即可。

```bash
mvn -f <root-or-module>/pom.xml test
# HTML
open <module>/target/site/jacoco/index.html
# CSV（脚本聚合）
cat <module>/target/site/jacoco/jacoco.csv
```

### 多模块

需要统一 `.exec` 时，用插件 `merge`（或项目已有的 merge 模块）合成一份；`classfiles` 指向各业务模块 `target/classes`（勿用 test-classes 冒充生产类）。

---

## 档 2 — 运行时测试（打正在跑的 JVM）

### 目标

被测服务已启动并挂 agent；用接口/UI/脚本打流量后 **dump** 得到 `.exec`。

顺序：

```text
构建 classfiles → 带 agent 启动进程 → 跑运行时测试 → dump .exec →（可选）停进程
```

- Agent 建议 `output=tcpserver`，测完用官方 `jacococli dump`（或等价工具）拉到文件。  
- dump 拒连排障：先核 agent 是否真挂上（硬约束 3：长驻进程须显式 `-javaagent`，父 pom `prepare-agent` 不会让长驻进程自动出现），再核控制口 `port` 与容器口映射——控制口仅内网/本机可达，禁公网。  
- 也可用 `output=file` + `destfile=…`，在**进程正常退出**时落盘（kill -9 可能丢数据）。  
- `includes` 收窄到业务包，减小噪声与体积。  
- dump 时刻：一轮运行时套件结束后；中途 dump 只反映到当前为止的探针。

分析时 `classfiles` 必须来自**启动该进程所用的那次构建**。

---

## 档 3 — jar 直接运行

### 目标

`java -jar` 长驻进程可采集。

```bash
java \
  -javaagent:<path/to/org.jacoco.agent-runtime.jar>=destfile=<coverage.exec>,output=tcpserver,address=*,port=<port>,includes=<pkg.* > \
  -jar <app.jar>
```

要点：

- runtime agent jar 与分析用的 JaCoCo **主版本对齐**（常见 0.8.x）。  
- Spring Boot 等 fat jar：`classfiles` 用构建时的 `target/classes` 或从同构建解出的 class，**不要**随便换一台机器上的旧 jar。  
- 重启进程会清空内存探针；要对比前后轮次就分别 dump 并换 label。  
- `address=*` 仅当监听面可控（本机 / 容器网络）；生产对外暴露需另做网络策略，本 skill 默认内网。

`output=file` 适合短生命周期 CLI 式进程；服务型进程优先 `tcpserver` + 显式 dump。

---

## 档 4 — Docker 运行

### 目标

容器内 JVM 挂 agent，宿主机或同网络侧 dump。

做法（概念）：

1. 镜像内放入 agent jar（或挂载只读卷）。  
2. `ENTRYPOINT`/`CMD` 在 `java` 前插入同一套 `-javaagent=…`（参数同档 3）。  
3. `EXPOSE` / compose `ports` 映射 **agent 控制口**（不是业务 HTTP 口，除非刻意共用——不推荐）。  
4. 从宿主机：`jacococli dump --address <host> --port <mapped> --destfile <out.exec>`。  
5. 可选：把 `destfile` 指到挂载卷，依赖优雅停机落盘（仍不如 tcpserver 可控）。

注意：

- 多副本各自 dump，勿假定共享一份内存探针。  
- 镜像内的 class 与宿主机拿去分析的 `classfiles` 必须同源构建。  
- 控制口不要映射到公网。

---

## Maven HTML 与门禁（ratchet）

**原则**：新增或修改的服务类，覆盖率**不得下降**。  
避免对全模块设统一硬阈值——零测模块会被「第一个测试仍 <1%」卡死。

做法：记录基线，后续只要求不低于基线；需要时再对成熟模块临时：

```bash
mvn -f <module>/pom.xml jacoco:check -Djacoco.minimum=<0..1>
```

常驻硬阈值等模块整体有稳定基线后再考虑。

## Checklist

- [ ] 插件已 `/plugin install jacoco`（采集专项；分析/补测闭环需另装 autotest 插件）  
- [ ] 明确本轮是档 1 / 2 / 3 / 4，产物与 label 不混用  
- [ ] `.exec` 与 `classfiles` 同源  
- [ ] 长驻进程已显式 `-javaagent`；Docker 已映射控制口且非公网  
- [ ] 需要门禁时有 ratchet 或临时 `jacoco:check` 证据  

## 相关

- 解析 / suggest / diff：`autotest:autotest-loop-cli`  
- 补测闭环：`autotest:autotest-loop`  
- 官方 agent 参数：JaCoCo Agent 文档（`output` / `destfile` / `includes`）
