# UI 多环境配置（baseURL / 账号池 / 登录态 / 能力门控 / 受保护环境）

> UI 测试的多环境问题集中在四处：地址写死、账号复用、登录态跨环境串用、受保护环境误写数据。本文件给 web 侧的环境模型与安全护栏；配置载体与八段模型总纲见 [environment-config.md](../../pytest-api-autotest/references/environment-config.md)，本文件只写 UI 差异，不重复全量。

## 一、环境模型（web 段）

在后端八段配置模型的 `web` 段承载以下键（pytest-playwright 与 JS Playwright 共用语义）：

| 键 | 含义 | 说明 |
| --- | --- | --- |
| `web.baseURL` | 被测前端地址 | 用例相对路径的根 |
| `web.apiBaseURL` | 数据准备的接口地址 | 可能同域或独立网关 |
| `web.accounts.<role>` | 各角色账号 | 管理员 / 普通用户 / 只读用户；从 `project.local.yaml` 或 `.env.<env>` 取 |
| `web.storageState.<role>` | 登录态文件路径 | 按环境分目录，不跨环境复用 |
| `web.capabilities` | `e2e` / `write_ops` / `visual` | 能力缺失自动 skip，不硬跑 |
| `web.limits` | `actionTimeout` / `navigationTimeout` | 按环境调，不写死在用例 |
| `web.protected` | 受保护环境标志 | 只读/禁写 E2E |

- **地址一律环境注入**：`page.goto('/orders')` 相对路径；**禁**在用例/PO/配置默认值里写域名或 IP。
- 环境差异不写 `if env == 'prod'`，用 `capabilities` 门控（`@pytest.mark.requires("e2e")` / `@requires:e2e` tag）。

## 二、账号池与登录态

- **账号按角色分**：用例只声明需要什么角色，账号从环境配置取；不在用例里写账号密码。
- **凭据只放项目私有载体**：项目根 `project.local.yaml`（gitignore）或 `.env.<env>`（gitignore）；文档与仓库一律占位符。
- **storageState 按环境 + 角色分文件**：`tests/e2e/.auth/<env>/<role>.json`，gitignore；切换环境重新 setup，不跨环境复用（token 域不同，复用会 401 或串数据）。
- **登录 setup 幂等**：`auth.setup.ts` 每次运行重建登录态；失效检测失败时给出明确错误，不静默降级成匿名。
- 登录页用例显式 `storageState: undefined` 用 fresh context（SKILL.md §四）。

## 三、受保护环境护栏

- `web.protected: true` 的环境（生产/准生产）：只读冒烟允许，**禁跑写真实业务数据的 E2E**；能力门控 `write_ops` 缺失即 skip。
- 需要读操作验证时用专用只读账号；禁止用管理员账号跑写流程「跑完再删」——删除失败就是生产脏数据。
- 视觉回归在受保护环境只跑稳定只读页，且截图产物不落业务数据。

## 四、报告与产物按环境隔离

- 报告/trace/screenshot 路径带环境维度（`reports/<env>/`），避免本地调试产物与 CI 环境产物混放。
- CI 按环境独立 job / 独立 artifact，不把预发产物当生产证据。
- 受保护环境的报告上传前检查是否含账号、token、用户数据截图。

## 五、运行命令（形态按项目现状）

```bash
# JS Playwright：环境经 env 文件注入
E2E_ENV=staging pnpm exec playwright test
# pytest-playwright：复用后端 TEST_ENV 解析
TEST_ENV=staging uv run pytest tests/ -m ui --base-url "$(web.base_url)"
```

- 命令形态与项目特化以项目 `.claude/rules/verification-gates.md` 的真实 Gate 记录为准（存在则读、缺失按通用形态执行）。
- 多环境切换只换环境变量/配置文件，不改用例代码。

## 六、反例 / 正例

- ❌ `page.goto('http://10.0.0.12:8080/orders')`。
  ✅ `page.goto('/orders')` + `baseURL` 环境注入。
- ❌ 一个固定测试账号跑所有角色用例。
  ✅ 账号池按角色取，storageState 分角色。
- ❌ 预发登录态拷到生产环境复用。
  ✅ 每环境独立 setup，失效即重建。
- ❌ 生产环境跑「建单→删单」E2E。
  ✅ 生产只跑只读冒烟；写流程留在预发/开发环境。

## Checklist

- [ ] baseURL / apiBaseURL 来自环境配置，用例无写死域名。
- [ ] 账号按角色池化，凭据在 `project.local.yaml` / `.env.<env>`，仓库无明文。
- [ ] storageState 按环境 + 角色分文件，不跨环境复用，setup 幂等。
- [ ] 能力门控 `e2e` / `write_ops` / `visual` 生效，缺失自动 skip。
- [ ] 受保护环境只读/禁写，报告产物按环境隔离且不含敏感数据。
