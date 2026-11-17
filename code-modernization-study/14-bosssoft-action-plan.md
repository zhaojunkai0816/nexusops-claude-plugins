# 14 · bosssoft-pcx-refactor 补全计划

> 目标：不重写现有体系，只把官方那些**可机械验证的机制**接进 bosssoft 已有的强流程。
> 每一项都给：改哪里、怎么改、验收标准、预估工作量。

---

## 0. 实施原则

1. **先堵假绿，再做体验**：判决正确性优先于面板/报告。
2. **不破坏现有产物**：新增字段/检查尽量向后兼容；历史工作区用 `--dry-run` 复核。
3. **脚本变更必须带单测**：`scripts/proof-pack.py` 目前没有单测，先建 `scripts/tests/`。
4. **所有新检查先做 warn 一轮，再切 fail**：避免历史工作区大面积误伤。
5. **每条规则写进 `VERIFICATION.md` 末尾**：保持可审计。

---

## 一、P0：判决正确性（1–3 天）

### P0-A1 单元全集 = 计划 ∪ 台账 ∪ 证据 ∪ 实际目录

**改哪里**：`scripts/proof-pack.py`

**现状**：

```python
# 单元只从 test-runs.json 的 suites / mutationChecks 来
for s in runs.get("suites", []):
    u = unit(s.get("unit", "_unassigned"))
```

**改成**：

```python
planned = set()
# 1. PLAN.md 的单元（按 | Uxx | 表格解析）
planned |= parse_plan_units(ndir / "PLAN.md")
# 2. UNITS.md 的单元
planned |= {r["unit"] for r in (units_rows or [])}
# 3. 证据账本
planned |= {s.get("unit") for s in runs.get("suites", []) if s.get("unit")}
planned |= {c.get("unit") for c in runs.get("mutationChecks", []) if c.get("unit")}
# 4. 实际构建目录（transform：modernized/<system>/*；uplift：-uplifted；reimagine：-reimagined/*）
planned |= discover_built_units(root, name)

for un in planned:
    unit(un)  # 先建空单元
```

然后：

```python
for un in planned:
    has_suite = any(s.get("unit") == un and not s.get("skippedReason") for s in runs.get("suites", []))
    if not has_suite:
        unit(un).add("NOT PROVEN", "计划内单元没有任何测试证据（suites 未登记）")
```

**注意**：

- `_workspace` 不是单元；
- 纯文档单元可以显式登记 `notApplicable` 或 `documentationOnly`；
- 实际目录发现要跳过 `evidence/`、`node_modules`、`target` 等。

**验收**：

- 造一个 `PLAN.md` 有 U99、`test-runs.json` 没有 U99 的工作区 → `proof-pack.py` 输出 U99 NOT PROVEN；
- 现有 28 单元工作区仍全 PROVEN（无回归）。

---

### P0-A2 结果文件过期检查

**改哪里**：`scripts/proof-pack.py`

**新增函数**：

```python
def newest_mtime(paths):
    newest = 0.0
    for p in paths:
        p = Path(p)
        if p.is_file():
            newest = max(newest, p.stat().st_mtime)
        elif p.is_dir():
            for f in p.rglob("*"):
                if f.is_file():
                    newest = max(newest, f.stat().st_mtime)
    return newest

def oldest_mtime(paths):
    times = []
    for p in paths:
        p = Path(p)
        if p.is_file():
            times.append(p.stat().st_mtime)
        elif p.is_dir():
            times += [f.stat().st_mtime for f in p.rglob("*") if f.is_file()]
    return min(times) if times else None

def unit_files(root, name, unit_row):
    # 从 UNITS.md 的文件集列取
    return [root / f for f in unit_row.get("files", [])]
```

在 suite 检查里：

```python
oldest = oldest_mtime(junit_paths)
code_newest = newest_mtime(unit_files(root, name, units_by_id.get(un, {})))
if oldest is not None and code_newest > oldest + 2:
    u.add("PARTLY PROVEN", f"{label}: 结果文件旧于代码（代码 {code_newest:.0f} > 结果 {oldest:.0f}）——不是干净运行")
```

**为什么 gap 不是 fail**：注释/文档改动也会更新 mtime；先 gap，报告提示重跑。

**验收**：

