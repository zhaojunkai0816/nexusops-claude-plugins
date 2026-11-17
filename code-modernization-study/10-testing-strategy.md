# 10 · 测试体系：官方插件怎么测自己

> 对应源码：`tests/*.test.ts`、`scripts/tests/*.py`、`tsconfig.json`

官方插件的测试分两块：

- **TypeScript**：面板/hook/reader/布局逻辑，用 `claude plugin test .` 跑；
- **Python**：证明/比对/规则追踪脚本，用 `python3 -m unittest discover -s scripts/tests` 跑。

---

## 1. TypeScript 测试

### 1.1 文件

| 文件 | 测什么 |
|---|---|
| `tests/logic.test.ts` | 路径、拓扑、规则卡、brief、JUnit/TRX、notes、模块状态、签署、测试命令、treemap、raster、机群签名、复核队列、ledger、文本清洗 |
| `tests/register.test.ts` | 用引擎自己的 `$` / `on` 跑完整 hook 流程 |
| `tests/stacks.test.ts` | 不同技术栈/工作区形态下的快照与面板 |
| `tests/mount.test.ts` | 面板在不同宽度/布局下的挂载渲染 |
| `tests/verification.test.ts` | `VERIFICATION.json` 的容忍解析 |
| `tests/hostile.test.ts` | 10 万字符恶意输入下所有解析器 <1s |

### 1.2 引擎级测试

`register.test.ts` 不是 mock，而是用引擎的测试工具：

```ts
test('the pane opens when the first artifact appears', async ($, on) => {
  // $ 是引擎接口，on 是注册器
  // 通过 $ 构造工作区、触发事件、断言渲染
})
```

它测的是真实事件链：

- `session.start` 注册命令；
- `ui.render` 自动开面板；
- `command.run` 切换面板；
- `prompt.submit` 注入状态；
- `tool.call` 点亮瓦片、X-ray；
- `turn.complete` 刷新；
- `ui.close` 人关/引擎关。

### 1.3 快照式断言

`stacks.test.ts` 对不同栈（Maven uplift、PHP 无 build、.NET 多项目、greenfield）构造工作区，断言：

- estate 粒度；
- 阶段；
- 模块状态；
- 下一步；
- 面板行数不超 body；
- legend 不溢出。

### 1.4 hostile 测试

```ts
const N = 100_000
const SHAPES = {
  spaces: `${' '.repeat(N)}x`,
  hashes: '#'.repeat(N),
  'a heading and spaces': `## Phase 1 - a${' '.repeat(N)}x`,
  'a rule heading and spaces': `### RULE-001: a${' '.repeat(N)}x`,
  pipes: `|${' a |'.repeat(N / 4)}`,
  brackets: `${'['.repeat(N)}${']'.repeat(N)}`,
  xml: `<testsuite ${'tests="1" '.repeat(N / 10)}`,
  ...
}
```

12 个解析器 × 20 种形状，每个 <1s。这测的不是正确性，而是**性能安全**。

---

## 2. Python 测试

### 2.1 文件

| 文件 | 测什么 |
|---|---|
| `test_compare_tolerance.py` | 容差、掩码、点分标识符、Decimal、批准输入、大输出 |
| `test_proof_tools.py` | trace 状态、claim、baseline 差异、XML、链接、proof verdict |
| `test_proof_rules_run.py` | 规则只有「运行且通过」才 tested；skip/失败/类没跑；marker 窗口；tooling |
| `test_report_next.py` | 下一步路径、规则复核后去 review、构建后先 verify |
| `test_report_tools.py` | 报告解析、规则卡、安全计数、equivalence 视图、proof 视图 |
| `test_rules_tools.py` | `render_rules` 输出、编号、转义 |
| `test_telemetry.py` | 遥测键、关闭开关、舍入、去重、解释器探测 |

### 2.2 测试风格

- **真实临时工作区**：`tempfile.mkdtemp()` 建文件树，不 mock 文件系统；
- **断言输出文本**：不测内部实现；
- **hostile 输入是常规用例**：恶意 XML、超长行、链接、二进制；
- **每个脚本可单独跑**：`python3 -m unittest discover -s scripts/tests`。

### 2.3 例子：规则只有运行且通过才 tested

```python
def test_a_disabled_pending_test_that_the_results_show_skipped_is_named_not_run(self):
    # 测试文件里有 @Disabled("PENDING RULE-001")
    # 结果 XML 里该测试状态 SKIP
    # 断言：RULE-001 status == "named, not run"
```

```python
def test_counts_only_evidence_never_backs_a_rule(self):
    # 只给计数，没有逐测试 XML
    # 断言：规则不是 tested
```

这两条直接对应 `proof_pack` 的核心规则。

---

## 3. 测试金字塔

```
        ┌─────────────────────────┐
        │ 引擎级 hook 全流程测试   │  register.test.ts / stacks.test.ts
        ├─────────────────────────┤
        │ 视图/布局挂载测试        │  mount.test.ts
        ├─────────────────────────┤
        │ 解析器/逻辑单元测试      │  logic.test.ts / verification.test.ts
        ├─────────────────────────┤
        │ 脚本判决单元测试         │  scripts/tests/*.py
        ├─────────────────────────┤
        │ hostile 输入测试         │  hostile.test.ts / python hostile cases
        └─────────────────────────┘
```

---

## 4. 对 bosssoft 的启发

bosssoft 有：

- `autotest/` AO 四层；
- `server` JUnit 5 + JaCoCo；
- `web` Vitest；
- `scripts/proof-pack.py` / `trace_rules.py`；
- `check_ac_coverage.py`。

但缺：

1. **脚本自身的单测**：`proof-pack.py` 43KB，没有 `scripts/tests/`；判决逻辑改动无法回归。
2. **比较器自检**：没有「翻转一个字节必须报不同」的测试。
3. **hostile 输入测试**：没有 10 万字符恶意输入。
4. **引擎级 hook 测试**：没有 hook，自然没有；如果加 hook，需要。
5. **临时工作区 fixture**：可以借鉴官方的 `Ws` 类，构造最小工作区。

建议：

- 给 `proof-pack.py` 加 `scripts/tests/test_proof_pack.py`，覆盖：
  - 执行 0 条 → NOT PROVEN；
  - 有失败 → NOT PROVEN；
  - 缺变异 → PARTLY；
  - 变异没红 → NOT PROVEN；
  - 未批准差异 → NOT PROVEN；
  - 老仓脏 → NOT PROVEN；
  - 漂移 → NOT PROVEN；
  - review 漂移 → PARTLY；
  - 单元集合来自账本。
- 给 `compare_cases` 加自检测试。
- 给 `trace_rules.py` 加 hostile 测试。

详见 [14-bosssoft-action-plan.md](14-bosssoft-action-plan.md)。