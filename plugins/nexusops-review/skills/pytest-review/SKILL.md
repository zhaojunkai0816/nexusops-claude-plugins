---
name: pytest-review
description: Review pytest test cases (AO/Service/Factory/Model four layers, assertions, allure labels, DB assertions, test directory structure) against the project's own .claude/rules/pytest-*.md. Use when the user asks to review test cases, pytest compliance, or before committing test changes. Triggers on phrases like "审查用例", "pytest 审查", "review tests", "审一下这个测试", "看看用例合不合规".
argument-hint: "[文件或目录路径，缺省则审 tests/ 下 git diff 改动]"
allowed-tools: Read, Glob, Grep, Bash, Write
---

# pytest-review —— pytest 用例规则审查

对 pytest 用例代码（`.py`，主要在 `tests/`/`ao/`/`services/`/`data/factories/`/`models/`）逐条核对项目本地 `.claude/rules/pytest-*.md`，输出分级报告。**规则真相源是项目内的规则文件，本 skill 不复制规则内容**——不同项目规则集不同（nexusops 有 6 个 pytest 规则文件，test-ledger 只有 1 个），skill 读到哪些就核对哪些，缺的不凭记忆补，避免规则漂移。

## 一、确定审查范围

1. 若用户给了路径（文件或目录），审查该范围。
2. 若未给路径，fallback 到 git diff 改动，只筛测试相关：
   ```bash
   git diff --name-only --diff-filter=ACMR HEAD 2>/dev/null | grep -E '\.py$' | grep -E 'tests/|ao/|services/|data/factories/|models/|utils/' || true
   ```
   无改动则告知用户「无改动，请指定路径或先改用例」并结束。
3. 审 `.py`（测试 + AO/Service/Factory/Model 四层）。排除 `.venv`/`__pycache__`/`allure-results`/生成物。

## 二、定位并读取项目规则文件

规则文件在项目根 `.claude/rules/`。**先确认存在再读**，缺失则跳过（不同项目规则集不同）：

- `pytest-ao-layer.md` —— AO 四层架构边界（AO 纯通信/Service 编排/Factory 纯构建/Model 契约）
- `pytest-assertion.md` —— 两层断言纪律（硬 require_* / 软 check_*，Service 只用硬）
- `pytest-allure.md` —— Allure 报告分层标签（Epic/Feature/Story、Title 必填、Severity 必标、id 必填唯一稳定）
- `pytest-db-assertion.md` —— DB 断言（只读、两层断言、雪花 id 转 int、skip 机制）
- `pytest-test-structure.md` —— 测试目录组织（epic/feature/api|scenario，下划线，业务场景命名）
- `pytest-model.md` —— Model 层建模（继承 JavaBaseModel、Request/Response 分离、to_payload）

用 Read 工具读存在的那些。**不要**凭记忆审——以项目当前规则文件原文为准（规则会演进，且不同项目规则集不同，以被审项目本地规则为准）。

## 三、逐条核对（按规则文件顺序，每文件扫）

对审查范围内每个文件，按读到的规则逐条检查。核心核对点（规则文件里有更完整的，以此为准）：

### pytest-ao-layer（四层边界，最核心）

- **AO 层**（`ao/<backend>/`）：
  - 继承 `BaseAO`，一个 Controller 一个 AO
  - 只用 `_post`/`_get`/`_put`/`_delete` 发请求；序列化一律 `request.to_payload()`
  - 禁 `model_dump()`（不带 alias/不排除 None，后端收到脏字段）
  - 禁业务逻辑（`if response.code == 0: ...` 属于 Service/Test）
  - 禁触碰 `TestContext`（AO 不知业务上下文）
  - 禁依赖 Service（依赖单向：Service → AO）
- **Service 层**（`services/`）：
  - 构造注入 `AO` + `Factory`；禁直接注入 `api_client`（绕过 AO）
  - 业务参数从 `TestContext` 取
  - 成功后**硬断言**（`require_success`/`assert_api_result_success`），返回业务数据，禁把 `ApiResult` 整个抛上层
  - 结果写回 `TestContext`
  - 禁持有 `Fake`（`self._fake` 是反模式）
  - 禁手搓 `XxxRequest(...)`——必须用 Factory 的 `build_*`
  - 禁 Service 之间循环依赖
