---
name: build-coverage
description: 跑 JaCoCo 覆盖率并解析存库。测试产出 .exec 后，用 nexusops-jacoco store 把覆盖率解析为结构化数据存进 SQLite 库，供后续分析/对比/查询。当用户说"跑覆盖率""存覆盖率""记录这次构建覆盖率""build coverage""store coverage"时使用。
argument-hint: "[构建标识，如 build-42 或 PR-123]"
---

# Build Coverage

跑测试拿到 `.exec` 后，用本 CLI 解析覆盖率并存进 SQLite 单文件库，形成可追溯的历史记录。

## 前置

- 已有 `.exec`（JaCoCo 测试产物）和同源 `target/classes`（同一次构建产物，**不能重编译**，否则探针失配覆盖率全 0）。
- 项目根有 `nexusops-jacoco` 启动脚本（封装 classpath，自动编译）。

## Steps

1. **确认 .exec 与 class 同源**：`.exec` 是测试时产物，class 目录必须是同一次构建的 `target/classes`。重编译会破坏探针对齐——这是覆盖率全 0 的头号原因。

2. **存覆盖率**（解析 + 入库，一条命令）：
   ```bash
   ./nexusops-jacoco store <exec> --classfiles <classes-dir> --label <构建标识> [--db <库路径>] [--fail-on-existing]
   ```
   - `--label`：构建标识（构建号 / 分支 / PR 号 / 提交 SHA），唯一键，必填。
   - `--db`：默认 `coverage.db`（当前目录）。多模块项目建议每个项目一个库。
   - `--fail-on-existing`：同 label 已存在时报错退出（exit 2）而非覆盖，CI 检测重复存储用。

3. **验证存入**：
   ```bash
   ./nexusops-jacoco history --db <库路径>
   ```
   列出库里所有构建，确认刚存的 label 在、classes/mismatch 数合理。

## 退出码

- 0 成功；1 输入错误（exec/class/label 缺失或无效）；2 label 已存在且开了 --fail-on-existing。

## 失配（mismatch）是什么

存入时若某些类的字节码与 `.exec` 不一致（探针失配），CLI 会标 `no_match` 并在 stderr 汇总：`!! N classes mismatch`。失配类覆盖率不可信（全 0 或错位），常见于 mapstruct/Lombok 代码生成 + 增量编译。这是数据问题不是工具 bug，分析时见 `analyze-coverage` skill 的失配处理。

## Tips

- 多模块项目：`--classfiles` 可多次指定合并多目录（`--classfiles a --classfiles b`）。
- 大服务（900+ 类）存入 < 1 秒，行级数据完整保留（10000+ 行）。
- CI 流水线：每次构建 `store` 一次，用 `--fail-on-existing` 防重复，label 用构建号或提交 SHA。

## 何时用

- 每次测试后想留下覆盖率记录
- CI 构建后持久化覆盖率做门槛/趋势
- 为后续 diff 对比准备基线
