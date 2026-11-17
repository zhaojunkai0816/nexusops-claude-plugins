# 02 · 状态模型与产物契约

> 对应源码：`commands/*.md`、`hooks/reader/*.ts`、`scripts/proof_pack.py`、`scripts/compare.py`

---

## 1. 目录模型

```
workspace/
├── legacy/<system>/                     只读：旧代码本体或符号链接
│   └── （--source 只建链接，不复制）
├── analysis/<system>/                   分析、决策、证明（可提交）
│   ├── INTENT.md
│   ├── PREFLIGHT.md
│   ├── ASSESSMENT.md
│   ├── ARCHITECTURE.mmd
│   ├── topology.json
│   ├── TOPOLOGY.html
│   ├── call-graph.mmd / data-lineage.mmd / critical-path.mmd
│   ├── BUSINESS_RULES.md
│   ├── DATA_OBJECTS.md
│   ├── RULE_REVIEWS.json / RULE_REVIEWS.md
│   ├── MODERNIZATION_BRIEF.md
│   ├── DELTA_CATALOG.md
│   ├── BASELINE.md
│   ├── PLAYBOOK.md
│   ├── AI_NATIVE_SPEC.md
│   ├── REIMAGINED_ARCHITECTURE.md
│   ├── SECURITY_FINDINGS.md
│   ├── SECRETS.local.md                 gitignore
│   ├── security_remediation.patch
│   ├── security_remediation.local.patch gitignore
│   ├── equivalence/
│   │   ├── cases.json
│   │   ├── fresh-cases.json
│   │   ├── test-runs.json
│   │   ├── legacy/ new/ fresh/
│   │   └── <module>/cases.json ...
│   ├── EQUIVALENCE.json
│   ├── FRESH_EQUIVALENCE.json
│   ├── VERIFICATION.md
│   ├── VERIFICATION.json
│   ├── REPORT.html
│   └── baseline/                        旧版本自身的结果文件（uplift）
└── modernized/
    ├── <system>/<module>/               transform
    ├── <system>-uplifted/               uplift 工作副本（自带 git 历史）
    └── <system>-reimagined/<service>/   reimagine
```

### 1.1 三条硬约定

1. **`legacy/` 零写入**：所有命令声明只读；preflight 检查权限规则；proof_pack 用 mtime 证明未被改。
2. **分析产物可提交**：`analysis/` 是团队资产；`SECRETS.local.md`、`*.local.patch` 除外。
3. **`modernized/` 可独立审查**：transform 一模块一目录；uplift 整份副本带自己的 git 历史；reimagine 一服务一目录。

---

## 2. `INTENT.md`：只问一次

由前门 `modernize` 写入。作用：**后续所有命令的目标真相源**。

典型内容：

```markdown
# Intent — billing

Goal: uplift
From: Java 8 with Spring 4
To: Java 21 with Spring Boot 3
What must stay true:
- The old system keeps running during the move
- Behavior must match exactly, including known quirks
- A security review comes first
Date: 2026-11-16
```

下游用法：

- `brief` 从 intent 取目标栈，**绝不覆盖成猜测**；
- `verify` 从 intent 的「必须保持什么」决定是否尝试畸形输入；
- 面板从 intent 读 `goal`，并生成遥测里的 `goal` 编号。

---

## 3. `PREFLIGHT.md`：环境与人的答案

两个下游最依赖的部分必须放最前：

### 3.1 Answers（五个人工答案，逐字）

| 问题 | 为什么重要 |
|---|---|
| 这是完整系统还是一部分？ | 决定 inbound 消费者是否需要显式决策 |
| 能否本地 restore/build/test？ | 决定等价性能否双跑 |
| 有没有自研构建/依赖设施？ | 决定迁移会不会在构建系统上翻车 |
| 以前有人试过吗？为什么失败？ | 避免重复踩坑 |
| 什么不能动？ | 决定共享节点/冻结分支/生成代码的边界 |

### 3.2 Check 6：范围边界

- **outbound**：内部依赖外部什么（map 看不到，必须列）；
- **inbound**：外部依赖内部什么（爆炸半径，必须逐个决策：保持双兼容 / 扩大范围 / 计划断裂）。

### 3.3 其它检查

Check 1 技术栈指纹、Check 2 分析工具链、Check 3 构建工具链实测（Level 1 单文件语法编译、Level 2 一个小项目完整 restore+build）、Check 4 源码完整性、Check 5 可选上下文、Check 7 源码防改是否被权限规则强制。

---

## 4. `topology.json`：机器可读的系统结构

由 `modernize-map` 产出，`extract-rules` / 面板 / 报告都消费它。

