# 06 · 证明体系：判决是怎么算出来的

> 对应源码：
> [compare.py](../docs/references/claude-plugins-official/plugins/code-modernization/scripts/compare.py)、
> [proof_pack.py](../docs/references/claude-plugins-official/plugins/code-modernization/scripts/proof_pack.py)、
> [baseline_diff.py](../docs/references/claude-plugins-official/plugins/code-modernization/scripts/baseline_diff.py)、
> [trace_rules.py](../docs/references/claude-plugins-official/plugins/code-modernization/scripts/trace_rules.py)、
> [uplift_checks.py](../docs/references/claude-plugins-official/plugins/code-modernization/scripts/uplift_checks.py)

这一篇是整个插件最值得反复读的部分。它回答一个问题：

> 凭什么说「新代码和老代码做同一件事」？

答案不是「模型说通过了」，而是五个脚本的固定规则。

---

## 1. 判决代数

### 1.1 三种状态，不是通过/失败

| 判定 | 定义 | 含义 |
|---|---|---|
| `PROVEN` | 所有检查 pass 或 na | 证据齐全且全过 |
| `PARTLY PROVEN` | 无 fail，但至少一个 gap | 没有硬伤，但某项证据缺失/不可得 |
| `NOT PROVEN` | 任一 fail | 有硬伤 |

### 1.2 优先级

```
任一 fail → NOT PROVEN
否则任一 gap → PARTLY PROVEN
否则 → PROVEN
```

