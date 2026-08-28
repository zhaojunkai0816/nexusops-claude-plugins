---
name: analyze-coverage
description: 分析覆盖率找未测代码。从库或直接从 .exec 解析覆盖率，定位覆盖率低的类、没覆盖的行、失配不可信的类，给补测试建议。当用户说"看覆盖率""哪些没测到""覆盖率分析""未覆盖代码""覆盖率多少""analyze coverage"时使用。
argument-hint: "[构建标识 或 .exec 文件]"
---

# Analyze Coverage

从覆盖率库（或直接 .exec）分析覆盖率，定位该补测试的代码。

## 两种入口

**A. 已存库（推荐，有历史）**：
```bash
./nexusops-jacoco show <label> [--db <库>] [--format table|json|csv]
```

**B. 直接解析 .exec（不存库，一次性看）**：
```bash
./nexusops-jacoco report <exec> --classfiles <dir> [--format json] [--no-match-only] [--min-rate 0..1]
```

## Steps

1. **整体概览**：先看 summary（classes / mismatch / linesCovered / linesMissed），心里有数。

2. **找覆盖率最低的类**（最该补测试的）：
   ```bash
   ./nexusops-jacoco show <label> --db <库> --format json | jq -r '.classes | sort_by(.lineRate) | .[:20] | .[] | "\(.lineRate) \(.class) missed=\(.linesMissed|length)"'
   ```
   或直接看 JSON 里 lineRate 最低的类。

3. **过滤低覆盖**：`--min-rate 0.5` 只输出覆盖率 < 50% 的类，聚焦未测代码。

4. **看某类的未覆盖行**：JSON 里该类的 `linesMissed` 数组就是没覆盖的源码行号，对照源码定位。

5. **失配类单独看**：`--no-match-only` 只输出失配类（no_match=true）。这些类覆盖率**不可信**——全 0 可能是字节码失配不是真没测，不要据此说"没覆盖"。

## 失配（mismatch）处理（关键）

失配类（no_match=true）覆盖率不可信。常见原因：mapstruct/Lombok 代码生成 + 增量编译致运行时 class 与编译产物不一致。
- 分析时**先排除失配类**，避免把"失配的 0%"误判为"真没覆盖"。
- 失配是数据问题（class 与 .exec 不同源），不是工具 bug。修复靠用同源产物重新存。

## 输出格式

- `table`（默认）：人读，CLASS/COV/MISS/TOTAL/RATE/NO_MATCH 列
- `json`：结构化，供 AI/脚本/AI 编程助手消费（推荐 AI 分析用这个）
- `csv`：供电子表格/聚合

## Tips

- AI 分析：拿 JSON 喂给 AI，问"这些未覆盖的行该补什么测试"，AI 据行号 + 类名给具体建议。
- 大服务先 `--min-rate` 过滤，别一次看 900 个类。
- 想看某类详情：`show <label> --format json` 后 grep 该类，linesCovered/linesMissed 是行号数组。

## 何时用

- 测试后看覆盖率够不够
- 找该补测试的类/方法/行
- AI 辅助生成测试建议（JSON 喂 AI）
- PR 评审时看变更覆盖了没