```json
{
  "system": "carddemo",
  "root": {
    "id": "sys", "name": "carddemo", "kind": "system",
    "children": [
      { "id": "dom:interest", "name": "Interest", "kind": "domain",
        "children": [
          { "id": "INT-CALC", "name": "INT-CALC", "kind": "module",
            "language": "cobol", "loc": 1234, "file": "src/INT-CALC.cbl" }
        ] },
      { "id": "dom:data", "name": "Data stores", "kind": "domain",
        "children": [ { "id": "ds:ACCT", "name": "ACCT", "kind": "datastore" } ] }
    ]
  },
  "edges": [
    { "source": "INT-CALC", "target": "ds:ACCT", "kind": "read" }
  ],
  "entryPoints": ["INT-CALC"],
  "deadEnds": [],
  "observations": ["..."],
  "flows": [
    { "name": "Monthly interest posting", "persona": "account holder",
      "description": "Interest is posted monthly.",
      "steps": [ { "label": "Batch runs", "nodes": ["INT-CALC"] } ] }
  ]
}
```

### 4.1 schema 不变量

| 字段 | 不变量 | 违反后果 |
|---|---|---|
| 叶子 `id` | 全树唯一 | 边解析错误 |
| 叶子 `file` | 只能是自己的源文件；构建模块给目录；**两个叶子不能同位置** | `extract-rules` 分片重叠，规则重复 |
| `edges` | 两端都必须是叶子 id | 面板/报告丢弃 |
| `datastore` id | 逻辑标识（DD/表名），最多 host:port；URL/DSN 去掉 userinfo 和凭据参数 | 凭据进入提交文件 |
| `deadEnds` | 只有在所有入口/边类型入图后才允许标记 | 误把动态调用目标当死代码 |
| `flows` | 2–4 条，persona 是「体验者」不是「维护者」 | 业务走查无人能读 |

### 4.2 大项目分块

> 2000 源文件或 50 万行以上，按域/顶层目录分块写 `analysis/<system>/map/<chunk>.json`，每块只写自己发起的边；未解析的跨块边变 observation。重跑跳过已存在块，最后合并。

---

## 5. `BUSINESS_RULES.md`：可人工核对的规则卡

固定格式（下游按这个解析）：

```markdown
### RULE-001: Monthly interest on a positive balance
**Category:** Calculation
**Priority:** P0
**Source:** `app/cbl/INT-CALC.cbl:120-148`
**Plain English:** Interest is charged monthly on the average daily balance.
**Specification:**
  Given an account with balance $1,250.00 and APR 18.5%
  When the monthly interest batch runs
  Then the interest charged is $19.27
**Parameters:** APR 18.5%; rounding half-up to cents
**Edge cases handled:** zero balance; negative balance
**Suspected defect:** none
**Confidence:** High
```

### 5.1 为什么格式必须固定

- `### RULE-NNN: <name>` 是 `trace_rules.py` / 面板 / 报告的锚点；
- `**Source:**` 只允许一个 `path:line-range`，多条位置放 `**Also cited:**`；
- `Priority` 决定是否进入行为契约；
- `Confidence < High` 必须带 SME 问题，否则 `review` 无法问。

### 5.2 P0 判据

系统核心目的依赖它，或错了代价高/不可逆：

- 动钱；
- 法规/合规；
- 数据完整性；
- 安全/人身安全；
- 系统存在的核心计算/决策。

### 5.3 规则合并

同一行为在多处实现（C / C++ 双版本、定点/浮点变体、包装函数重复公式）→ 一条规则 + `**Also cited:**` 多个位置，而不是多条。合并时保留：

- 最高优先级；
- 最低置信度；
- 所有疑似缺陷；
- 所有 SME 问题。

被折叠的规则逐个记录进 `foldedRules`，不能无声消失。

---

## 6. `RULE_REVIEWS.json`：人工复核台账

```json
{
  "system": "billing",
  "version": 1,
  "reviews": {
    "RULE-004": {
      "verdict": "confirmed",
      "at": "2026-11-16T10:00:00Z",
      "title": "Interest rounding",
      "note": "Truncation is intended for legacy contracts"
    }
  }
}
```

### 6.1 双写者协议

两个写者：

- `modernize-review` command（弹窗，无面板也能用）；
- 面板的 review deck（`/modernize-review-pane`）。

[review/ledger.ts](../docs/references/claude-plugins-official/plugins/code-modernization/hooks/review/ledger.ts) 的合并协议：

1. 写前重读磁盘；
2. 本会话的决策叠加上去；
3. 别的写者新增的条目保留；
4. 本会话没写的备注保留；
5. 拒绝 `__proto__` / `constructor` / `prototype` 键；
6. 备注限 500 字，标题限 120 字，条目限 5000 条。

### 6.2 下游语义

