---
name: suggest-tests
description: 用 suggest 命令给 AI 补测试建议。基于方法签名+未覆盖行+未覆盖分支，输出结构化测试场景描述（不生成代码），AI 据此直接写测试用例。当用户说"该补什么测试""测试建议""suggest tests""补测建议""AI 写测试"时使用。
argument-hint: "[--by-exec <exec> --classfiles <dir> | --label <id> --db <path>] [--top N]"
---

# Suggest Tests

用 suggest 命令输出"补测试建议"——对未覆盖方法给方法签名、未覆盖行、未覆盖分支、建议的测试场景描述，AI 据此直接写测试用例。

## 前置

- 有 `.exec`+class 或已入库构建
- 项目根 `nexusops-jacoco` 启动脚本

## Steps

1. **生成建议**：
   ```bash
   ./nexusops-jacoco suggest --by-exec <exec> --classfiles <dir> --top 10 --format json
   # 或从库取
   ./nexusops-jacoco suggest --label <id> --db <path> --top 10 --format json
   ```
   - `--top N`：输出未覆盖最多的 N 个方法（默认 10）
   - `--format json`（供 AI）/ `text`（人读）
   - `--include-mismatch`：含失配类（标注不可信），默认排除

2. **读建议**：每条含
   - `class`/`method`/`desc`（方法签名，AI 据此知怎么调用）
   - `linesMissed`（未覆盖行）/ `branchesMissed`/`missedBranchLines`（未覆盖分支位置）
   - `suggestions`（场景描述列表，结构化推断）

3. **AI 据建议写测试**：把 JSON 喂 AI，AI 据方法签名+未覆盖分支+场景描述生成测试用例。

## 建议口径（关键）

- **不生成代码**：只给"测什么场景"（"测走行 14 的分支的输入"），不输出 `@Test` 方法体。AI 自己写代码。
- **结构化推断非业务建议**：基于分支/行/签名机械生成，不猜业务语义（不猜"测密码错误"）。AI 据业务理解细化。
- **分支两种表现**：未覆盖分支在 PARTLY 行（行部分覆盖）给"测走行 X 分支"；在 NOT_COVERED 行（整行未覆盖）给"测覆盖未覆盖行（含 N 个未覆盖分支）"。
- **泛型按 JVM 擦除**：`List<String>` 渲染为 `List`（Java 重载不靠泛型区分）；可变参数/数组维度保留（`int...`→`int[]`）。

## 失配处理

- 默认排除失配类（覆盖率不可信，不给失配类测试建议）
- `--include-mismatch` 含失配，每条标 `reliable: false`

## 典型场景

- **AI 补测试**：开发者让 AI 补测试，AI 跑 suggest 拿 JSON，据方法签名+分支写测试
- **聚焦最该补的**：`--top 10` 只看未覆盖最多的 10 个方法
- **CI 补测提醒**：构建后 suggest，输出贴 PR，开发者照建议补测

## Tips

- 建议是结构化推断，AI 结合业务上下文（开发者告知业务意图）写测试更准
- `--label` 入口因库不存方法维度，建议为空（库场景建议用 `--by-exec`）
- 大方法建议行号列表可能长，JSON 消费无影响；text 人读可截断

## 何时用

- 测试后让 AI 给补测试建议
- PR 评审时建议补哪些测试
- 聚焦未覆盖最多的方法优先补

## 设计取舍（重要）

suggest 不替 AI 想测试场景，只给结构化数据（方法签名+未覆盖行+分支）。**整方法未覆盖时建议会空洞**（退化为行号复述）——这是设计取舍（避免源码片段+业务推理的 Money Pit）。AI 拿到行号后**翻源码看该行逻辑**写测试，别只看 suggestions 字段。详见 [docs/suggest-usage-guide.md](../../docs/suggest-usage-guide.md)。
