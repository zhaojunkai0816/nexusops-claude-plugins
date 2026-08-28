# autotest-loop — 本地覆盖率驱动自动化补测（方法论）

> 用 **本地覆盖率 CLI**（`nexusops-jacoco` / Node MCP）看缺口 → 按优先级写/改自动化测试 → 再跑再量，循环。  
> **不依赖** TestLedger 平台、`ledger`、Job / `tlk_`。平台 dogfood 规程留在各项目自己的开发文档里。

## 1. 目标

把「覆盖率报告」变成可执行的补测队列：

```text
跑测拿 .exec → CLI 分析/建议 → 写自动化用例 → 再跑 → diff 验证 → 下一轮
```

| 层 | 典型落点 | 本方法论 |
| --- | --- | --- |
| 单测 | `*Test.java` / 模块 `mvn test` | ✅ 主场景 |
| 接口/UI 自动化 | 项目 autotest 仓 | ✅ 若能稳定打到被测进程并产出同源 `.exec` |
| 平台快照 / Allure 推送 | `ledger …` | ❌ 不在本插件范围 |

## 2. 工具

- **CLI**：`nexusops-jacoco`（`npm i -g nexusops-jacoco-cli`）  
- **可选 MCP**：`node …/mcp/server.mjs`（工具名见 jacoco 插件 `jacoco-cli`）  
- **硬约束**：`.exec` 与 `classfiles`（如 `target/classes`）必须**同一次构建**

命令速查（细节 → jacoco 插件 skill `jacoco-cli`）：

| 目的 | 命令 |
| --- | --- |
| 看全局 | `nexusops-jacoco report <exec> --classfiles <dir> --format json` |
| 热点 | `nexusops-jacoco analyze --by-exec … --top 10 --format json` |
| 补测建议 | `nexusops-jacoco suggest … --format md\|json`（**不生成代码**） |
| 存库 | `nexusops-jacoco store … --label <id>` |
| 涨跌 | `nexusops-jacoco diff <before> <after>` |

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

## 5. 与 jacoco 插件

| | **jacoco** | **autotest-loop**（本文） |
| --- | --- | --- |
| 内容 | 怎么装 maven / 怎么敲 CLI·MCP | **何时循环、如何排队补测、如何验收** |
| 命令 | `nexusops-jacoco …` | 同一套命令，强调工作流 |

平台 Job 反哺（allure push / coverage trigger）→ **项目内文档**，不进本插件。