| verdict | 下游行为 |
|---|---|
| `confirmed` | 视为人确认过；可进行为契约 |
| `wrong` | 不作为测试 oracle；brief 列为开放问题；相关阶段阻塞 |
| `discuss` | 未解决；P0 时阻塞构建命令 |
| 无条目 | 未复核；按 flagged 规则处理 |

---

## 7. `MODERNIZATION_BRIEF.md`：可批准的计划

固定八节：

1. Objective
2. Target Architecture（C4 Container + 组件映射表）
3. Phased Sequence（3–6 阶段，固定格式）
4. Business Walkthroughs（persona flow → 模块 → 阶段）
5. Behavior Contract（P0 规则）
6. Validation Strategy
7. Open Questions
8. Approval Block

### 7.1 阶段格式（脚本和面板要解析）

```markdown
#### Phase 1 — Pilot: interest calculation
Command: /code-modernization:modernize-transform
Modules: INT-CALC, INT-POST
Scale: M
Risk: high; rounding differs across compilers; mitigate with tolerance
Entry criteria:
- [ ] BASELINE.md recorded
- [ ] pilot playbook approved
Exit criteria:
- [ ] All P0 rules in Phase 1 proven equivalent
```

### 7.2 三个关键约束

- **Scale 是 T 恤尺寸，不是工期**；禁止人月/周/日期。
- **判据是可检查条件，不是状态声明**；构建命令只能打勾/加注，不能改写。
- **Phase 1 必须是 pilot**；brief 是假设，试点后重写是正常路径。

### 7.3 审批块

```markdown
Approved by: ________________  Date: __________
Approval covers: Phase 1 only | Full plan
```

[hooks/sign.ts](../docs/references/claude-plugins-official/plugins/code-modernization/hooks/sign.ts) 支持四种形态：单行/多行、复选框/文字。只填审批块，不改其他内容。

---

## 8. `DELTA_CATALOG.md`：uplift 的驱动产物

每条 delta 一张卡：

```markdown
### D-001: javax.* → jakarta.*
**Category:** API-removed
**Where this code hits it:** `src/main/java/.../Foo.java:12` (59 sites)
**Source → Target:** javax.servlet.* → jakarta.servlet.*
**Fix class:** Mechanical
**Blast radius:** 10 files, cross-module
**Suggested fix:** OpenRewrite recipe
**Test note:** —
**Confidence:** High
```

四个类别：API 移除 / 静默行为 / 项目系统 / 依赖。每条标 Mechanical 或 Judgment。

**静默行为类**必须给「改之前要写的特征化测试」；这类不会编译失败，只能靠测试发现。

---

## 9. `BASELINE.md`：uplift 的 oracle

支持多种写法（[baseline_diff.py](../docs/references/claude-plugins-official/plugins/code-modernization/scripts/baseline_diff.py) 解析）：

```markdown
| Test | Result |
|---|---|
| com.acme.CalcTest#roundsHalfUp | PASS |
| com.acme.CalcTest#handlesZero | FAIL |
```

或逐模块表：

```markdown
| Module | Pass | Fail | Error | Skip |
|---|---|---|---|---|
| billing-core | 945 | 1 | 0 | 3 |
```

或总计表：

```markdown
| Executed | 946 |
| Passed | 945 |
| Failed | 1 |
```

旧版本无法运行时写一行：

```markdown
target-only: the .NET Framework runtime is not available on Linux
```

### 9.1 「测量」vs「手打」

脚本只在两处找测量证据：

1. `analysis/<system>/baseline/` 目录；
2. `BASELINE.md` 中 `Recorded:` / `Machine-readable:` 开头的行。

证据类型：JUnit/TRX XML、逐测试 JSON、已知 runner 的原始日志。

只有计数的表/JSON 被忽略；多个证据源冲突 → 报告冲突，不取第一个；手打表与测量不一致 → 不可信。

---

## 10. `PLAYBOOK.md`：uplift 最有价值的产物

由 pilot 一个单元后写出。内容：

- 单单元的有序编辑步骤；
- 每个错误及解决方式；
- 必须**发现**的环境事实（真实工具链版本、依赖二进制怎么解析、哪个共享配置管构建）；
- 证明单元完成的精确构建命令。

写作对象：**没读过这次对话的工程师**——因为 fan-out agent 就是这个人。

---

## 11. `equivalence/test-runs.json`：证据账本

```json
{
  "date": "2026-11-16",
  "legacy": { "ran": true, "how": "recorded against a local test env", "why": "" },
  "leftOut": ["F17: the legacy loader refused it (duplicate keys)"],
  "suites": [
    {
      "module": "billing-core",
      "name": "unit tests",
      "command": "mvn test",
      "junit": ["modernized/billing/billing-core/target/surefire-reports"],
      "log": ["analysis/billing/equivalence/unit.test-output.txt"],
      "skippedReason": "",
      "note": ""
    }
  ],
  "canaries": [
    {
      "module": "billing-core",
      "change": "rounding mode HALF_UP → HALF_DOWN",
      "junit": ["analysis/billing/equivalence/canary/billing-core"],
      "log": []
    }
  ]
}
```

