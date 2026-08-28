---
name: diff-coverage
description: 对比两次构建的覆盖率变化，找退化与改善。从库里取两次构建，输出哪些类覆盖率上升/下降/新增/移除，含行级 diff，定位 PR/重构前后的覆盖率变化。当用户说"对比覆盖率""覆盖率涨了还是跌了""退化在哪""diff coverage""覆盖率差异""前后对比"时使用。
argument-hint: "<基线label> <新label>"
---

# Diff Coverage

对比两次已存的覆盖率构建，定位覆盖率变化（退化/改善/新增/移除），含行级 diff。

## 前置

- 两次构建已存库（见 `build-coverage` skill）。
- 项目根有 `nexusops-jacoco` 启动脚本。

## Steps

1. **确认库里有两次构建**：
   ```bash
   ./nexusops-jacoco history --db <库>
   ```
   拿到要对比的两个 label。

2. **对比**（基线在前，新在后）：
   ```bash
   ./nexusops-jacoco diff <基线-label> <新-label> [--db <库>] [--format table|json]
   ```
   方向：`基线 → 新`，"上升" = 新比基线高。

3. **读输出**：
   - 每类一行：STATUS（changed/added/removed/unchanged）+ BASE_RATE + NEW_RATE + DELTA + RELIABLE
   - changed 类可下钻行级 diff：`regressed`（覆盖变未覆盖）、`improved`（未覆盖变覆盖）
   - 汇总：总覆盖率涨跌、覆盖行数增减、类数增减

4. **聚焦退化**：JSON 输出后过滤 DELTA 为负的类，这些是覆盖率下降的，优先补测试。

## 失配处理（关键）

- 任一构建该类失配（no_match=true）→ 输出标 `RELIABLE: no`，覆盖率变化**不可信**，不报真实退化。
- 双方都失配的类 → 标"对比无意义"，不判定涨跌。
- 不要把失配造成的"0%"当真实退化——先看 RELIABLE 列。

## 退出码

- 0 成功（含无差异）；1 标识不存在/库错误。

## 输出格式

- `table`（默认）：人读
- `json`：结构化，供 AI/CI

## 典型场景

- **PR 评审**：`diff main-build pr-build` 看 PR 让覆盖率涨了还是跌了
- **重构前后**：`diff before-refactor after-refactor`
- **修复后验证**：`diff bug-introduced bug-fixed` 确认覆盖恢复
- **CI 门槛**：脚本里 diff，DELTA 为负超阈值则失败

## Tips

- 同标识对比（`diff x x`）：输出"无差异"，exit 0，不报错。
- 只做两两对比，三构建以上趋势看 `history` 自己排序。
- 行级 diff 按行号对齐；代码改动致行号位移时，新增/消失行标 added/removed 行而非状态变化。

## 何时用

- PR 前后覆盖率对比
- 重构/修复后验证覆盖率没退化
- CI 卡覆盖率退化门槛
- 找"这次改动让哪些类覆盖率掉了"
