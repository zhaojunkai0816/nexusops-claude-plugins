---
description: 对存量 command 做优化手术的手动入口：基线机检 → 按手术清单逐项改 → 复验数字 → 下一步命令
argument-hint: <command 文件或插件名，如：plugins/agile-dev/commands/quick.md>
allowed-tools: Read, Write, Edit, Grep, Glob, Bash, TodoWrite, AskUserQuestion, Skill
---

# command 优化手术

对存量 command 按手术清单逐项优化：定位与基线 → 范围确认 → 逐项手术 → 机检复验 → 下一步精确命令。清单在本命令「手术清单」节，写法判据在 `plugin-dev:command-design`。

## 开工前

- TodoWrite 建四阶段任务（基线 → 范围 → 手术 → 复验），进入置 in_progress、完成置 completed。
- 向用户预告需要拍板的决策点：手术范围、是否连带相邻 command 与 skill、删除类改动。
- 对象按 $ARGUMENTS 自由文本理解（command 文件 / 插件名皆可）。
- 缺项用 AskUserQuestion 问一句：优化哪个 command 或插件。
- 收录插件（有 upstream.json）如实报告禁改，只做只读评审。
- 新写 command 不在本命令 → `/plugin-dev:command-design`。
- 插件级批量手术开工前报 command 数与单文件耗时，不搞突然袭击。

## 阶段一 · 定位与基线

- Read 目标 command，记录入口类型、交互三件套、步骤表、门控与收尾契约的现状。
- 跑 command-check 基线（脚本在本插件 `scripts/` 下；本仓开发用全路径，消费项目按插件安装目录解析）：

```bash
python3 <plugin-dir>/scripts/command-check.py <对象>
```

- 记录每项 ERROR / WARN 数为基线，作为复验对照。
- 有真实触发记录或用户反馈就一并收集，没有就向用户要一个典型使用场景。
- 症状归类：交互失效（突然袭击、无进度、收尾无下一步）、结构缺失（无完成判据、无门控）、边界失守（跨入口矩阵）、文风超标。

## 阶段二 · 范围确认

- 按「手术清单」把问题逐条列出，按影响排序。
- AskUserQuestion 确认（单次 ≤4 题）：只修目标 command，还是连带相邻 command 与 skill；删除类改动逐项拍板。
- 能从清单与项目现状定死的直接执行，开工时报一句「我按 X 处理」。
- 需要写法判据时加载 `plugin-dev:command-design` 四至七节。

## 手术清单

### 顺序

1. 交互失效：决策点预告、进度跟踪、下一步精确命令缺失。
2. 结构缺失：步骤无完成判据、门控无三态、返工无上限。
3. 边界失守：正文列其他命令能力矩阵。
4. 文风超标：破折号焊接、超长列表项、粗体饱和、内部代号。
5. 表达工艺：判据缺四要素或完成判定、命中文字病校准表（`plugin-dev:content-craft`）。

### 内容手术

1. 开工块补齐：TodoWrite 阶段清单、决策点预告、`$ARGUMENTS` 自由文本口径。
2. 每步补完成判据：跑什么、看什么算过。
3. 门控补三态与返工上限：`PASS` / `FAIL(原因)` / `SKIP(原因)`，超限停下问用户。
4. 收尾补固定步骤与下一步精确命令：无项显式记「无」。
5. 跨入口能力矩阵删掉，留一句「不做（转交）」重定向。
6. description 收窄到能力与场景词；argument-hint 改人话示例。
7. allowed-tools 收到最小权限；查询类去掉 TodoWrite。
8. 编号收敛：二级标题连续编号，消灭重复与跳级。
9. 用户可见文本翻人话：内部代号留产物文件。
10. 墓碑句与讨论语汇删除：现状文档只写现状。
11. 表达工艺：按 `plugin-dev:content-craft` 规范对照：四要素补齐、每个动作补完成判定、校准表命中即改，重写对照其语料。

### 红线

- 内容手术不改语义：阈值、裁定、命令、落点、引用路径不可误改。
- 拿不准保守处理，保留并在收尾列为待确认，不静默删除。
- 一次只改一类问题，保留其余行为，禁整篇重写。
- 收录插件整目录禁碰。
- 引用仓库内文件用可跳转相对链接；skill 引用用完整「插件名:skill名」。

## 阶段三 · 逐项手术

- 按上面「手术清单」逐项改，逐文件 Read 后 Edit，禁脚本批量替换。
- 阈值、裁定、落点逐处人工判断，不因「精简」误删。
- 每完成一项更新 TodoWrite。

## 阶段四 · 机检复验

- 重跑 command-check，对照基线报告数字。
- 有 ERROR 当场修到零；WARN 按「大改顺手收」处理。
- md 语法层：`nexusops-plugins md --check <对象>`（CLI ≥ 0.2.0），不可用则跳过并在报告标注。
- 交互改动重走一遍真实 `/` 触发走查，核对交互三件套与收尾契约。
- 插件发版前跑 `claude plugin validate <插件目录>`。

## 收尾

报告第一句给结论（已优化 / 修后可过 / 还有 ERROR），随后给改动清单、机检前后数字与**下一步精确命令**（可直接粘贴 + 一行理由），如复评或发版命令。