实现见 [proof_pack.py:828](../docs/references/claude-plugins-official/plugins/code-modernization/scripts/proof_pack.py#L828)：

```python
"verdict": "NOT PROVEN" if "fail" in states
           else "PARTLY PROVEN" if "gap" in states
           else "PROVEN"
```

### 1.3 每个检查的状态语义

| 状态 | 含义 | 典型例子 |
|---|---|---|
| `pass` | 证据存在且满足规则 | 结果文件解析出 213 个测试、0 失败 |
| `gap` | 没有失败，但证据不足/不可得 | 手打计数、canary 只有声明、legacy 不能跑 |
| `fail` | 有明确反证 | 测试失败、差异未批准、canary 没红 |
| `na` | 这项检查对该 track 不适用 | uplift 不追业务规则 |

### 1.4 每次重算，不继承

脚本不读上一次的 `VERIFICATION.json` 作为输入。每次从当前证据文件重算。原因：证据可能变（测试重跑、代码改动、基线更新），继承会让旧结论污染新判断。

---

## 2. `compare.py`：字节级裁判

### 2.1 输入 schema

```json
{
  "system": "carddemo",
  "legacy": { "label": "COBOL, GnuCOBOL 3.2", "command": "..." },
  "new": { "label": "Java 17", "command": "..." },
  "tolerance": { "rel": 1e-9, "abs": 0, "why": "..." },
  "approvedInputs": { "F23": "why a person approved this input" },
  "cases": [
    {
      "id": "C01",
      "title": "Interest posting, normal account",
      "input": "I01",
      "legacy": "out/legacy/C01.out",
      "new": "out/new/C01.out",
      "mask": [
        { "bytes": "278-330", "why": "run timestamp" },
        { "regex": "\\d{4}-\\d{2}-\\d{2}[ T]\\d{2}:\\d{2}:\\d{2}", "why": "timestamp" }
      ],
      "approvedDifference": "person accepted: message text shortened",
      "note": ""
    }
  ]
}
```

### 2.2 掩码算法

1. 每个 mask 生成 `(start, end)` 区间：
   - `bytes` 是 0-based inclusive；
   - `regex` 在 latin-1 解码后的文本上跑。
2. 合并重叠区间。
3. 两侧都把每个区间替换成同一个固定标记 `MARK = b"\x00<MASK>\x00"`。
4. 记录 `cuts` 映射，把掩码后偏移映射回文件偏移用于报告。

**为什么用同一个标记**：掩码不会隐藏差异位置；变长匹配也能比较相等。

**为什么记录 cuts**：报告要说「第 1234 字节不同」，而不是「掩码后第 1200 字节」。

### 2.3 浮点容差

只允许**带小数点或指数**的数字不同；整数、`1.2.3` 点分标识符必须完全一致。

```python
NUMBER = re.compile(rb"(?P<dotted>\d+(?:\.\d+){2,})|(?P<num>[-+]?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][-+]?\d+)?)")
```

比较用 `decimal.Decimal`，不是 double：

```python
x, y = decimal.Decimal(xa.decode("ascii")), decimal.Decimal(xb.decode("ascii"))
scale, diff = max(abs(x), abs(y)), abs(x - y)
if diff > max(allow_abs, allow_rel * scale):
    return False, sa
```

上限：

- `rel > 1%` 拒绝——那是不同结果，不是舍入；
- `abs > 1e-6` 拒绝；
- 必须写 `why`。

**为什么用 Decimal**：double 的精度盲区会让两个明显不同的十进制数在容差内相等；Decimal 按字面值比较。

### 2.4 自检：证明比较器能失败

这是 `compare.py` 最关键的设计。流程：

1. 对每个有内容的 legacy 输出，找出未被掩码的自由区间；
2. 取三个位置：第一个自由字节、最后一个自由字节、最大自由区间中点；
3. 翻转一个字节（`data[p] ^ 1`）；
4. 比较器必须报告「不同」；
5. 如果有容差，还要对每个采样浮点数的首位数字做同样翻转，必须仍被报告不同。

实现：

```python
def self_check(items):
    for cid, data, masks, tol in items:
        ...
        caught = any(differs_under(flip(p), data, masks, tol) for p in spots)
        if tol and caught:
            for m in list(NUMBER.finditer(data[:1 << 20]))[:200]:
                token = m.group("num")
                if token is None or not is_float(token) or not any(a <= m.start() < b for a, b in free):
                    continue
                at = m.start() + next(i for i, c in enumerate(token) if 48 <= c <= 57)
                if not differs_under(flip(at), data, masks, tol):
                    caught = False
                    break
        if not caught:
            return False, "case %s: a one-byte change to the legacy output was not reported as different"
```

**它防什么**：

| 攻击 | 自检如何拦 |
|---|---|
| 掩码覆盖了整个输出 | 没有自由字节 → 报「masks hide every byte」 |
| 容差太松，任何数字都算同 | 翻转数字首位仍被判同 → 失败 |
| 比较器逻辑 bug 导致永远 same | 翻转字节仍 same → 失败 |
| 空文件 | 没有可测字节 → 不适用；另有「所有输出为空」规则 |

### 2.5 批准差异

只有人能批准：

- 单条：`approvedDifference`；
- 按输入类：`approvedInputs`（`input` 标签共享）；
- 必须有理由；
- 批准后 verdict = `differs-approved`，**仍列出为差异**。

实现：

```python
rec["approvedDifference"] = clip(
  case.get("approvedDifference") or (approved_inputs or {}).get(str(case.get("input", "")), ""), 500
)
...
if rec["approvedDifference"].strip():
    rec["verdict"] = "differs-approved"
    rec["reason"] += " A person approved this difference: %s" % clip(...)
```

### 2.6 裁决

```python
def verdict_of(result):
    if t["executed"] == 0: return "no case executed"
    if t["missing"] or t["differs"]: return "... differ / missing"
    if result["selfCheck"]["passed"] is False: return "the self-check failed"
    if all(r.get("empty") for r in result["cases"] if r["verdict"] != "missing"):
        return "every compared output was empty"
    return None
```

四个独立失败条件，任何一个都足以 NOT PROVEN。

### 2.7 路径安全

- 路径相对 cases 文件所在目录；
- 默认禁止离开该目录（`os.path.commonpath` 校验）；
- `--allow-outside` 显式放开；
- 拒绝通过符号链接写结果（`write_atomic` 检查 path 和 folder）；
- 原子写入（临时文件 + `os.replace`）。

### 2.8 退出码

| 码 | 含义 |
|---|---|
| 0 | 至少一个用例执行、无 missing/differs、自检通过、不是全空 |
| 1 | 有失败/差异/缺失/自检失败/全空/0 执行 |
| 2 | 输入不可用（JSON 坏、路径非法、重复 id） |

---

## 3. `proof_pack.py`：最终判决

### 3.1 九项检查

| # | 检查 | pass | gap | fail |
|---|---|---|---|---|
| 1 | Tests ran | 干净运行、≥1 执行、0 失败、无无理由跳过、结果文件比代码新、计数来自解析 | 手打计数 / 无理由跳过 / 结果过期 / 无结果文件 | 0 执行 / 有失败 |
| 2 | Rules traced | 每条 P0 有「运行且通过」的测试背书 | 无规则卡 / 无测试结果 / 部分未背书 | 不适用（trace 缺口是 gap 不是 fail） |
| 3 | Same behavior | 开发用例重新判决：≥1 执行、无差异/缺失；uplift 可有基线对比 | 无用例 / EQUIVALENCE 有但 cases 缺失 | 差异/缺失 |
| 4 | Fresh inputs | ≥10 个新输入、非空、与开发用例不同、无差异 | <10 / 没做 / legacy 不能跑 | 有差异/缺失/自检失败 |
| 5 | Canary | 自己的结果文件/日志显示额外失败 | 只有声明 / 没做 | 改了但没红 |
| 6 | Source untouched | 无文件比 PREFLIGHT.md 新 | 无法走访 / 有文件更新 | — |
| 7 | Baseline measured | 测量证据存在且与手打表一致 | 手打 / 冲突 / 不一致 | — |
| 8 | Tests kept | 无删除、变更 ≤25%、旧树有测试 | 无法比较 / 有删除 / >25% | — |
| 9 | Deltas covered | 每条静默 delta 有测试命名站点 | 缺 catalog / 有未覆盖 / 配置类 | — |

### 3.2 证据层级

```
解析过的 JUnit/TRX XML  >  原始 runner 日志  >  命令手打计数
```

规则：

- 只有 XML 能逐测试列出，所以只有 XML 能证明某条规则的测试真的跑了；
- 日志只能给计数，能证明「有测试跑过」，不能证明「哪条测试跑过」；
- 手打计数永远不能到 PROVEN，最多 gap。

实现见 `suite_evidence`：先读 `junit`，再读 `log`，最后才用 `suite["executed"]`。

### 3.3 结果过期检查

```python
g["stale"] = oldest is not None and code_mtime(subject["path"]) > oldest + 2
```

- `oldest` 是所有结果文件里最旧的 mtime；
- `code_mtime` 是模块代码最新 mtime；
- 代码比结果新 → 结果不是当前代码的运行 → gap。

**为什么是 gap 不是 fail**：可能只是改了注释/文档；但需要人确认。实际上注释也算代码文件 mtime，所以这条会偏严格。

### 3.4 P0 规则追踪

`trace_rules.py` 的核心：

- 规则卡解析（`### RULE-NNN` 或表格行）；
- 提及识别：`RULE-017`、`RULE_017`、`rule017`、`Rule017`、简写；
- 跳过标记：`@Disabled`、`@Ignore`、`skip`、`pending`、`todo`、`xit` 等，自身行或上三行；
- 测试文件分类：目录名或文件名模式；
- `run_evidence`：只有 PASS 的测试才贡献；
- 类名/方法名匹配：`class_keys` 归一化；
- 状态：`tested` > `named, not run` > `code only` > `claimed only` > `none`。

关键点：

> **规则名匹配 ≠ 条款覆盖。** 含「或 / 默认 / 兜底 / 回退」的 P0 规则必须拆子条款，每个子条款单独有背书测试。只让一条测试命名父规则不满足。

### 3.5 tooling-only 分类

一个 built 目录如果只有测试代码 + 构建文件（parity harness），不算模块：

- 列在 `toolingOnly`；
- 不判决、不计入总数；
- 但它的测试仍可参与规则追踪（因为测试文件可能命名规则）。

实现 `trace_rules.tooling_only`：至少一个测试文件、没有 main 代码、没有无法识别的文件。

### 3.6 等待人

以下永不自动完成：

- brief 里未打勾的退出判据；
- brief 的开放问题；
- 需要人决定的测试差异；
- 配置/构建文件上的静默 delta；
- 证据冲突；
- 签收块。

实现 `brief_items` + `person` 列表 + `needsPerson`。

### 3.7 这不能证明什么

每个模块单独生成 `notProven`：

- 不证明未尝试输入空间；
- legacy 不能跑时只和录制轨迹一样好；
- 掩码可能藏差异；
- 容差是人的规则；
- 不覆盖性能/容量/安全/并发；
- 命名规则不等于测试好；
- canary 只证明某个测试能失败；
- 不替代系统所有者的评审与签署。

**这一段是插件最诚实的地方**：它明确告诉读者证明的边界。

### 3.8 输出

- `VERIFICATION.md`：人读；
- `VERIFICATION.json`：报告/面板读；
- 退出码 0 全 PROVEN，1 非全 PROVEN，2 输入不可用。

---

## 4. `baseline_diff.py`：uplift 的基线对比

### 4.1 基线解析

四种形态：

1. 逐测试表 `| Test | Result |`；
2. 逐模块表 `| Module | Pass | Fail | Error | Skip |`；
3. 总计表 `| Executed | 946 |`；
4. `target-only: why`。

### 4.2 测量 vs 手打

只在两处找测量证据：

- `analysis/<system>/baseline/`；
- `BASELINE.md` 的 `Recorded:` / `Machine-readable:` 行。

证据类型：XML、TRX、逐测试 JSON、原始日志。

只有计数的 JSON 被忽略；多源冲突报告冲突；手打表与测量不一致 → 不可信。

### 4.3 XML 解析安全

用 `xml.parsers.expat`：

```python
parser.StartDoctypeDeclHandler = refuse
parser.EntityDeclHandler = refuse
```

拒绝 DTD 和实体，防 XXE / billion laughs。

### 4.4 测试 ID 归一化

- `classname#name`；
- 同一文件重复 ID 按文档顺序加 `~N`；
- 参数化名称里的模块绝对路径替换为 `<MODULE>`；
- 临时测试文件 `test123.tmp` → `test<N>.tmp`。

目的：同一次运行重跑，ID 稳定。

### 4.5 差异分类

| 分类 | 定义 | 判定 |
|---|---|---|
| regression | 以前 PASS，现在 FAIL/ERROR | 失败 |
| newFailure | 基线没有的测试现在 FAIL/ERROR | 失败 |
| stillFailing | 以前 FAIL，现在 FAIL | 不算回归 |
| fixed | 以前 FAIL，现在 PASS | 交人判断是否故意修 |
| newlySkipped | 以前 PASS，现在 SKIP | gap |
| missing | 基线有，现在没有 | gap |
| missingModules | 基线模块没出现在结果里 | gap |
| moduleDiffs | 模块执行更少/跳过更多 | gap |
| executedDrop | 总执行数下降 | gap |
| skippedGrowth | 跳过数增长 | gap |
| renamed | 类内测试名漂移但计数不恶化 | 不算 missing |
| flaky | 基线自己标的易变测试翻转 | 不算 regression |
| approved | 人批准的差异 | 不算失败 |

### 4.6 原始日志解析

支持 11 类 runner：

Maven、Gradle、cargo、pytest、unittest、go test（含 `-json`）、dotnet test、jest、vitest、ctest、phpunit。

每个解析器都有锚定正则和上限，防止恶意日志。

---

## 5. `trace_rules.py`：规则到测试

### 5.1 五种状态

| 状态 | 含义 |
|---|---|
| `tested` | 被 ≥1 条「执行且通过」的测试命名 |
| `named, not run` | 被跳过/失败/错误的测试命名 |
| `code only` | 只有主代码命名 |
| `claimed only` | 只有 notes 映射表命名，且映射行提到真实文件 |
| `none` | 什么都没命名 |

### 5.2 提及正则

```python
MENTION = [
  re.compile(r"(?<![A-Za-z0-9])rule[-_](\d{1,6})(?!\d)", re.I),
  re.compile(r"(?<![A-Za-z0-9])rule(\d{3,6})(?!\d)", re.I),
  re.compile(r"(?<=[a-z])Rule[-_]?(\d{3,6})(?!\d)"),
]
MORE = re.compile(r"(?:/|,[ \t]*-)(\d{2,6})(?!\d)")
```

支持 `RULE-002/003`、`RULE-001, -018` 这类简写。

### 5.3 跳过标记窗口

```python
MARK_LINES = 3
SKIPPED_LINE = re.compile(r"@Disabled|@Ignore|\[Ignore\]|#\[ignore\]|xit\(|xdescribe|skip|pending|todo", re.I)
```

一个提及如果自身行或上三行有标记，算 skipped。窗口是 3，不是无限——防止一个文件头的 `// skip` 把整个文件都判跳过。

### 5.4 运行证据

```python
def run_evidence(results):
    out = {"known": False, "ids": set(), "keys": set()}
    for res in results:
        if not res or not res.get("tests"):
            continue
        out["known"] = True
        for tid, status in res["tests"].items():
            if status == "PASS" and "rule" in tid.lower():
                out["ids"].update(n for n, _ in find_ids(tid))
        for klass, c in (res.get("classes") or {}).items():
            if c.get("pass"):
                out["keys"] |= class_keys(klass)
    return out
```

- `ids`：通过的测试名/类名里命中的规则号；
- `keys`：通过的类名归一化，用于匹配测试文件。

### 5.5 module_view 的回退

如果没有任何规则被绑定到模块（`rows` 为空），回退为**全部规则**，并标 `tied=False`。

**为什么**：空列表绝不能通过。宁可让模块承担全部规则，也不能让它因为「没绑定」而看起来干净。

### 5.6 退出码

- 0：所有 P0 都 tested；
- 1：有 P0 未 tested；
- 2：规则文件不可读。

---

## 6. `uplift_checks.py`：uplift 专属

### 6.1 测试文件是否被改

- 只走文件，不执行程序，不跟符号链接；
- 测试文件判定复用 `trace_rules.file_kind`；
- 用 `difflib` 在预算内做精确行差；超预算退化为行频次计数；
- 删除任一测试文件、变更超过 25%、旧树没有测试 → gap。

**为什么 25%**：经验阈值；超过四分之一测试文件被改，通过测试的证明力显著下降。

**局限**：只能发现文件变了，发现不了断言变弱了。报告必须说这句。

### 6.2 静默 delta 是否被测试命名

- 解析 `DELTA_CATALOG.md` 的表格和卡片；
- 只对 `Behavioral-silent` 类判断；
- 站点 stem 必须以整词出现在工作副本某个测试文件里；
- 配置/构建文件上的 delta 交给人。

**局限**：名字出现在测试文件里 ≠ 测试真的验证了这个行为。报告必须说这句。

---

## 7. 反作弊设计总表

| 可能的作弊 | 官方的拦截 |
|---|---|
| 手打「47 passed」 | 计数必须来自解析文件；手打最多 gap |
| 测试全 skip | 0 执行 = fail；无理由跳过 = gap |
| 用旧结果 | 结果文件必须比代码新 |
| 比较器永远 same | 自检翻转字节 |
| 掩码覆盖全部输出 | 自检要求有自由字节 |
| 容差太松 | 上限 + 自检翻转数字 |
| 空输出 | 全空 = fail |
| 规则只在注释里 | 裁判要求可执行代码 |
| 规则引用错位置 | 裁判 `wrong-citation` |
| P0 乱标 | 双裁判降级 |
| 只被 skip 的测试命名 | `named, not run` |
| 用日志冒充逐测试证据 | 只有 XML 能背规则 |
| 改旧代码 | mtime 检查 |
| 手打基线 | 测量证据要求 |
| 删测试救绿 | `tests kept` 检查 |
| 模型改判决 | 脚本算；报告页重新核算 |

---

## 8. 和 bosssoft proof-pack 的差异

bosssoft 的 `scripts/proof-pack.py` 也很强，且有几项官方没有的检查：

| 能力 | 官方 | bosssoft | 评价 |
|---|---|---|---|
| 测试结果解析 | JUnit/TRX + 原始日志 | JUnit XML | 官方更宽容；bosssoft 更严格 |
| 手打计数 | 只能 gap | 只认 XML | bosssoft 更严格 |
| 结果过期 | 有（mtime） | **无** | **bosssoft 缺** |
| 比较器自检 | 有 | **无** | **bosssoft 缺（高价值）** |
| 全空输出 | fail | **无** | **bosssoft 缺** |
| 容差 | 有（Decimal） | **无** | bosssoft 缺 |
| 掩码 | bytes/regex + 理由 | 仅 regex | bosssoft 弱 |
| fresh ≥10 | 强制 | 只写在 skill 里，脚本不数 | **bosssoft 缺** |
| P0 子条款 | 有 | 有 | 持平，bosssoft 更细 |
| 老侧零改动 | mtime | git status + HEAD | **bosssoft 更强** |
| 越界查 | 无 | 有（newtreeBase + 计划并集） | **bosssoft 更强** |
| 台账漂移 | 无 | 有 | **bosssoft 更强** |
| review 漂移 | 无 | 有 | **bosssoft 更强** |
| 单元集合 | 从 built 模块枚举 | 从证据账本枚举 | **bosssoft 有盲区** |
| 测试文件被改 | 有（uplift） | 无 | bosssoft 缺 |
| 静默 delta 覆盖 | 有（uplift） | 无 | bosssoft 缺 |
| 安全扫描 | 有 | 无 | bosssoft 缺 |

具体补全建议见 [14-bosssoft-action-plan.md](14-bosssoft-action-plan.md)。