- 改一个单元文件 mtime，不重跑测试 → 该单元 PARTLY；
- 重跑测试后恢复 PROVEN。

---

### P0-A3 比较器自检

**改哪里**：`scripts/proof-pack.py` 的 `compare_cases`

**新增**：

```python
def apply_mask_text(text, masks):
    for m in masks or []:
        try:
            text = re.sub(m, MASK_TOKEN, text)
        except re.error:
            pass
    return text

def self_check_case(old_text, new_text, masks):
    """证明比较器能失败：翻转 legacy 一个未掩码字节，必须报不同。"""
    old_masked = apply_mask_text(old_text, masks)
    if not old_masked:
        return False, "legacy 输出为空，无法自检"
    # 找第一个未被掩码的字节（掩码后是 MASK_TOKEN，跳过其字符）
    # 简化：如果掩码后只剩 MASK_TOKEN，说明全被掩，fail
    stripped = old_masked.replace(MASK_TOKEN, "")
    if not stripped:
        return False, "掩码覆盖了全部输出"
    # 翻转第一个非掩码字符
    idx = next(i for i, ch in enumerate(old_masked) if ch != MASK_TOKEN[0])
    mutated = old_masked[:idx] + ("X" if old_masked[idx] != "X" else "Y") + old_masked[idx+1:]
    new_masked = apply_mask_text(new_text, masks)
    return mutated != new_masked, "翻转字节后仍相同"
```

在 `compare_cases` 最后：

```python
self_ok, why = self_check_case(old, new, c.get("mask"))
if not self_ok:
    rec["result"] = "differs"
    rec["reason"] = "比较器自检失败：" + why
    out["diff"] += 1
```

**更严格的自检**（可选）：

- 对 JSON 结构化比较，翻转一个标量值，必须报不同；
- 对每个用例都做，不只做第一个。

**验收**：

- `mask: [".*"]` 的用例 → NOT PROVEN；
- 正常用例自检通过，不误伤。

---

### P0-A4 fresh ≥10 且与 dev 去重

**改哪里**：`scripts/proof-pack.py`

**新增**：

```python
def fresh_stats(cases_path):
    data = read_json(cases_path) or {}
    ids = set()
    for c in data.get("cases", []):
        if c.get("input"):
            ids.add(c["input"])
        else:
            ids.add(c.get("id"))
    return len(ids), data.get("leftOut", [])

def dev_output_hashes(comp_entries):
    hashes = set()
    for entry in comp_entries:
        if "fresh" in entry.get("cases", ""):
            continue
        data = read_json(ndir / entry["cases"]) or {}
        for c in data.get("cases", []):
            p = (ndir / entry["cases"]).parent / c.get("legacy", "")
            if p.is_file():
                hashes.add(hashlib.sha256(p.read_bytes()).hexdigest())
    return hashes
```

在 comparisons 检查里：

```python
if "fresh" in comp.get("cases", ""):
    n, left_out = fresh_stats(cp)
    # 去重：legacy 输出与 dev 相同的 fresh 不计
    same_as_dev = count_fresh_same_as_dev(cp, dev_hashes)
    counted = n - same_as_dev
    if counted < 10:
        u.add("PARTLY PROVEN", f"fresh 输入仅 {counted} 条（需 ≥10；{same_as_dev} 条与 dev 输出相同已排除）")
```

**验收**：

- 3 条 fresh → PARTLY；
- 12 条但 3 条与 dev 相同 → 计 9 → PARTLY；
- 12 条全新 → PROVEN。

---

### P0-A5 空输出不算通过

**改哪里**：`scripts/proof-pack.py` 的 `compare_cases`

**新增**：

```python
rec["empty"] = (old == "" and new == "")
...
if rec["empty"]:
    rec["result"] = "differs"
    rec["reason"] = "两侧输出都为空，不能证明行为"
    out["diff"] += 1
```

**例外**：如果用例明确标记 `allowEmpty: true`（例如「删除后查询为空」），则不判失败，但仍列为 `empty` 供人看。

**验收**：

- 所有用例空文件 → NOT PROVEN；
- 单个 `allowEmpty` 用例 → 不失败。

---

### P0-A6 cases 路径与大小安全

**改哪里**：`scripts/proof-pack.py` 的 `compare_cases`

