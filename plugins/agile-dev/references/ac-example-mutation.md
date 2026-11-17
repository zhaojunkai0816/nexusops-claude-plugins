# AC 样例变异门（Gate6，条件门）

> 命中才读：story/交付单元有业务规则表（`R<n>`）、字段约束表、状态机，或涉及金额/计费/权限/审批流转时，测试设计阶段产出结构化样例，验收阶段跑 `nexusops-rules autotest ac-mutation`（CLI ≥ 5.1.0）。纯 UI 布局/视觉走查、纯文档/配置/基建、无业务规则的 CRUD 透传不触发。

## 0. 它回答什么

现有 `nexusops-rules autotest ac` 做的是**引用级静态追溯**：这条 AC 有没有被某个测试引用。Gate6 做的是**行为级验证**：把 AC 样例里的关键值改掉，测试会不会红。

- 改样例值后测试红 → 断言真的接在样例数据上（killed）；
- 改样例值后测试仍绿 → 测试没消费样例、或断言太弱（survived）；
- runner 起不来/超时 → 基础设施错误（error），不是通过。

它**不替代** Gate4/Gate5，也不是源码变异；源码质量度量仍归 `autotest:quality-metrics`。

## 1. 触发判据

满足任一即触发：

- story 有非空业务规则表或字段约束表（`R<n>`）；
- 命中状态机/审批流/权限流转；
- 涉及金额、计费、价格、折扣、额度等数值业务语义；
- 样例能表达为「输入 + 期望」的机器可核对对。

不触发（记 `SKIP(不触发: 理由)`）：

- 纯 UI 布局/视觉还原/a11y 走查；
- 纯文档、配置、构建/CI 基建；
- 无业务规则的 CRUD 透传或仅字段改名。

## 2. 测试设计阶段产物

qa-designer 在 `test-design.md` 同批设计 `ac-examples.json`，**样例与 runner 是版本化测试资产**：developer 落码时把样例提交到 `tests/ac_examples/<specId>.json`，runner / 参数化用例提交到 `tests/ac_examples/`（随代码库走、进 CI）。`test-design.md` 与变异工作目录留 `.claude/specs/<specId>/`（过程产物，不入库）。

```json
{
  "version": 1,
  "feature": "<feature-id>",
  "cases": [
    {
      "id": "EX-001",
      "ac": "AC-1",
      "layer": "API",
      "values": {
        "amount": "100.00",
        "status": "pending",
        "expected_total": "100.00"
      },
      "note": "可选"
    }
  ]
}
```

约束：

- `values` 只放字符串；数字/布尔也写成字符串（`"100"` / `"true"`）。
- 每个触发的 AC 至少一组样例；输入值与期望值都放 `values`。
- 样例值集中表驱动，**禁止**散落在测试体里的魔法值；测试从 `AC_EXAMPLES_FILE` 读取当前样例。
- `id` 稳定（`EX-<序号>`），`ac` 用 story 的 AC 标识，`layer` 取 `API` / `UNIT` / `UI`。
- 样例文件与 runner 是仓库资产：评审、回滚、CI 复用同一份；`.claude/specs/` 只放设计与工作目录。

## 3. Runner 契约

项目 runner 是测试侧的一个薄适配器，命令由测试设计给出：

```bash
# 示例：pytest 读取 AC_EXAMPLES_FILE 参数化执行
pytest -q tests/ac_examples/test_ac_examples.py
```

- 环境变量 `AC_EXAMPLES_FILE` 指向当前变异后的 examples JSON（另有 `AC_MUTATION_ID` / `AC_MUTATION_PATH` / `AC_MUTATION_CASE_ID` / `AC_MUTATION_CASE_INDEX` 供诊断与过滤——runner 只跑当前变异所在 case，避免每次变异跑全部样例）。
- 退出码：`0` = 测试通过（survived）；`1` = 测试失败（killed）；其他 = 基础设施错误。
- 如果测试在环境不可用时被整体 skip，runner 必须返回非 0（如 `pytest.exit(..., returncode=2)`）——**全 skip 不是通过**，否则变异会被误判为 survived。
- runner 只跑**受影响用例**，不跑全量套件；UI 层只跑受影响 spec。

