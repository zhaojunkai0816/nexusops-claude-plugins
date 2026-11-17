# 07 · Python/Shell 脚本参考

> 对应源码：`scripts/*.py`、`scripts/telemetry.sh`

九个 Python 脚本 + 一个 shell 启动器。全部标准库、不联网（telemetry 只打印 JSON 给宿主）、可单测、退出码明确。

---

## 0. 总表

| 脚本 | 行数 | 作用 | 退出码 |
|---|---|---|---|
| `compare.py` | 487 | 新旧输出逐字节比对 | 0 通过 / 1 未通过 / 2 输入不可用 |
| `proof_pack.py` | 1020 | 逐模块判决 | 0 全 PROVEN / 1 否 / 2 输入缺失 |
| `baseline_diff.py` | 809 | uplift 基线对比 | 0 无回归 / 1 有回归或 0 执行 / 2 输入不可用 |
| `trace_rules.py` | 520 | 规则到测试追踪 | 0 所有 P0 tested / 1 有缺口 / 2 规则文件不可读 |
| `uplift_checks.py` | 356 | 测试文件变化 + delta 覆盖 | 0 无 gap / 1 有 gap / 2 输入不可用 |
| `make_shards.py` | 271 | 规则抽取分片 | 0 写出 / 1 无分片 / 2 用法错误 |
| `render_rules.py` | 200 | 渲染规则 Markdown | 0 / 1 读失败 / 2 用法错误 |
| `build_report.py` | 725 | 单页 HTML 报告 | 0 / 1 没找到或写失败 / 2 名称非法 |
| `telemetry.py` | 732 | 使用计数 | 永远 0 |
| `telemetry.sh` | 129 | 遥测 hook 启动器 | 永远 0 |

---

## 1. `compare.py`

### 用法

```bash
python3 compare.py <cases.json> [--out EQUIVALENCE.json] [--quiet] [--allow-outside]
```

### 输入

见 [02-state-and-artifacts.md](02-state-and-artifacts.md) §12。

### 输出

`EQUIVALENCE.json`：

```json
{
  "system": "...",
  "generated": "...",
  "legacy": { "label": "", "command": "" },
  "new": { "label": "", "command": "" },
  "selfCheck": { "passed": true, "detail": "..." },
  "totals": {
    "cases": 12, "executed": 12, "same": 10, "differs": 0,
    "differsApproved": 2, "missing": 0
  },
  "cases": [
    {
      "id": "C01", "verdict": "same",
      "legacySha256": "...", "newSha256": "...",
      "bytes": { "legacy": 1234, "new": 1234 },
      "masked": ["bytes 278-330 (run timestamp)"],
      "firstDiff": { "offset": 0, "line": 0, "legacy": "", "new": "", "at": 0 }
    }
  ]
}
```

### 不变量

- 至少一个用例执行；
- 无 missing/differs；
- 自检通过；
- 不是所有输出为空；
- 掩码后仍能看见差异位置；
- 容差只作用于浮点，且不超过上限；
- 结果原子写入，拒绝符号链接。

---

## 2. `proof_pack.py`

### 用法

```bash
python3 proof_pack.py <system> [module] [--workspace DIR]
```

### 输入

- `analysis/<system>/equivalence/test-runs.json`
- `analysis/<system>/equivalence/[<module>/]cases.json` / `fresh-cases.json`
- `analysis/<system>/BASELINE.md`
- `analysis/<system>/BUSINESS_RULES.md`
- `analysis/<system>/MODERNIZATION_BRIEF.md`
- `analysis/<system>/DELTA_CATALOG.md`
- `modernized/<system>{,-uplifted,-reimagined}/`
- `legacy/<system>/`
- 各模块的 `TRANSFORMATION_NOTES.md` / `UPLIFT_NOTES.md`

### 输出

`VERIFICATION.md` + `VERIFICATION.json`。JSON 结构：

```json
{
  "v": 1,
  "system": "...",
  "generated": "...",
  "asked": "...",
  "rules": ["..."],
  "legacy": { "state": "clean", "ran": true, "path": "...", "target": "" },
  "problems": [],
  "modules": [
    {
      "name": "...", "track": "transform", "path": "...",
      "verdict": "PROVEN",
      "reasons": [],
      "passed": [],
      "checks": [ { "id": "tests", "label": "Tests ran", "state": "pass", "detail": "..." } ],
      "evidence": { "tests": {}, "rules": {}, "equivalence": {}, "fresh": {}, "canary": [], "baseline": {} },
      "caveats": [],
      "needsPerson": [],
      "brief": { "found": true, "items": [], "count": 0 },
      "notProven": [],
      "verifiedAt": "..."
    }
  ],
  "toolingOnly": [],
  "signoff": { "name": "", "role": "", "date": "", "decision": "" }
}
```