**新增**：

```python
MAX_CASE_BYTES = 256 * 1024 * 1024

def safe_case_path(base, rel):
    if not isinstance(rel, str) or not rel:
        return None, "未给路径"
    real = (base / rel).resolve()
    try:
        if os.path.commonpath([str(base.resolve()), str(real)]) != str(base.resolve()):
            return None, "路径越出 cases 目录"
    except ValueError:
        return None, "路径非法"
    if real.is_symlink():
        return None, "路径是符号链接"
    if real.is_file() and real.stat().st_size > MAX_CASE_BYTES:
        return None, "文件过大"
    return real, None
```

在 `read` 里用 `safe_case_path`。

**验收**：

- `"legacy": "../../etc/passwd"` → missing/输入错误；
- 超大文件 → 不读。

---

### P0-A7 mask 必须有理由 + 可选容差

**改哪里**：`scripts/proof-pack.py` + `references/proof-protocol.md`

**最小改动**：

- cases schema 支持 `mask: [{"regex": "...", "why": "..."}]`；
- 如果 mask 是无理由字符串，报 gap「掩码无理由」；
- 报告列出所有掩码及理由。

**容差（可选，第二阶段）**：

- `tolerance: {rel, abs, why}`；
- 用 `decimal.Decimal` 比较；
- rel ≤ 1%、abs ≤ 1e-6；
- 只作用于浮点。

**验收**：

- 无理由 mask → PARTLY；
- 容差超出上限 → 输入错误。

---

## 二、P1：规则质量与并行（3–7 天）

### P1-B1 规则引用裁判

**目标**：每条 P0 规则由独立 agent 读引用区间，确认规则确实由可执行代码体现。

**新增文件**：`.claude/agents/rule-referee.md`

```yaml
---
name: rule-referee
description: 规则引用裁判。逐条读 ANALYSIS.md 的规则引用区间，判断规则是否由可执行代码体现；只读，不写文件。
disallowedTools: Edit, Write, NotebookEdit
model: inherit
---

你是规则引用裁判。只读引用区间及其上下文，判断：
1. 引用位置是否存在；
2. 规则是否由可执行代码体现（注释/字符串不算）；
3. Given/When/Then 是否与代码一致（含舍入、顺序、边界）。

输出：
{ "rule_id": "...", "verdict": "confirmed|refuted|wrong-citation|comment-only",
  "reason": "...", "correctedSource": "path:line", "injectionSuspects": [] }
```

**改哪里**：`.claude/skills/refactor-method/references/rule-cards.md` + `/refactor-start` S3a

**流程**：

- S3a 产出 ANALYSIS 后，逐条 P0 规则调 `rule-referee`；
- `refuted` / `comment-only` 的规则移出候选，写 `REJECTED.md` 或 ANALYSIS 的「被驳回」节；
- `wrong-citation` 修正引用后重新裁判；
- 结果写 `RULE_REVIEWS.json` 的 `referee` 字段。

**验收**：

- 造一条引用不存在行的规则 → refuted/wrong-citation；
- 造一条只在注释里的规则 → comment-only；
- 正常规则 → confirmed。

---

### P1-B2 `RULE_REVIEWS.json` 台账

**新增 schema**：

```json
{
  "system": "set-labor-personnel",
  "version": 1,
  "reviews": {
    "RULE-001": {
      "referee": { "verdict": "confirmed", "reason": "..." },
      "human": { "verdict": "confirmed", "at": "2026-11-16", "note": "..." }
    }
  }
}
```

**谁写**：

- `rule-referee` 返回 referee 结论，主会话落盘；
- 门①时人逐条确认/纠正，写 human 结论；
- 下游测试生成读取：`human.verdict == "wrong"` 不做 oracle；P0 `discuss` 阻塞。

**验收**：

- `proof-pack.py` 能读 `RULE_REVIEWS.json`；
- wrong 规则不计入 P0 覆盖要求，但列为「人否定的规则」；
- discuss 规则阻塞。

---

### P1-B3 分片清单脚本

**新增**：`scripts/make_shards.py`（可参考官方）

输入：

- `ASSESSMENT.md` 的模块清单；
- 或 `docs/services/server-modules.md` 的映射；
- 或目录树。

