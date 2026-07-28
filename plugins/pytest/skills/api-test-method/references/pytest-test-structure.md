---
name: pytest-test-structure
description: 接口测试目录组织规范——按 requirements 的 epic/feature 组织（不按后端分）、snake_case 目录、api/scenario 分离、__init__.py 包化、conftest 分层。与 AO 四层（跨 epic 共享基建）区分。
---

# 接口测试目录组织规范

> 本规则是「必须 / 禁止」硬约束：测试目录组织 + 文件命名。
> **基建类名约定**：下文 `nexusops-devops-pytest` 等为项目测试仓，其他项目按实际仓名替换——agent 运行时 Grep 项目实际目录确认。
> 关联：AO 四层见 [pytest-ao-layer.md](pytest-ao-layer.md)；Allure 标签见 [pytest-allure.md](pytest-allure.md)；用例设计查 `pytest-api-test-case-design` skill。

## 一、目录结构：按需求 epic/feature 组织，不按后端分

测试目录**镜像 requirements 的 epic-feature 结构**，不按后端（如 platform / test）分：

```text
tests/
├── epic_<english_snake>/            ← 第 1 层：对应 requirements 的 epic（kebab→snake）
│   ├── feature_<english_snake>/     ← 第 2 层：对应 requirements 的 feature
│   │   ├── api/                     ← 单接口测试（一个接口的所有用例）
│   │   │   └── test_<动作>.py
│   │   └── scenario/                ← 跨接口业务流程测试（多接口编排）
│   │       └── test_<场景>.py
```

- requirements 用 kebab（文档惯例），测试侧是其 **kebab→snake** 映射，二者 1:1 对应、仅分隔符不同。

## 二、命名卡片

- **目录一律 snake_case，不用连字符**——Python 合法包名，可放 `__init__.py`、可建模块级 `conftest.py`。
- **epic 文件夹** `epic_<english_snake>`：对应 requirements 的 epic（如 requirements `epic-workspace-management` → tests `epic_workspace_management`）。一个 epic 一个顶层文件夹。
- **feature 文件夹** `feature_<english_snake>`：对应 requirements 的 feature。一个 feature 一个子文件夹，**不带序号**。
- **`__init__.py` + 模块级 `conftest.py`**：每个 epic / feature / api / scenario 目录放空 `__init__.py`（包化）；需要 feature 级 fixture / hook 时在该 feature 建子目录级 `conftest.py`。
- **api/**：单接口测试。一个接口（或一组紧密动作）一个文件。
- **scenario/**：跨接口业务流程（多接口编排出一条业务链路）。一个场景一个文件。
- **跨 feature / 跨 epic 的 bdd 流程**仍放 `tests/flow/`（见 `pytest-bdd-flow-test` skill）；feature 内的跨接口流程放该 feature 的 `scenario/`。

## 三、AO 四层是跨 epic 共享基建，不搬进 epic

AO 四层（`ao/` / `services/` / `data/factories/` / `models/`）是**跨 epic 共享的测试基建**，留在测试仓根，**不**搬进 epic/feature；只有 `tests/` 按业务结构重组。

```
<测试仓>/
├── ao/<backend>/          ← 跨 epic 共享
├── services/              ← 跨 epic 共享
├── data/factories/<backend>/  ← 跨 epic 共享
├── models/                ← 跨 epic 共享
└── tests/epic_*/feature_*/      ← 按业务结构
```

## 四、conftest 分层

| conftest 位置 | scope | 放什么 |
| --- | --- | --- |
| 项目根 conftest | session | 登录 fixture、测试上下文、APIClient、Endpoints 扁平化 |
| feature 子目录 conftest（按需） | function/class | 该 feature 专用的 fixture / hook |

- session 级共享（登录令牌、客户端）放根 conftest；**禁止**在 epic/feature conftest 重复定义 session 级登录（污染共享令牌）。
- 多后端客户端由根 conftest 统一注入各 AO。

## 红线

- **禁止** 测试目录按后端分（`tests/platform/`、`tests/test/`）——按 requirements epic/feature 分。
- **禁止** 目录用连字符（Python 不合法包名）——一律 snake_case。
- **禁止** AO 四层搬进 epic/feature——它们是跨 epic 共享基建。
- **禁止** feature 文件夹带序号——feature 无序，按业务语义命名。
- **禁止** 重复定义 session 级登录 fixture——根 conftest 统一管。
- **禁止** 目录缺 `__init__.py`——不包化会导致 pytest 收集 / import 异常。

## Checklist

- [ ] tests/ 按 epic_*/feature_*/ 组织，镜像 requirements，未按后端分。
- [ ] 目录全 snake_case，无连字符；epic/feature 文件夹命名对应 requirements。
- [ ] feature 下 api/（单接口）+ scenario/（跨接口流程）分离；跨 epic 流程放 tests/flow/。
- [ ] 每目录有 `__init__.py`；feature 级 fixture 放该 feature conftest。
- [ ] AO 四层留在测试仓根，未搬进 epic/feature。
- [ ] session 级登录/客户端在根 conftest，未在子 conftest 重复定义。
