# 技能加载规则

交付链按「栈 × 节点」决定必须显式加载的 skill；其余 skill 由 description 发现，命中即载。核心必载未加载不开始写码。

## 一、栈识别（项目根特征）

| 栈 | 判定特征 |
| --- | --- |
| Java | `pom.xml` / `build.gradle(.kts)` |
| Python | `pyproject.toml` / `requirements*.txt` / `alembic.ini` |
| Go | `go.mod` / `go.work` |
| React | `package.json` dependencies 含 `react` |
| Vue | `package.json` dependencies 含 `vue` |

前后端同仓按改动面分别加载两套，改动不涉某栈则跳过。栈内细节（UI 库 / 样式 / ORM / 分层 / 构建框架）运行时 Grep 现状确认，不假设。

## 二、必载（团队硬性增量）

### 跨栈常载与按需

- `code-review-graph:code-review-graph`：找定义 / 调用关系 / 影响面等结构性问题时加载。CRG 工具是 deferred，先 ToolSearch 载入再调，显式传 `repo_root`。
- `code-quality:quality-metrics`：质量门与补测门执行，三库缺任一即停。

### 节点 × 栈

| 节点 | Java | Python | Go | React | Vue |
| --- | --- | --- | --- | --- | --- |
| 架构 | `java:ddd-architecture` | `python:python-coding-style` | `go:go-coding-style` | `react:react-coding-style` | `vue:vue-coding-style` |
| 实现 | `java:java-coding-style` + `java:ddd-architecture` | `python:python-coding-style` | `go:go-coding-style` | `react:react-coding-style` | `vue:vue-coding-style` |
| 测试 | `tdd:tdd` + `autotest:test-design` | 同左 | 同左 | 同左 | 同左 |

架构节点只定落位 / 契约 / 数据模型，不产正式 spec。Python 实现仅覆盖 FastAPI，Django/Flask 如实标注不覆盖、按项目既有约定实现。测试节点作用域先于命令，默认只跑受影响集，见 [affected-test-scope.md](affected-test-scope.md)。

## 三、团队强制触发（description 表达不了）

- 落 Controller / Request / Vo 即载 `java:java-api-doc`，不等用户提「文档 / swagger」。
- 认证 / 授权 / 输入处理 / 文件上传 / 外部调用 → `security:secure-coding`。
- 写 / 改容器资产 → `devops:docker`。

其余按需 skill（数据访问 / 并发 / 可观测 / 测试写法 / 性能 / UI 组件等）由 description 发现，不在此列。

## 四、加载纪律

- 核心 skill 未加载不开始写码。
- 栈核心 skill 缺失（对应栈插件未启用）→ 停下给安装命令，不按通用方法降级。
- 加载即留痕：产出注明 skill 名 + 条目名，门控证据写明对照过的规则。
- 非核心 skill 未装 / 加载被拒 → 标「未加载，按通用方法执行」并列为待确认点，不冒充已加载。
- 机制规则（门控命令 / 踩坑对照）按项目 AGENTS.md / `.claude/rules/` 实例化执行，缺失如实标待确认、不凭记忆、不阻塞。