输出：

- `.claude/refactor/<name>/SHARDS.json`：

```json
[
  { "name": "labourinfo", "files": ["..."], "loc": 1200, "domain": "..." }
]
```

**验收**：

- 分片文件集不相交；
- 单分片 ≤10 文件（项目约定）；
- 0 分片报错；
- 中断后可按 `SHARDS.json` 重跑。

---

### P1-B4 安全扫描阶段

**最小版本**：

- 新增 `.claude/agents/security-auditor.md`（可参考官方）；
- 新增 `/refactor-security <name>` 或 S7.5；
- 覆盖：
  - 凭据（grep + mask）；
  - 依赖 CVE（`mvn dependency-check` / `npm audit` / `pip-audit`）；
  - 注入（SQL/命令/模板）；
  - 认证/访问控制；
  - 输入校验。
- 输出 `SECURITY_FINDINGS.md` + `SECRETS.local.md`；
- 报告显式列覆盖缺口。

**验收**：

- 发现凭据时 `SECRETS.local.md` 被 gitignore；
- 报告不含原值；
- 每条发现 file:line + 严重度。

---

### P1-B5 单页报告

**新增**：`scripts/build_report.py`

输入：

- `.claude/refactor/<name>/` 全部产物；
- `VERIFICATION.json`；
- `evidence/test-runs.json`；
- `UNITS.md`。

输出：

- `.claude/refactor/<name>/REPORT.html`；
- 单文件、离线；
- 内容：判定汇总、单元表、P0 覆盖、证据、下一步、待人工项；
- 不信任文件 totals，从证据重算；
- 严格转义 + CSP。

**验收**：

- 改 `VERIFICATION.json` 的判定但证据不变 → 报告显示证据算出的判定；
- 报告无外部请求。

---

### P1-B6 状态行 / X-ray（轻量）

**最小版本**：

- 在 `.claude/settings.json` 加 `SessionStart` hook，输出一行状态：

```
set-labor-personnel: PROVEN 28/28 · 3 gates · next: /refactor-retro
```

- 在读取 `legacy/<system>` 文件时，把该文件的规则/引用注入 context（可用 hook 或 command 实现）。

**验收**：

- 会话开始能看到状态；
- 读老文件时模型知道已有规则。

---

## 三、P2：体验与扩展（按需）

### P2-C1 `refactor-init` 命令

补 `.claude/commands/refactor-init.md`：

- 幂等创建 `.claude/rules/refactoring.md` / `verification-gates.md` / `refactor-method` skill / `refactor.yaml` 模板；
- 已存在则只补缺；
- 不覆盖用户修改。

或删掉 `refactor-start.md` 末尾的引用。

### P2-C2 topology 落盘

如果报告/面板需要离线地图：

- 从 CRG 导出 `topology.json`；
- 或写一个简单的模块/依赖导出脚本。

### P2-C3 portfolio 评估

如果要做 73 模块全量排序：

- 每个模块一个 survey（规模/依赖/测试/风险）；
- 统一公式；
- 输出 `portfolio.html`。

### P2-C4 规则合并

如果规则数增长：

- 在 S3b 后加「同行为合并」步骤；
- 保留最高优先级、最低置信度、所有缺陷/SME 问题；
- 被折叠规则记录。

### P2-C5 指标自动化

从状态文件汇总：

- 各阶段耗时；
- 规则数/P0 数；
- 门次数；
- 返工轮次；
- 写 `REFRESH.md`。

---

## 四、脚本级改造清单（可直接照做）

### 4.1 `scripts/proof-pack.py`

| 改动 | 位置 | 验收 |
|---|---|---|
| 单元全集 | `main()` 开头 | 计划单元无证据 → NOT PROVEN |
| 结果过期 | suite 检查 | 改 mtime → PARTLY |
| 比较器自检 | `compare_cases` | 全掩码 → NOT PROVEN |
| fresh ≥10 | comparisons | 3 条 → PARTLY |
| 空输出 | `compare_cases` | 全空 → NOT PROVEN |
| 路径安全 | `compare_cases` | `../` → 错误 |
| 大小上限 | `read` | 超大 → 不读 |
| mask why | `compare_cases` | 无理由 → PARTLY |
| JSON 输出 schema | 输出 | 报告可消费 |

