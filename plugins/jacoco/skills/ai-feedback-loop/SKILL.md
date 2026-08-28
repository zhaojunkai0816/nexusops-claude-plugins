---
name: ai-feedback-loop
description: AI 用工具完整反哺测试的工作流——从解析覆盖率到给补测建议到验证补测效果。当用户说"帮我看覆盖率补测试""分析覆盖率反哺测试""AI 补测""完整覆盖率分析流程""feedback loop""怎么用工具补测试"时使用。
argument-hint: "[.exec 文件] [--classfiles 目录]"
---

# AI 反哺测试工作流

用本工具完整链路帮开发者分析覆盖率、给补测建议、验证补测效果。这不是单个命令，而是**端到端工作流**。

## 前置

- 有 `.exec`（JaCoCo 测试产物）+ 同源 `target/classes`
- 已装 `nexusops-jacoco`（全局命令或 `./bin/nexusops-jacoco`）
- （可选）已配置 Node MCP：`node …/mcp/server.mjs` → 优先用 MCP 工具名见下

## 完整工作流（5 步）

> CLI 与 MCP 二选一即可；MCP 列在括号内。

### 1. 解析覆盖率，了解全局

```bash
nexusops-jacoco report <exec> --classfiles <dir> --format json
# MCP: report_coverage
```
- 看整体覆盖率（summary：类数/覆盖行/未覆盖行/失配数）
- 默认排除失配类（覆盖率不可信的不展示）
- 判断：覆盖率够不够？哪些类没覆盖？

### 2. 聚焦最该补的

```bash
nexusops-jacoco analyze --by-exec <exec> --classfiles <dir> --top 10 --format json
# MCP: analyze_coverage
```
- 按未覆盖行数排序，只看 Top 10 最该补的类
- 含方法维度（哪个方法没覆盖）
- 不要看全部 900 类，聚焦 Top N

### 3. 拿补测试建议

```bash
nexusops-jacoco suggest --by-exec <exec> --classfiles <dir> --top 10 --format md
# MCP: suggest_tests（json）
```
- 每个未覆盖方法给：方法签名 + 未覆盖行 + 未覆盖分支 + 场景描述
- `--format md` 产出 markdown，可直接贴 PR 评论
- **注意**：整方法未覆盖时建议较泛（行号复述），需翻源码看未覆盖行写测试

### 4. 开发者据建议写测试

AI 据 suggest 输出（方法签名+行号+分支）+ 源码逻辑，生成测试用例：
- 看 `linesMissed`（未覆盖行）→ 翻源码这些行
- 看 `missedBranchLines`（未覆盖分支）→ 重点测这些分支
- 看 `suggestions`（场景描述）→ 参考但以源码逻辑为准
- 结合业务上下文写具体测试

### 5. 验证补测效果

开发者写完测试后，重新跑测试生成新 .exec，对比覆盖率变化：

```bash
nexusops-jacoco store <before.exec> --classfiles <dir> --label before
nexusops-jacoco store <after.exec> --classfiles <dir> --label after
nexusops-jacoco diff before after
# MCP: store_coverage ×2 → diff_coverage
```
- 看 DELTA：哪些类覆盖率涨了（补测生效）、哪些还低（需补）
- 趋势：`nexusops-jacoco trend` / MCP `trend_coverage`

## 典型场景

### 场景 1：开发者让 AI 帮补测试
1. AI 跑 report 看全局
2. AI 跑 analyze 聚焦 Top 10
3. AI 跑 suggest --format md 拿建议
4. AI 据建议+源码写测试用例
5. 开发者跑新测试，AI 跑 diff 验证覆盖率提升

### 场景 2：PR 评审补测
1. AI 跑 suggest --format md（PR 的 .exec）
2. AI 把 md 贴 PR 评论
3. 开发者照建议补测

### 场景 3：历史趋势分析
1. AI 跑 history 看有哪些构建
2. AI 跑 trend --prefix main 看 main 分支趋势
3. AI 据 trend 判断覆盖率走向（涨/跌）给关注建议

## 关键原则

- **工具给结构化数据，AI 据此+源码写测试**——suggest 不生成代码，AI 看 linesMissed 的行写测试
- **默认排除失配类**——覆盖率不可信的不分析（isNoMatch）
- **聚焦 Top N**——900 类别全看，analyze/suggest --top 10 够
- **同源约束**——.exec 与 class 必须同一次构建（重编译致探针失配覆盖率全 0）

## 何时用

- 开发者要补测试但不知从哪下手
- PR 评审要看变更覆盖了没、该补什么
- 想看覆盖率趋势判断质量走向
- AI 辅助测试的全流程

## 相关 skill

- [build-coverage](../build-coverage/SKILL.md) — 跑测试存覆盖率
- [analyze-coverage](../analyze-coverage/SKILL.md) — 分析覆盖率找未测代码
- [suggest-tests](../suggest-tests/SKILL.md) — 补测试建议（含设计取舍说明）
- [diff-coverage](../diff-coverage/SKILL.md) — 对比构建找退化
- [trend-coverage](../trend-coverage/SKILL.md) — 覆盖率趋势
- [jacoco-cli](../jacoco-cli/SKILL.md) — CLI / MCP 总览
- [jacoco](../jacoco/SKILL.md) — maven 接入与门禁
