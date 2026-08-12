---
name: jacoco-cli
description: 用 nexusops-jacoco CLI 做 Java 覆盖率全流程——跑测试后解析 .exec 存库（store）、看覆盖率找未测代码（show/report/analyze）、对比两次构建找退化（diff）、看趋势按分支过滤（trend/history）、给补测试建议（suggest）、直接 SQL 查 coverage.db、AI 反哺测试端到端工作流。当用户要「存覆盖率/看覆盖率库/覆盖率分析/对比覆盖率涨跌/覆盖率趋势/补测试建议/AI 反哺测试」，或提到 nexusops-jacoco、jacoco-cli、coverage.db、store coverage、diff coverage、trend coverage、覆盖率库时使用。纯 CLI 用法，maven 插件接入与门禁查 jacoco skill。
user-invocable: false
---

# jacoco-cli —— nexusops-jacoco 覆盖率 CLI

## 定位

跑完测试拿 `.exec` → 解析存库（SQLite）→ 分析 / 对比 / 趋势 / 补测建议。maven 插件接入、HTML/CSV 报告、门禁 ratchet → 查 `jacoco` skill。

**前置**：项目根有 `nexusops-jacoco` 启动脚本（`./nexusops-jacoco --help` 看全部子命令）；`.exec` 与 `target/classes` 必须**同一次构建产物**（重编译 → 探针失配 → 覆盖率全 0）；库默认 `.nexusops-jacoco/coverage.db`（SQLite 单文件、无认证，`find . -name "coverage.db"` 找）。

## 命令参考

| 命令 | 语法 | 用途 |
|---|---|---|
| report | `report <exec> --classfiles <dir> [--format table\|json\|csv] [--no-match-only] [--min-rate 0..1] [--fail-on-mismatch] [--exclude <glob>]` | 一次性看 .exec 覆盖率（不存库）。`--min-rate`=CI 门槛，任一类低于阈值 exit 3 |
| store | `store <exec> --classfiles <dir> --label <id> [--db] [--exclude] [--fail-on-existing]` | 解析 .exec 存库。`--label` 唯一键必填；`--fail-on-existing` 重复时 exit 2；`--classfiles` 可重复合并多模块 |
| history | `history [--db] [--format] [--prefix <p>] [--pattern <glob>] [--last <N>]` | 列库中所有构建（`--prefix main` 按分支过滤） |
| show | `show <label> [--db] [--format table\|json\|csv] [--include-mismatch]` | 看某构建逐类覆盖率 |
| analyze | `analyze --by-exec <exec> --classfiles <dir> \| --label <id> [--top N] [--include-mismatch] [--format table\|json]` | 自动聚焦未覆盖最多的 Top N 类（找最该补的用这个） |
| diff | `diff <基线label> <新label> [--db] [--format table\|json]` | 两构建对比。DELTA 负=退化；label 支持唯一前缀定位 |
| trend | `trend [--db] [--prefix <p>] [--pattern <glob>] [--last <N>] [--format]` | 多次构建覆盖率涨跌趋势（delta 正=涨负=跌，首条 null） |
| suggest | `suggest --by-exec <exec> --classfiles <dir> \| --label <id> [--top N] [--include-mismatch] [--format text\|json\|md]` | 未覆盖方法给补测建议（不生成代码；`--format md` 可直接贴 PR） |

## 关键概念

- **失配（mismatch/no_match）**：class 与 .exec 不同源 → 覆盖率不可信（mapstruct/Lombok + 增量编译常见）。分析默认排除；修复靠同源产物重新 store，不是工具 bug。
- **diff 方向**：`diff A B` = A→B，"上升" = B 比 A 高。
- **JSON 消费**（给 AI）：类级 `linesMissed`（未覆盖行号）；suggest 方法级 `desc`（签名）/ `linesMissed` / `missedBranchLines`（未覆盖分支）/ `suggestions`（场景描述，结构化推断非业务建议）。

## AI 补测工作流（5 步）

```bash
# 1 全局            report <exec> --classfiles <dir> --format json
# 2 聚焦 Top 10     analyze --by-exec <exec> --classfiles <dir> --top 10 --format json
# 3 补测建议        suggest --by-exec <exec> --classfiles <dir> --top 10 --format md
# 4 写测试          AI 据 linesMissed 行号 + 源码逻辑写（suggest 不给代码；整方法未覆盖时建议泛，必须翻源码）
# 5 验证涨跌        store <before.exec> <after.exec> 两次 + diff before after 看 DELTA
```

## 直接 SQL 查库（可选）

`sqlite3 .nexusops-jacoco/coverage.db`。4 张表：`build`（构建记录）/ `class_coverage`（类级，含 `no_match`）/ `line_coverage`（行级）/ `metadata`。

```sql
-- 覆盖率最低的 20 个类（最该补测）——<id> 换 build.id
SELECT class_name, line_rate, lines_missed_count, no_match FROM class_coverage WHERE build_id=<id> ORDER BY line_rate LIMIT 20;
-- 某类未覆盖行
SELECT line_nr FROM line_coverage WHERE build_id=<id> AND class_name='<类名>' AND covered=0 ORDER BY line_nr;
-- 历次构建趋势
SELECT build_label, 1.0*lines_covered/(lines_covered+lines_missed) rate FROM build ORDER BY stored_at;
```

## 相关

- maven 接入、跑报告、门禁 ratchet：`jacoco` skill
- 单测写法：`java:junit` skill