### 4.2 `scripts/trace_rules.py`

| 改动 | 验收 |
|---|---|
| hostile 输入上限 | 10 万字符 <1s |
| 规则 schema 校验 | 缺字段不崩 |
| 输出 include 未匹配规则 | 报告可列缺口 |
| 支持 `RULE_REVIEWS.json` | wrong 规则标记 |

### 4.3 新增 `scripts/tests/`

至少覆盖：

- suite 0 执行 → NOT PROVEN；
- suite 有失败 → NOT PROVEN；
- 缺变异 → PARTLY；
- 变异没红 → NOT PROVEN；
- 未批准差异 → NOT PROVEN；
- 全空输出 → NOT PROVEN；
- 老仓脏 → NOT PROVEN；
- HEAD 变化 → NOT PROVEN；
- 漂移 → NOT PROVEN；
- review 漂移 → PARTLY；
- 计划单元无证据 → NOT PROVEN；
- fresh <10 → PARTLY；
- mask 全覆盖 → NOT PROVEN；
- `../` 路径 → 错误。

---

## 五、落地顺序与里程碑

### 第 1 周：堵假绿

- P0-A2 结果过期；
- P0-A3 比较器自检；
- P0-A5 空输出；
- P0-A6 路径安全；
- 加 5 个单测。

**里程碑**：现有 8 个工作区 `--dry-run` 复核，判定不出现大面积下降；新增反例测试全过。

### 第 2 周：补单元与 fresh

- P0-A1 单元全集；
- P0-A4 fresh ≥10；
- P0-A7 mask why；
- 加 4 个单测。

**里程碑**：造 3 个反例工作区（漏单元、少 fresh、全掩码），全部按预期降档。

### 第 3–4 周：规则质量

- P1-B1 规则裁判 agent；
- P1-B2 RULE_REVIEWS；
- P1-B3 分片脚本；
- 更新 rule-cards / gate-criteria / proof-protocol。

**里程碑**：一个模块（如 set-labor-personnel）重新跑 S3a，裁判驳回至少一条注释规则；门①能用台账逐条确认。

### 第 5 周：安全与报告

- P1-B4 安全扫描；
- P1-B5 单页报告。

**里程碑**：报告可给领导看；凭据隔离验证通过。

### 之后：体验

- P1-B6 状态行/X-ray；
- P2 各项按需。

---

## 六、风险与回滚

| 风险 | 缓解 |
|---|---|
| 新检查导致历史工作区大面积降档 | 先 `--dry-run` 统计；新增检查先 warn 一轮；提供 `--legacy` 开关 |
| mtime 在容器/git checkout 不可靠 | 先用 git 提交时间兜底；或只在同一文件系统内比较 |
| fresh ≥10 对小模块过严 | 允许 `freshNotApplicable` + 理由，但降 PARTLY |
| 规则裁判增加成本 | 只对 P0 做；P1/P2 抽样 |
| 报告暴露敏感数据 | 凭据隔离 + 掩码 + CSP |
| 安全扫描误报多 | 先 refuter 再报告；覆盖缺口显式 |

---

## 七、最终验收清单

- [ ] `proof-pack.py --dry-run` 在全部现有工作区可跑，判定不无故下降。
- [ ] 新增反例测试 ≥12 条，全部按预期降档。
- [ ] 计划单元无证据 → NOT PROVEN。
- [ ] 结果旧于代码 → PARTLY。
- [ ] 全掩码 → NOT PROVEN。
- [ ] 全空输出 → NOT PROVEN。
- [ ] fresh <10 → PARTLY。
- [ ] `../` 路径 → 输入错误。
- [ ] 每条 P0 规则有裁判结论。
- [ ] 人能逐条确认/否定规则（RULE_REVIEWS）。
- [ ] 安全扫描有覆盖缺口节。
- [ ] 报告从证据重算判定。
- [ ] `refactor-init` 悬空引用被修复或删除。

---

## 八、一句话

**bosssoft 不需要变成官方插件；它需要把官方那套「脚本能重新算出结论」的机制，接在自己的业务深度上。**


先做 P0 的 7 项，收益最大；P1 的规则裁判和安全扫描决定长期质量；P2 是体验。