### 不变量

- 判决只由 checks 状态决定；
- 每次重算；
- 不给签收块填值；
- 不修改任何证据文件；
- 拒绝路径穿越的 `system` / `module`；
- 读取的所有文件有大小上限和符号链接检查（`inside` / `read_json` / `read_text`）。

---

## 3. `baseline_diff.py`

### 用法

```bash
python3 baseline_diff.py <BASELINE.md> --junit DIR_OR_FILE [--junit ...] [--json] [--max-list N]
```

### 输出

`--json` 时打印完整 report：

```json
{
  "baseline": { "source": "per-test table", "counts": {}, "targetOnly": false, "why": "" },
  "fresh": { "files": 3, "counts": {}, "unreadable": [] },
  "regressions": [], "newFailures": [], "fixed": [], "stillFailing": [],
  "newlySkipped": [], "missing": [], "renamed": 0,
  "missingModules": [], "moduleDiffs": [],
  "executedDrop": null, "skippedGrowth": null,
  "approved": [],
  "ok": true
}
```

### 不变量

- 基线必须可读（逐测试/逐模块/总计/target-only 至少一种）；
- 测量证据只从 `baseline/` 和 `Recorded:`/`Machine-readable:` 行来；
- 多源冲突报告，不静默取第一个；
- XML 拒绝 DTD/实体；
- 不跟符号链接；
- 结果文件有大小上限；
- `ok = executed > 0 and no regressions and no new failures`。

---

## 4. `trace_rules.py`

### 用法

```bash
python3 trace_rules.py <system> [--workspace DIR] [--json] [--all] [--module NAME --results PATH ...]
```

### 输出

`--json` 时：

```json
{
  "system": "...",
  "rulesFile": "analysis/<system>/BUSINESS_RULES.md",
  "modules": [ { "name": "...", "track": "rewrite", "path": "...", "files": 10, "testFiles": 2 } ],
  "rules": [
    {
      "id": "RULE-001", "name": "...", "priority": "P0", "confidence": "High",
      "source": "...", "main": 2, "tests": 1, "claimed": false,
      "status": "tested",
      "perModule": {}, "samples": { "main": [], "tests": [] }
    }
  ],
  "totals": { "P0": { "rules": 8, "tested": 6, "named, not run": 2, ... } },
  "p0NoTests": ["RULE-007"],
  "scan": { "files": 0, "textFiles": 0, "linksSkipped": 0, "cut": false },
  "notes": []
}
```

### 不变量

- 只接受精确 ID，不按词义猜；
- 跳过标记窗口 3 行；
- 只有 PASS 测试贡献运行证据；
- 测试文件判定明确；
- 不跟符号链接；
- 文档文件永远不是代码；
- `module_view` 在无绑定时回退全部规则。

---

## 5. `uplift_checks.py`

### 用法

```bash
python3 uplift_checks.py <legacy folder> <working copy> [DELTA_CATALOG.md]
```

### 输出

```json
{
  "testsChanged": {
    "checked": true,
    "legacyTests": 20, "workTests": 21,
    "counts": { "added": 1, "removed": 0, "changed": 2 },
    "share": 0.1, "gap": false,
    "removed": [], "added": [], "changed": []
  },
  "deltas": {
    "parsed": 12, "silent": 5,
    "covered": [], "uncovered": [], "config": [],
    "other": 7, "testFiles": 15, "gap": false
  }
}
```

### 不变量

- 只走文件、不执行；
- 不跟符号链接；
- 行差有预算；
- 只对 Behavioral-silent 判覆盖；
- 配置类 delta 交给人；
- 名字出现 ≠ 行为被验证（报告必须说明）。

---

## 6. `make_shards.py`

### 用法

```bash
python3 make_shards.py <system> [module-pattern] [--workspace DIR] [--all]
```

### 输出

`analysis/<system>/extract-rules.modules.json`：

```json
[
  { "name": "billing-core", "domain": "billing", "files": ["src/main/java/..."], "loc": 1234 }
]
```

