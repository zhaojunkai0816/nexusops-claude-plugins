# 节点 × 栈 skill 加载表

按节点、按栈加载，不一次性全载。核心必载未加载不开始写码，按需 skill 命中触发才加载。具体 skill 由 description 承担发现，本表只列团队硬性增量。

## 一、栈判定（项目根特征）

| 栈 | 判定特征 |
| --- | --- |
| Java | `pom.xml` / `build.gradle(.kts)` |
| Python | `pyproject.toml` / `requirements*.txt` / `alembic.ini` |
| Go | `go.mod` / `go.work` |
| React | `package.json` dependencies 含 `react` |
| Vue | `package.json` dependencies 含 `vue` |

前后端同仓按改动面分别加载两套，改动不涉某栈则跳过。栈内细节（UI 库 / 样式 / ORM / 分层 / 构建框架）运行时 Grep 现状确认，不假设。

## 二、通用（任意节点）

核心必载：

- `code-review-graph:code-review-graph`：找定义 / 调用关系 / 影响面时加载。CRG 工具是 deferred，先 ToolSearch 载入再调，显式传 `repo_root`。
- `tdd:tdd-method`：实现节点按批次加载。核心逻辑 / 修 bug 必 test-first，胶水 / CRUD / 样式可 code-first。
- `code-quality:quality-metrics`：交付前质量硬门，阈值 CRAP < 10 / 重复 < 0.8 / `--mutation` 幸存 0，命令 ≥ 2.2.0。先生成 `.metrics/` 快照再跑 gate，不过即返工。

## 三、节点 × 栈核心必载

| 节点 | Java | Python | Go | React | Vue |
| --- | --- | --- | --- | --- | --- |
| 架构 | `java:ddd-code-style` | `python:python-coding-method` | `go:go-coding-method` | `react:react-coding-method` | `vue:vue-coding-method` |
| 实现 | `java:java-coding-style` + `java:ddd-code-style` | `python:python-coding-method` | `go:go-coding-method` | `react:react-coding-method` | `vue:vue-coding-method` |

架构节点只定落位 / 契约 / 数据模型，不产正式 spec。Python 实现仅覆盖 FastAPI，Django/Flask 如实标注不覆盖、按项目既有约定实现。

## 四、按需触发（命中即载）

- 接口 / 契约层批次 → 对应栈 api-design（Java 落 Controller / Request / Vo 即载 api-doc）。
- 数据库落地批次 → 对应栈数据访问 skill。
- 并发 / 异步 / 共享状态 → 对应栈并发 skill。
- 日志 / 追踪 / 指标改动 → 对应栈可观测 skill。
- 写 / 改测试批次 → 对应栈 testing skill。
- 性能影响评估判定为「有」→ 对应栈性能 coding skill。
- 认证 / 授权 / 输入处理 / 文件上传 / 外部调用 → `security:secure-coding-method`。
- 前端反调试 / 反爬 → `security:frontend-anti-tamper`。
- 写 / 改容器资产 → `devops:docker`。
- React 拆复杂组件 → `vercel-composition-patterns:composition-patterns`，用 antd → `antd:antd`，需图标 → `lucide-icons:lucide-icons`。
- 需真实浏览器取证 → `chrome-devtools-mcp:chrome-devtools`（已装则调）。
- 需新界面 / 视觉风格决策 → `frontend-design:frontend-design` 或 `ui-ux-pro-max:ui-ux-pro-max`（可选）。

## 五、测试节点

- 作用域先于命令：Gate3/Gate4 默认只跑受影响集，全量触发条件见 [affected-test-scope.md](affected-test-scope.md)。
- 核心必载：`tdd:tdd-method`（实现节点已载沿用）与测试设计变异门 `autotest:test-design`。
- 接口 / UI 自动化与补测闭环按 description 选 `autotest:pytest-api-autotest` / `autotest:playwright-ui-autotest` / `autotest:autotest-loop`。
- 字段契约对账：前端校验 × 后端注解 × DB 约束三方一致，见 `autotest:pytest-api-autotest` 的 field-contract-consistency。
- 可访问性 `ui:a11y`（UI 改动需 WCAG 核查时，可选）。

## 六、加载纪律

- 核心 skill 未加载不开始写码。
- 加载即留痕：产出注明 skill 名 + 条目名，Gate 证据写明对照过的规则。
- skill 未装 / 加载被拒 → 如实标「未加载，按通用方法执行」并列为待确认点，不冒充已加载。
- 机制规则（Gate 命令 / 踩坑对照）按项目 AGENTS.md / `.claude/rules/` 实例化执行，缺失如实标待确认、不凭记忆、不阻塞。