- **Factory 层**（`data/factories/<backend>/`）：
  - 继承 `BaseFactory`，构造注入项目 `Fake`（`utils/fake.py`）
  - 禁 `from faker import Faker` 直接用
  - 纯函数：无网络、无副作用、不接 `context` 参数
  - 方法名 `build_*`，必填参数显式列出，可选走 `**overrides`
- **Model 层**（`models/`）：
  - 继承 `JavaBaseModel`（`models/common.py`）；禁裸 `pydantic.BaseModel`
  - Request/Response 分离（`XxxRequest`/`XxxResponse` 后缀）；标量 `data` 直接用 `ApiResult[T]`，禁为标量造空 `XxxResponse`
- **依赖方向**：Service → AO + Factory；AO → BaseAO + Endpoints + Model；Factory → Fake + Model。禁反向、禁循环。
- **端点走 `Endpoints` 常量**（`constants/endpoints.py`），禁魔法字符串。
- **成功判定**用 `response.is_success`（`code == 0`），非 `status_code == 200`。

### pytest-assertion（两层断言纪律）

- **Service 层只用硬断言**（`require_*`/`assert_api_result_*`，Fail-Fast）。**【红线】禁 `check_*` 软断言进 Service**——前置若软断言失败仍继续流，脏数据污染下游。
- **Testcase 两种调用**：单接口直调 AO；需前置调 Service（Service 已 `require_success`，隐式信任不重复断言）。
- 测试文件 `_create_*`/`_build_*` 前置辅助用 `require_*`（硬）。
- **负向用例直调 AO**（绕过 Service——Service 内部硬断言会挡掉负向），用 `check_failed(expected_code=None)` + `check_msg_contains`/`check_msg_matches`。**禁精确等 `message`**（后端消息常带动态片段）。
- 软断言只读、独立 `with check:` 块、≤5-7 条。
- 软断言失败由 pytest-check 汇总，非 `ApiClientException`，**不触发重跑**。

### pytest-allure（分层标签）

- **API 测试用 `Epic`+`Feature`+`Story`；单测用 `suite`+`sub_suite`；禁混用**。
- Epic/Feature/Tag 走 `constants/allure.py` 常量 + `pytestmark`（非硬编码字符串）。
- 每方法有 `@allure.id`（`TC-<域>-<序号>`，全局唯一、稳定不变）。禁用函数名/行号/随机串当 id。
- 每方法有语义化中文 `@allure.title`；参数化用 `{}` 或 `ids`；**禁 title 含 `{...}` 字面量**（Allure 格式化报错）。
- 每方法标 `@allure.severity`（BLOCKER/CRITICAL/NORMAL/MINOR/TRIVIAL）。
- `@allure.tag` 是宏观业务域（`TAG_DOMAIN_*`，对齐 epic），**禁塞 Controller 名**（微观溯源）或执行策略（归 `@pytest.mark`）。
- 执行策略（platform/test/smoke/regression）走 `@pytest.mark.X`，不进 tag。
- Controller 归属在文件 docstring，不进 Allure 面板。
- step ≤5-7、嵌套 ≤2、命名业务化（禁「step1」「操作」）。
- attach 走 `utils/allure_utils.py`（`attach_json`/`attach_response`）；禁手写 `allure.attach(json.dumps(...))`。

### pytest-db-assertion（DB 断言，仅 nexusops）

- DB 断言**只读验证**，不用于数据准备/清理（数据准备/清理走 API/Service）。
- `DatabaseClient` 仅 SELECT；裸 SQL 逃生口 `query()` 强校验 `SELECT`/`WITH` 开头。
- 标识符经 `psycopg.sql.Identifier` 引用；值参数化（`%s`），防注入。
- **禁用 DB 写准备前置/清理**（绕过 API = 掩盖后端校验问题）。
- **Service 层不碰 DB**（DB 断言是用例层验证，非业务编排）。
- `where` 里的 id **必须 `int(api_id)` 转换**（API 返回 string，DB 存 BIGINT，类型不匹配）。
- 两层纪律：前置 `require_db_*`（硬）、多检查点 `check_db_*`（软）。
- 用例同时保留接口断言（`require_success`），DB 断言是补充。
- fixture 按需注入（`platform_db`/`test_db`），不设 autouse。

### pytest-test-structure（测试目录组织）