### 11.1 铁律

- `junit` 或 `log` 必须给至少一个；脚本解析不到 = 没证据；
- **不许手打计数**：`executed` / `failed` / `skipped` 字段仅作声明，文件解析结果优先；
- `legacy.ran=false` 必须给 `why`；证明封顶 PARTLY；
- 结果文件必须比代码新，否则不是干净运行。

---

## 12. `cases.json` / `fresh-cases.json`：对比用例

```json
{
  "system": "billing",
  "legacy": { "label": "Java 8", "command": "..." },
  "new": { "label": "Java 21", "command": "..." },
  "cases": [
    {
      "id": "C01",
      "title": "Interest posting, normal account",
      "legacy": "out/legacy/C01.out",
      "new": "out/new/C01.out",
      "mask": [
        { "bytes": "278-330", "why": "run timestamp" },
        { "regex": "\\d{4}-\\d{2}-\\d{2}T\\d{2}:\\d{2}:\\d{2}" }
      ],
      "tolerance": { "rel": 1e-9, "abs": 0, "why": "last-digit rounding" },
      "approvedDifference": "person accepted: message text shortened",
      "note": ""
    }
  ],
  "approvedInputs": { "F23": "person approved this input class" },
  "leftOut": ["F17: legacy refused (duplicate keys)"]
}
```

### 12.1 对比规则

- `same`：掩码后逐字节一致；
- `differs`：有差异；第一个人批准的记 `differs-approved`；
- `missing`：文件缺失/不可读/路径越界 —— **永不算通过**；
- 自检：翻转 legacy 输出一个字节，比较器必须报不同；
- 容差：只作用于带小数点/指数的数字；整数、`1.2.3` 必须完全一致；rel > 1%、abs > 1e-6 拒绝；
- 所有输出为空 → 不通过（不能拿空文件自证）。

---

## 13. `VERIFICATION.md` / `VERIFICATION.json`：唯一判决

由 [proof_pack.py](../docs/references/claude-plugins-official/plugins/code-modernization/scripts/proof_pack.py) 写。模块判决：

- `PROVEN`：九项检查全 pass；
- `PARTLY PROVEN`：无 fail 但有 gap；
- `NOT PROVEN`：任一 fail。

每个模块记录：

- `checks`：每项 pass/gap/fail/na + 详情；
- `evidence`：测试计数、规则表、对比汇总、基线、canary、源码检查；
- `caveats`：证据声明与文件不符的地方；
- `needsPerson`：需要人决定的测试差异、配置 delta、证据冲突；
- `brief`：未打勾的退出判据/开放问题；
- `notProven`：「这不能证明什么」清单；
- `verifiedAt`：时间戳。

`VERIFICATION.json` 被报告页**重新核算**：如果文件写的判决与 checks 不符，页面显示按 checks 算出的结果，并列出问题（[build_report.py:383](../docs/references/claude-plugins-official/plugins/code-modernization/scripts/build_report.py#L383)）。

---

## 14. 产物之间的依赖图

```
INTENT ───────────────┐
PREFLIGHT ────────────┤
ASSESSMENT ───────────┤
topology.json ────────┼──► BUSINESS_RULES ──► RULE_REVIEWS ──► BRIEF ──► build
                      │                                             │
DELTA_CATALOG ────────┤                                             ▼
BASELINE ─────────────┘                                    test-runs / cases
                                                                     │
                                                                     ▼
                                                             EQUIVALENCE.json
                                                                     │
                                                                     ▼
                                                             VERIFICATION.json
                                                                     │
                                                                     ▼
                                                               REPORT.html
```

**每条箭头都对应一个脚本或一个命令的消费关系**，不是概念图。理解这张图，就理解了插件为什么能断点续跑、换人接手、机器判决。

---

## 15. 给 bosssoft 的启示

bosssoft 的 `.claude/refactor/<name>/` 已经有类似结构（INTENT / ASSESSMENT / ANALYSIS / PLAN / UNITS / VERIFICATION / evidence），且更贴合业务。缺的是：

- 产物 **schema 的机器可读性**（ANALYSIS 是自由 markdown，脚本靠正则；官方用固定规则卡 + 裁判）；
- 产物 **相互关系的不变量**（官方 `topology.json` 有明确的叶子/边/位置约束）；
- 产物 **被脚本重新核算** 的机制（官方报告页不信任文件自己的 totals）。

详见 [13-bosssoft-gap-analysis.md](13-bosssoft-gap-analysis.md)。