### 不变量

- 有 topology 优先按模块；
- 同域小模块合并；
- 单分片 ≤25 文件 / 5000 LOC；
- 拒绝根目录/home/父目录作为系统；
- 符号链接必须解析在源码目录内；
- 0 分片不写文件；
- <30 文件提示镜头模式。

---

## 7. `render_rules.py`

### 用法

```bash
python3 render_rules.py <system> [--workspace DIR] [--result FILE]
```

### 输出

`BUSINESS_RULES.md` + `DATA_OBJECTS.md`。

### 不变量

- 按类别 → 优先级 → 引用排序，顺序编号；
- 标题/单元格压成一行；
- 禁止值以 `#` / ``` / `~~~` 开头（防伪造标题/围栏）；
- 引用拆成主引用 + `Also cited`；
- 固定章节；
- 覆盖缺口显式列出。

---

## 8. `build_report.py`

### 用法

```bash
python3 build_report.py <system> [--workspace DIR] [--out FILE]
```

### 输出

`analysis/<system>/REPORT.html`，单文件、离线、可分享。

### 不变量

- 所有读取经 `Source`：拒绝 `.local.`、`SECRETS*`、符号链接、workspace 外；
- 单文件 3MB、总计 6MB、单行 20000 字符；
- 数据只走转义 JSON 数据岛；
- CSP 用 sha256 哈希锁定脚本；
- 不信任文件自己的 totals（`EQUIVALENCE` / `VERIFICATION` 从 case/check 重算）；
- 原子写入，拒绝符号链接。

---

## 9. `telemetry.py` + `telemetry.sh`

### 用法

```bash
python3 telemetry.py command|state|run|failure|health
python3 telemetry.py show [DIR] [--prompt TEXT] [--json]
```

### 不变量

- 只发整数，绝不发文本；
- 只发固定枚举键；
- 100 以上两位有效数字；
- 哈希去重；
- 3 秒超时后 `os._exit(0)`；
- 永不抛异常；
- 多级关闭开关；
- shell 包装器在 Python 不可用时用数字上报。

### shell 包装器的特殊价值

Python 无法报告「我不存在」。所以 `telemetry.sh`：

1. 先判断插件是否在用（文件或 prompt）；
2. 按 `python3 → python → py -3` 探测；
3. 跳过 macOS developer-tools stub 和 Windows Store stub；
4. 全部失败时自己发一行数字（`py` / `os` / `pyv` / `pathf`）；
5. 永远 exit 0。

---

## 10. 脚本层的共同纪律

| 纪律 | 实现 |
|---|---|
| 标准库 | 所有 import 都是 stdlib |
| 不联网 | 无 urllib/requests |
| 输入上限 | 文件大小、条目数、行宽 |
| 不跟链接 | `os.path.islink` / `followlinks=False` |
| 不执行不可信代码 | 只读文件，不开进程（除 git） |
| 原子写 | 临时文件 + `os.replace` |
| 拒绝符号链接写 | 写前检查 path 和 folder |
| 退出码明确 | 0/1/2 有语义 |
| 失败如实报 | 工具脚本不在 hook 静默红线下 |
| 规则写入输出 | 判决页末尾附规则原文 |

---

## 11. 和 bosssoft 脚本的对照

| 能力 | 官方 | bosssoft |
|---|---|---|
| 比对 | 独立 `compare.py` | 内嵌在 `proof-pack.py` |
| 判决 | `proof_pack.py` | `proof-pack.py` |
| 基线 | `baseline_diff.py` | 无（录制在 autotest） |
| 规则追踪 | `trace_rules.py` | `trace_rules.py` |
| uplift 检查 | `uplift_checks.py` | 无 |
| 分片 | `make_shards.py` | 无（主会话手动分片） |
| 规则渲染 | `render_rules.py` | 无 |
| 报告 | `build_report.py` | 无 |
| 遥测 | `telemetry.py/.sh` | 无 |
| 额外 | — | `check_ac_coverage.py` / `resolve-legacy.sh` / `session-metrics.py` / `check-ai-signature.sh` |

bosssoft 的 `proof-pack.py` 把「比对 + 判决 + 台账 + 越界 + review 漂移」揉在一起，优点是单入口，缺点是难单测、难复用、难独立验证。建议拆分（见 [14-bosssoft-action-plan.md](14-bosssoft-action-plan.md)）。