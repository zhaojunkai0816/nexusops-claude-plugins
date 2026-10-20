# pytest 插件

pytest 自动化 skill 集 + PostToolUse lint hook（两档分流，与 java/react/devops 同构）。跨项目通用（规则真相源在本插件 reference，不读项目本地 rules）。

## 组成

- **skills/**（5 个，单一真相源：规则硬约束在 reference、流程与模板在实操 skill、路由表只在 api-test-method）：
  - `api-test-method`（hidden 方法论总纲 + 全插件路由中心）——references 7 个：pytest-allure / pytest-ao-layer / pytest-assertion / pytest-db-assertion / pytest-model / pytest-test-structure / pytest-pitfalls（跨项目通用陷阱骨架，ainmm:initialize 以此为底填项目专属陷阱）。
  - `pytest-api-dev`——接口测试开发全流程：搭四层基建（AO/Service/Factory/Model + fixture）→ 八步法设计用例（正/负/批量/边界）→ Allure 装饰与报告；references 4 份接口类型指引（write-ops / state-toggle / query / field-validation）。
  - `pytest-ao-architecture-reviewer`——架构合规审查清单（signal→验证→失败症状），P0/P1/P2 分级 + 修法指向。
  - `pytest-bdd`——pytest-bdd（Gherkin）业务流程测试：适用边界判定、目录 `tests/scenario/`（scenario 默认叫法，历史项目遵循现状）、step_defs 免 test_ 前缀（python_files 收集机制）、tag 自动变 mark、scenario_context 跨步骤状态；references 4 份能力蒸馏（gherkin 语法全集 / step 定义机制 / 场景绑定与代码生成 / hooks 与报告，蒸馏自 pytest-bdd 源码）。
  - `pytest-unit-test`——基础设施单测（utils 纯逻辑）+ pytest-cov 覆盖率。
- **hooks/**：PostToolUse lint——Edit/Write 落盘 `.py` 后自动跑机械可查的死规则，按档分流：B 红线违规把清单反馈给 Claude 即时修复（exit 2，非阻塞，编辑已落盘），W 提醒违规经 `hookSpecificOutput.additionalContext` 注入（Claude 知悉，不强制修）。

## lint 规则（rules/ 一规则一文件）

| 码 | 规则 | 档 |
| --- | --- | --- |
| P01 | Allure 注解完备性（AST）：每测试方法必填 `@allure.title` / `@allure.severity` / `@allure.id`，文件内 id 重复检测；`@smoke`/`@pytest.mark.smoke` 视为已满足 severity（项目约定自动映射）；`@pytest.fixture` 跳过（fixture 恰以 test_ 命名不误报） | **W** |
| P02 | API 测试与单测标签混用（已用 Epic/Feature/Story 又用 suite/sub_suite；epic_*/feature_* 目录下禁 suite/sub_suite） | B |
| P03 | Epic/Feature/Tag 硬编码字符串（须走模块级常量，如 `constants/allure.py`；story 字面量是惯例不查） | B |
| P04 | AO 层红线（`ao/` 下）：`model_dump(` / `check_*` 软断言 / `TestContext` / 依赖 Service | B |
| P05 | Service 层禁 `check_*` 软断言（须 `require_*` 硬断言 Fail-Fast） | B |
| P06 | Service 层禁手搓 `XxxRequest(...)`（须走 Factory 的 `build_*`） | B |
| P07 | Service 层禁直接用 `api_client`（必须经 AO） | B |
| P08 | 手写 `allure.attach(json.dumps(...))`（走项目 allure 工具 attach_json/attach_response） | B |
| P09 | `status_code == 200` 判成功（接口/服务层业务码非 HTTP 码，须 `response.is_success` 即 `code == 0`；单测假 Response 断言 200 不在此列） | **W** |
| P10 | 测试目录含连字符（Python 包名不合法，须 snake_case；目录级问题不锚定本次编辑，另开任务处理） | **W** |
| P11 | Model 层裸 pydantic `BaseModel`（须继承项目统一 Model 基类，团队封装为 `JavaBaseModel`，以项目 `models/common.py` 现状为准） | **W** |
| P12 | Factory 层 `from faker import Faker`（须走项目 Fake 封装 `utils/fake.py`） | B |

档位判据（0.5.0 起两档）：依赖项目采用前提（P01 allure-pytest、P11 基类命名）或与本次编辑无因果（P10 目录级）的规则用 **W**——B 强拦会在未采用 allure 的项目诱导 `import allure` 补依赖（ImportError 测试收集崩）、在封装不同的项目全量误拦；确定性高的团队约定（P02-P08/P12）保持 **B**。

## 新增规则

往 `hooks/scripts/rules/` 丢一个脚本，文件名建议 `<规则码>-<slug>.sh`（`_` 前缀不参与发现），遵循契约：

- 入参：待检 `.py` 文件路径
- 输出：命中行 `<行号>\t<规则码>\t<提示>\t<档位>`（第 4 列档位 `B`=红线 / `W`=提醒，缺省 B；无命中无输出）
- 恒 `exit 0`

总入口 `pytest-lint.sh` 自动发现并聚合，零改动。

## 手动全量扫描

```bash
bash <插件目录>/hooks/scripts/pytest-lint.sh <file.py | dir>
```

退出码 0=干净或仅 W 提醒、1=有 B 红线违规；输出 `file:line: [Pxx] 提示`。目录递归自动跳过 `__pycache__/` / `.venv/` / `.git/` / `.pytest_cache/` / `allure-results/` 等。

## 维护约定

- hook 失败静默（exit 0），绝不阻塞 Claude——红线（B 档）反馈经 PostToolUse exit 2 送 stderr、提醒（W 档）经 `hookSpecificOutput.additionalContext` 注入，均非阻断。
- lint 只收**模式匹配可查、无需语义理解**的规则；语义类规则进 skill，不塞 lint。
- 层路径识别（`ao/` / `services/` / `models/` / `data/factories/` / `tests/`）是 AO 四层测试仓目录约定，通用 Python 项目同名目录会按本规则报——本插件规则即团队 pytest 仓标准。
- 版本/描述改动须同步 `plugin.json` 与根 `marketplace.json`（逐字一致）。
