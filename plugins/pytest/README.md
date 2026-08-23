# pytest 插件

pytest 自动化 skill 集 + PostToolUse 红线 lint hook。跨项目通用（规则真相源在本插件 reference，不读项目本地 rules）。

## 组成

- **skills/**：api-test-method（+ pytest-allure / pytest-ao-layer / pytest-assertion / pytest-db-assertion / pytest-model / pytest-test-structure / pytest-pitfalls reference）+ pytest-allure-report / pytest-ao-scaffold / pytest-ao-architecture-reviewer / pytest-api-test-case-design / pytest-bdd-flow-test / pytest-onboard-new-api / pytest-unit-test。语义类规范（用例设计、断言充分性、step 拆分粒度……）靠 skill。
- **hooks/**：PostToolUse 红线 lint——Edit/Write 落盘 `.py` 后自动跑机械可查的死规则，发现违规把清单反馈给 Claude 即时修复（非阻塞，编辑已落盘）。

## lint 规则（rules/ 一规则一文件）

| 码 | 规则 |
| --- | --- |
| P01 | Allure 注解完备性（AST）：每测试方法必填 `@allure.title` / `@allure.severity` / `@allure.id`，文件内 id 重复检测；`@smoke`/`@pytest.mark.smoke` 视为已满足 severity（项目约定自动映射）；`@pytest.fixture` 跳过（fixture 恰以 test_ 命名不误报） |
| P02 | API 测试与单测标签混用（已用 Epic/Feature/Story 又用 suite/sub_suite；epic_*/feature_* 目录下禁 suite/sub_suite） |
| P03 | Epic/Feature/Tag 硬编码字符串（须走模块级常量，如 `constants/allure.py`；story 字面量是惯例不查） |
| P04 | AO 层红线（`ao/` 下）：`model_dump(` / `check_*` 软断言 / `TestContext` / 依赖 Service |
| P05 | Service 层禁 `check_*` 软断言（须 `require_*` 硬断言 Fail-Fast） |
| P06 | Service 层禁手搓 `XxxRequest(...)`（须走 Factory 的 `build_*`） |
| P07 | Service 层禁直接用 `api_client`（必须经 AO） |
| P08 | 手写 `allure.attach(json.dumps(...))`（走项目 allure 工具 attach_json/attach_response） |
| P09 | `status_code == 200` 判成功（业务码非 HTTP 码，须 `response.is_success` 即 `code == 0`） |
| P10 | 测试目录含连字符（Python 包名不合法，须 snake_case） |
| P11 | Model 层裸 pydantic `BaseModel`（须继承 `JavaBaseModel`） |
| P12 | Factory 层 `from faker import Faker`（须走项目 Fake 封装 `utils/fake.py`） |

## 新增规则

往 `hooks/scripts/rules/` 丢一个脚本，文件名建议 `<规则码>-<slug>.sh`（`_` 前缀不参与发现），遵循契约：

- 入参：待检 `.py` 文件路径
- 输出：命中行 `<行号>\t<规则码>\t<提示>`（无命中无输出）
- 恒 `exit 0`

总入口 `pytest-lint.sh` 自动发现并聚合，零改动。

## 手动全量扫描

```bash
bash <插件目录>/hooks/scripts/pytest-lint.sh <file.py | dir>
```

退出码 0=干净、1=有违规；输出 `file:line: [Pxx] 提示`。目录递归自动跳过 `__pycache__/` / `.venv/` / `.git/` / `.pytest_cache/` / `allure-results/` 等。

## 维护约定

- hook 失败静默（exit 0），绝不阻塞 Claude——lint 反馈经 PostToolUse exit 2 送 stderr，非阻断。
- lint 只收**模式匹配可查、无需语义理解**的规则；语义类规则进 skill，不塞 lint。
- 层路径识别（`ao/` / `services/` / `models/` / `data/factories/` / `tests/`）是 AO 四层测试仓目录约定，通用 Python 项目同名目录会按本规则报——本插件规则即团队 pytest 仓标准。
- 版本/描述改动须同步 `plugin.json` 与根 `marketplace.json`（逐字一致）。
