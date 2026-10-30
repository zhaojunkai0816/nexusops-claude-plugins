# autotest 插件收编测试目录结构 + marker 五件套 待办

> 来源：2026-10-31 会话。IAM 测试工程重构实践出的目标结构（epic 镜像 requirements + bdd 唯一大本营）与 marker 语义已拍板（「原来那个结构就还不错」「感觉就够了」），待落进 autotest 插件。
> 三条设计裁定：① tests/ 镜像 requirements（epic/feature），feature 内按轮次分 `api/ui`；② BDD 唯一大本营 `tests/bdd/`——features 单一 Gherkin 池（业务语言、形态无关），steps 按「层级 × 业务域」共享，scenario/e2e 只是两个 runner 目录；③ marker 五件套，api/ui 按目录路径自动打标，e2e 默认屏蔽。
> 状态图例：[ ] 待办 · [~] 进行中 · [x] 完成 · [-] 搁置（含原因）

## 目标结构（拍板稿）

```
tests/
├── conftest.py / test_health.py        # 不动
├── epic_iam/                           # ── story 级用例（镜像 requirements）──
│   ├── feature_authentication/{api,ui}/
│   ├── feature_personal_account/{api,ui}/
│   ├── feature_user_management/{api,ui}/
│   └── feature_role_permission/{api,ui}/          # 原 scenario/ 1 例迁出
└── bdd/                                # ★ BDD 唯一大本营
    ├── conftest.py                     # scenario_context（收编两处重复）
    ├── features/                       # 唯一 Gherkin 池（业务语言，形态无关）
    │   ├── iam_full_chain.feature
    │   ├── role_permission_lifecycle.feature
    │   ├── user_password_lifecycle.feature
    │   ├── role_permission_enforce.feature        # ← feature 内 scenario/ 1 例 Gherkin 化迁入
    │   └── iam_page_full_chain.feature            # ← 原 e2e/features/ 迁入同池
    ├── steps/                          # 共享步骤库：层级 × 业务域
    │   ├── common/{data_steps,db_steps}.py
    │   ├── api/{auth,user,role}_steps.py          # 走 AO/Service
    │   └── ui/{auth,user}_steps.py                # 走 pages/ PO
    ├── scenario/                       # 接口驱动 runner（api + scenario）
    │   └── test_*.py                   # @scenario("../features/…") + pytestmark
    └── e2e/                            # 页面驱动 runner（ui + e2e，默认 -m "not e2e" 屏蔽）
        └── test_*.py
```

（`epic_iam` 是实践原型示例；插件里写泛化形式 `epic_<name>/feature_<name>`，禁硬编码具体业务名。）

## marker 语义（拍板稿）

- `smoke`：核心冒烟（服务连通 + 统一响应契约），本地/CI 第一时间跑。
- `scenario`：业务场景/流程用例（跨接口编排与 BDD 流程）。
- `e2e`：跨端端到端用例（页面级真 e2e，从 UI 出发，依赖完整前端+后端栈，默认不跑，需显式 `-m e2e`）。
- `api`：接口轮用例（单接口 + BDD 场景，目录路径自动打标）。
- `ui`：UI 轮用例（PO 模式页面用例 + 页面级 e2e，目录路径自动打标）。

## 落地动作

- [x] **structure-rules.md §三 改版**（pytest-api-autotest/references）：feature 内子目录 `{api,scenario}` → `{api,ui}`；跨 feature/epic BDD 落点 `tests/scenario/` → `tests/bdd/` 大本营新结构；补 ui 轮目录（story 级 PO 用例进 `feature_<name>/ui/`）；marker 五件套表 + 打标三机制（路径自动/Gherkin tag/runner pytestmark）+ pyproject 样板（addopts `-m 'not e2e'`）+ conftest 分层加 bdd/conftest（steps star-import 收编 + scenario_context 唯一收口）+ 红线三条新增。
- [x] **pytest-bdd SKILL.md + references 改版**：「目录与命名」节改 bdd/ 大本营（真相源指向 structure-rules，只留 BDD 专属）；steps 写法（层级×域）与 runner 写法（scenarios 绑定 + pytestmark 自报形态）双样板；scenario-binding（收集前提/steps 收编机制/代码生成/排障）、step-definitions（团队落点）、hooks-and-reporting（conftest 放哪）同步；坑清单 + Checklist 更新（steps 模块忘收编 import、`__all__` 截断 star-import、同文本静默覆盖、addopts 漏配四坑新增）。
- [x] **playwright-ui-autotest 对齐**：新增「十、UI 轮落点与运行口径」——story 级 `feature_<name>/ui/` 自动 ui 标 + bdd/e2e 页面驱动 runner 默认屏蔽口径，真相源指向 structure-rules。
- [x] **conftest 模板**：落在 structure-rules「三」marker 节 + pytest-bdd SKILL steps 节（bdd/conftest.py 收编样板含 scenario_context 定义）——markers 注册五件套 + api/ui 路径自动打标 hook + addopts 默认 `-m "not e2e"`。
- [x] **单一真相源对账**：目录结构与 marker 矩阵只在 structure-rules.md「三」；pytest-bdd SKILL 目录节开头声明真相源指向，只留 BDD 专属细节；README/pytest-unit-test 旧 `tests/scenario/` 引用同步清零。
- [x] **发版**：autotest 1.3.0→1.4.0（plugin.json + marketplace.json 逐字同步）+ `manifest-check.py` 通过（32 插件无漂移）+ `claude plugin validate` 通过；steps/star-import 收编机制经 pytest-bdd 源码确证（本机克隆 `Code/open/pytest-bdd`：step fixture 以 `pytestbdd_stepdef_*` 名注入定义模块 globals，非下划线随 star-import 重导出）。

## 边界与不做

- pytest-bdd 现有「历史项目已有叫法（tests/flow 等）遵循项目现状、不硬迁」条款**保留**——新约约束新工程与主动重构场景。
- `test_health.py` / 根 conftest 维持不动，不进本轮改版范围。