## 4. 执行

主会话（director 门控）在验收阶段执行：

```bash
nexusops-rules autotest ac-mutation \
  --examples tests/ac_examples/<specId>.json \
  --runner "<测试设计给出的 runner 命令>" \
  --implementation-path "tests/ac_examples/**" \
  --mutation-level hard --workers 4 --timeout 600 \
  --work-dir .claude/specs/<specId>/ac-mutation
```

- 需 `nexusops-rules` CLI ≥ 5.1.0；安装见根 `PREREQUISITES.md`。
- `--examples` 指向**版本化**样例文件；`--work-dir` 是过程目录（缺省 `./.ac-mutation`，项目侧 `.gitignore` 掉）。
- `--implementation-path` 参与实现哈希（可重复）；也可用 `--implementation-hash` 显式给。
- `--mutation-level hard`（缺省）：examples 哈希 + 实现哈希都匹配才复用上次结果；`soft` 只匹配 examples；`full` 不复用。
- `--max-mutations` 缺省 50，超出直接报错要求收窄样例；`0` 表示不限。
- `--equivalent-filter "<cmd>"`：stdin 收变异 JSON，exit 0 表示语义等价并跳过；过滤器失败时保留变异（fail-open）。
- 退出码：`0` 全 killed 无 error；`1` 有 survived/error；`2` 用法/输入错误。

## 5. 放进自动化测试与 CI

可以，而且推荐把**样例 + runner + 断言**作为代码库的一部分；变异执行器是独立的 meta-test 作业，不塞进默认测试套件：

- **默认测试套件**（`pytest` / `playwright test` / `mvn test`）：只跑基准样例，必须全绿；开发者内环跑它，不跑变异。
- **变异作业**（CI 独立 job，如 `ac-mutation`）：对受影响样例跑 `nexusops-rules autotest ac-mutation`，每个变异期望测试失败。PR 跑受影响样例（`--mutation-level hard`），夜间/发版跑全量样例。
- **manifest 缓存**：`.ac-mutation/manifest.json` 放 CI cache，按 examples + 实现哈希复用；不提交入库。
- **CI 里的执行器**：安装 `nexusops-rules` CLI（≥ 5.1.0）后直接调用 `autotest ac-mutation`；CLI 是跨平台 Node 实现，CI 不需要 Python，也不在插件里维护第二份执行器。
- **门禁关系**：CI 变异作业失败 = Gate6 FAIL；等价变异用项目过滤器或豁免清单处理，不能让作业静默通过。

## 6. 判定与返工

| 结果 | 判定 | 处置 |
| --- | --- | --- |
| 全部 killed、无 error | `PASS` | 计入验收证据（命令 + 哈希 + 计数） |
| 有 survived | `FAIL` | 测试没消费样例或断言弱 → 回 developer/auto-tester 补断言或改表驱动；返工后只重跑受影响变异 |
| 有 error | `FAIL`/`SKIP` | 先修 runner/环境；确实无法执行记 `SKIP(未验: 原因)`，不算 PASS、不交付 |
| 等价变异被跳过 | 记录 | 过滤器或 `docs/debt/` / gate 豁免清单留证据，不静默略过 |

返工轮次与其余门控一致（3 轮上限），仍不过停下问用户。

## 7. 成本纪律

- 默认差分复用，不每次全跑；
- 单 story ≤50 个变异，优先覆盖业务规则/状态转移/金额边界；
- runner 只跑受影响用例；UI/E2E 只在样例可观察时纳入；
- 不因变异跑全量构建或三栈全量测试；作用域纪律见 [affected-test-scope.md](affected-test-scope.md)。

## 8. 边界

- 不引入 Gherkin/IR 依赖；样例就是结构化 JSON，测试侧自行参数化。
- 不替代静态 AC 机检（`autotest ac` / `autotest scenario`）；两者同时保留。
- 不改源码质量度量链路（`autotest:quality-metrics` 的 CRAP/变异/DRY 硬门照旧）。
- 不把 `survived` 直接当缺陷：先定性是断言弱、测试没消费样例，还是等价变异；前者返工，后者留证据豁免。