- 目录 `tests/epic_<english_snake>/feature_<english_snake>/{api|scenario}/`（**下划线**，非连字符——连字符不是合法 Python 包名）。
- 每个目录有 `__init__.py`（包化）。
- **文件 = 业务场景**（`test_create_workspace.py`），非接口动作（`test_query.py`/`test_lifecycle.py`/`test_negative.py`）。
- 类名/`@allure.story` 是**业务场景**（用户/PM 视角），非宽泛技术切片（`TestXxxQuery`/`TestXxxLifecycle`/`TestXxxNegative`）。
- 正向 + 异常合并进同一场景文件（除非 30-50+ 才文件内分类）。
- `scenario/` 只放跨接口流程，单接口归 `api/`。
- epic/feature 文件夹**禁带序号**（`f01-`/`f0x-` 是旧结构）。
- allure Epic/Feature/Story 与目录 + requirements 三者同名对齐。

### pytest-model（Model 建模）

- 继承 `JavaBaseModel`，非裸 `pydantic.BaseModel`。
- 只建模后端链路真正读取的字段，**不照搬实体表**（宁可少建靠 `extra="ignore"` 兜底）。
- Request/Response 分离（后缀），标量用 `ApiResult[T]`，禁为标量造空 `XxxResponse`。
- AO 序列化用 `to_payload()`，**禁 `model_dump()`**。
- 必填 `Field(...)`/可选 `Field(None)`，字段名 snake_case（alias 自动转 camel）。
- jakarta groups → 私有基类 + 分组子类。
- 类 docstring 注明参照的后端链路 + 省略字段原因。

## 四、输出报告

### 对话输出（分级 markdown）

```
## pytest 用例审查报告：<范围>

审查文件：<n> 个 | 规则文件：pytest-*.md（已读 m 个）

### ❌ 违反（必须修）
- **<file:line>** 违反 `pytest-ao-layer`：Service 层用了 `check_*` 软断言
  → 改 `require_success`（硬，Fail-Fast）；Service 软断言失败仍继续流会污染下游
- **<file:line>** 违反 `pytest-ao-layer`：AO 用了 `model_dump()`
  → 改 `request.to_payload()`（带 alias + exclude_none，后端不收脏字段）
- **<file:line>** 违反 `pytest-test-structure`：目录用连字符 `epic-workspace-management/`
  → 改下划线 `epic_workspace_management/`（连字符非合法 Python 包名，pytest 导入报 ModuleNotFoundError）
- ...

### ⚠️ 待确认（建议修）
- **<file:line>** `pytest-allure`：`@allure.tag` 塞了 Controller 名 `WorkspaceController`
  → 改宏观业务域 `TAG_DOMAIN_WORKSPACE`（Controller 归属写文件 docstring）
- **<file:line>** `pytest-assertion`：负向用例精确等了 `message`
  → 改 `check_msg_contains`/`check_msg_matches`（后端消息常带动态片段）

### ✅ 通过
- 四层边界：AO 无业务逻辑、Service 不持 Fake ✓
- allure：id 唯一稳定、title 语义化 ✓
- ...

### 汇总
❌ <a> 项违反 | ⚠️ <b> 项待确认 | ✅ 通过
```

### 落档报告

写到 **项目根** `.claude/review-reports/<时间戳>-pytest-<范围名>.md`（项目内，跟项目走；若 `.claude/review-reports/` 不存在则创建）。时间戳用 `date +%Y%m%d-%H%M%S` 取（一次审查一个文件）。

落档报告内容 = 对话输出的完整版 + 顶部元数据：

```
---
type: pytest-review
timestamp: <时间戳>
scope: <审查范围>
files: <文件列表>
rules: <读到的规则文件>
---

<对话输出的完整报告>
```

落档后在对话里给摘要 + 落档路径，让用户可追溯。

## 五、约束

- **只读**：审查只读代码与规则，不修改被审文件（修是用户的事）。
- **规则缺失处理**：若项目 `.claude/rules/pytest-*.md` 一个都没有，告知「未找到 pytest 规则文件，本 skill 依赖项目本地规则」并结束——**不凭 skill 自带记忆审**，避免规则漂移。规则文件不全（如 test-ledger 只有 test-structure）则只核对读到的那些，缺的不补。
- **不评测试设计本身**：只对照规则文件可验证的条目（四层边界/断言纪律/allure 标签/目录结构/model 建模），不评「这个用例该不该写」「覆盖够不够」。
- **不扫生成物**：`.venv`/`__pycache__`/`allure-results`/`.pytest_cache` 跳过。
