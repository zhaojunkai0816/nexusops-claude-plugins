# jacoco 插件

本地 JaCoCo 覆盖率**采集专项**：指导如何产出同源 `.exec`（及 Maven HTML 报告）与 ratchet 门禁——与业务仓、平台 Job 解耦。分析、补测闭环与驾驶舱已迁 autotest 插件，本插件只管「拿到覆盖率数据」。

| Skill | 用途 |
| --- | --- |
| `jacoco` | 采集四档：单元（Maven Surefire + prepare-agent）/ 运行时（javaagent + tcpserver dump）/ jar 直跑 / Docker；Maven HTML；ratchet 门禁（新增类覆盖率不得下降，基线外置） |

## 采集四档速览

1. **单元测试**：父 POM 配 `jacoco-maven-plugin` 的 `prepare-agent` + `report`，`mvn test` 得 `target/jacoco.exec` 与 `target/site/jacoco/`。
2. **运行时测试**：长驻 JVM 显式挂 `-javaagent`（`output=tcpserver`），打流量后官方 `jacococli dump` 拉 `.exec`。
3. **jar 直跑**：`java -javaagent:… -jar app.jar`，短生命周期可用 `output=file` 靠优雅退出落盘。
4. **Docker**：镜像内放 agent jar / 挂载只读卷，ENTRYPOINT 在 `java` 前插同一套 `-javaagent`，EXPOSE 控制口（仅内网，禁公网）。

硬约束（四档共通）：`.exec` 与 `classfiles` 必须同一次构建；单元与长驻进程 dump 产物勿混同一 label；agent runtime jar 与分析端同 0.8.x 系列。全文档见 `jacoco:jacoco` 的 SKILL.md。

## 安装

```text
/plugin install jacoco@nexusops-plugins
```

## 已迁 autotest 插件（2026-10 整合，原 skill 不再随本插件分发）

| 原组件 | 现归属 |
| --- | --- |
| `jacoco-autotest-loop`（补测闭环：循环 / ROI / `.autotest-loop/` 工作区） | `autotest:autotest-loop` |
| `jacoco-cli`（CLI 用法：report / store / analyze / suggest / diff / trend） | `autotest:autotest-loop-cli` |
| 覆盖率驾驶舱 mod（`/jacoco-loop` 只读面板）+ `bin/` + `lib/` + `tests/` | autotest 插件（`/plugin install autotest@nexusops-plugins`） |

分析端 CLI（`nexusops-autotest-loop-cli`，前身命令名 `nexusops-jacoco`）随 autotest 插件分发并挂 PATH；本插件只产出 `.exec`，拿到数据后的 store / 分析 / 补测一律走 autotest 插件。
