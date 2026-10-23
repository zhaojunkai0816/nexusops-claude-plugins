# autotest-loop — 本地覆盖率驱动自动化补测（方法论）

> 用 **本地覆盖率 CLI**（`nexusops-autotest-loop-cli`）看缺口 → 按优先级写/改自动化测试 → 再跑再量，循环。  
> **MCP 可选**（非前置）。不写平台推送 / Job / 凭证规程。

## 项目目录

被测仓根建完整 **`.autotest-loop/`**（`config.yaml` + `process.md` + `rounds/` + 默认 `coverage.db`）。  
首次：本 skill `scripts/init-autotest-loop.sh` 或 skill 初始化。说明见 [project-dir.md](project-dir.md)。

把「覆盖率报告」变成可执行的补测队列：

```text
跑测拿 .exec → CLI 分析/建议 → 写自动化用例 → 再跑 → diff 验证 → 下一轮
```

| 层 | 典型落点 | 本方法论 |
| --- | --- | --- |
| 单测 | `*Test.java` / 模块 `mvn test` | ✅ 主场景 |
| 接口/UI 自动化 | 仓内或独立自动化工程 | ✅ 若能打到被测进程并产出同源 `.exec` |
| 平台快照 / 报告推送 | 各仓自有工具链 | ❌ 不在本插件范围 |

## 2. 工具

- **CLI（默认、够用）**：autotest 插件 `$AUTOTEST_PLUGIN/bin/nexusops-autotest-loop-cli`；本 skill `$LOOP_SCRIPTS/cli-from-config.sh`（`$LOOP_SCRIPTS` = `$AUTOTEST_PLUGIN/skills/autotest-loop/scripts`）  
  - **插件根解析**：`$AUTOTEST_PLUGIN` = 本插件根。skill **autotest-loop** 的 SKILL.md 里有可直接执行的解析命令。  
- **MCP**：可选，不是闭环条件  
- **硬约束**：`.exec` 与 `classfiles` 必须**同一次构建**

命令速查（细节 → `autotest:autotest-loop-cli`）：

| 目的 | 命令 |
| --- | --- |
| 初始化目录 | `"$LOOP_SCRIPTS/init-autotest-loop.sh" <仓根>` |
| 按 config 入库 | `"$LOOP_SCRIPTS/cli-from-config.sh" store` |
| 热点并归档 | `"$LOOP_SCRIPTS/cli-from-config.sh" archive analyze --top 10` |
| 建议并归档 | `"$LOOP_SCRIPTS/cli-from-config.sh" archive suggest --top 5` |
| 看全局 | `nexusops-autotest-loop-cli report <exec> --classfiles <dir> --format json` |
| 涨跌 | `nexusops-autotest-loop-cli diff <before> <after> --db …` |

## 3. 一轮循环（检查清单）

```text
[ ] 1. 同源产物：跑测 → 得到 .exec + 对应 classes
[ ] 2. analyze --top N（默认排除 mismatch）
[ ] 3. suggest → 打开源码看 linesMissed / 分支（勿只信空洞 suggestions）
[ ] 4. 按 ROI 排队：高 missed、低改动成本、可测路径优先
[ ] 5. 写/改自动化（单测或 API），提交
[ ] 6. 再跑 → 新 .exec → store before/after + diff，看 DELTA
[ ] 7. 失配类：同源重 store，不据此乱补测
```

## 4. ROI（简规）

- 优先：**未覆盖行多**、**公共路径**、**改一处能踩一片**  
- 延后：防御分支、生成代码、明显死代码（先标死代码再删，勿假装补测）  
- 多候选增量按**行号并集**估，勿简单相加  
- 成效看 **类/方法 missed↓**（`diff`），不要只盯全局行%  

## 5. 插件分工（jacoco 采集在隔壁插件）

| | **jacoco:jacoco** | **autotest:autotest-loop-cli** | **autotest:autotest-loop**（本 skill） |
| --- | --- | --- | --- |
| 内容 | 安装；单元/运行时/jar/Docker 采集；Maven HTML；ratchet | 解析 / suggest / diff | 循环、ROI、验收、`.autotest-loop` |
| 命令 | agent / `mvn test` | `nexusops-autotest-loop-cli …` | `cli-from-config.sh` 等同套 CLI |

平台推送与 Job 规程 → 各仓自有文档，不进本插件。
