---
name: trend-coverage
description: 看覆盖率趋势与按分支过滤历史。trend 命令看多次构建覆盖率走向含涨跌，history/diff 按构建标识过滤定位某分支/PR。当用户说"覆盖率趋势""涨跌""按分支过滤历史""看 main 分支覆盖率""trend coverage""找某 PR 的构建"时使用。
argument-hint: "[--prefix <p>] [--last <N>]"
---

# Trend Coverage

看覆盖率趋势（trend）与按标识过滤历史（history/diff），定位某分支/PR 的构建、看覆盖率涨跌。

## 前置

- 库中已存多次构建（见 `build-coverage` skill）
- 构建标识带分支/PR 信息（如 `main-20260801`、`PR-123-abc`）

## Steps

1. **看趋势（含涨跌）**：
   ```bash
   ./nexusops-jacoco trend --db <库> [--prefix <p>] [--last <N>] [--format json|table]
   ```
   - 列出每次构建覆盖率 + 涨跌（vs 上次），按时间升序（旧→新看走向）
   - `--prefix main` 只看 main 分支趋势
   - `--last 10` 只看最近 10 次（先过滤再取最近 N）

2. **按分支过滤历史**：
   ```bash
   ./nexusops-jacoco history --db <库> --prefix main [--format json]
   ```
   - 只列标识以 `main` 开头的构建（分支名常作前缀）
   - `--pattern 'PR-*'` 用通配模式匹配

3. **diff 按前缀定位**（不必给完整标识）：
   ```bash
   ./nexusops-jacoco diff main-2026080 main-202608 --db <库>
   ```
   - 前缀唯一匹配则定位；多匹配报错（用更具体前缀）；完整标识精确匹配（v0.2 兼容）

## 输出

### trend JSON
```json
{
  "builds": [
    {"label":"main-20260801","rate":0.2559,"delta":null},
    {"label":"main-20260802","rate":0.4790,"delta":0.2231}
  ]
}
```
- delta：与上次 rate 差（首条 null，正=涨，负=跌）

### trend table
```
LABEL              TIME                COVERED  MISSED  RATE    DELTA
main-20260801      2026-08-01 12:00    2566     7472    25.6%   -
main-20260802      2026-08-02 12:00    228      248     47.9%   +22.3%
```

## 边界

- 空库："no build records" exit 0
- 有库但过滤无匹配："no matching build" exit 0
- 单构建/过滤后 1 条：列 1 条 delta=null
- diff 前缀多匹配："prefix matches N builds, use more specific" exit 1

## 典型场景

- **看 main 分支覆盖率趋势**：`trend --prefix main`，看 delta 知涨跌
- **看某 PR 的构建**：`history --pattern 'PR-123-*'`
- **对比某分支两次构建**：`diff main-2026080 main-202608`（前缀定位）
- **CI 看分支趋势卡退化**：`trend --prefix main --last 2`，delta 为负超阈值则告警

## Tips

- 过滤是开头片段（`main` 匹配 `main-20260801`），不是任意子串
- diff 前缀要唯一（多匹配报错）；history 前缀列全部匹配（浏览用）
- trend 默认列全部匹配，`--last N` 限制最近 N（避免输出过长）

## 何时用

- 看覆盖率是涨是跌
- 按分支/PR 过滤历史
- 对比某分支两次构建（用前缀不必完整标识）
- CI 卡覆盖率退化
