# microservice-split

单体应用 → 微服务端到端拆分 skill（Java / Spring Boot）：静态依赖提取 → 子代理语义或 Louvain 算法划分 → 质量评估 → 多模块微服务工程重构 → Maven 编译验证（可选启动验证）。

## 来源与适配

- 来源：Qoder 技能市场 [`microservice-split`](https://qoder.com/zh/marketplace/skill?id=ac43976d-8dc9-425a-8ebf-58868faa079c) v2.2.0（Alibaba EDAS）。上游未附许可证文件，本插件仅供本仓团队内部使用。
- 改为通用环境：`SKILL_DIR` 由 `.qoder/skills/microservice-split` 改为 `${CLAUDE_PLUGIN_ROOT}/skills/microservice-split`；子代理统一为通用 `general-purpose`，说明书从技能目录上移到插件根 `agents/`（5 个）；移除 Qoder 专属的备用 agent 安装物（`install_custom_agents.py`、`generic-subagent.md`）及对应门禁说明；技能正文与脚本核心逻辑不变。
- 无公开 git 上游，不参与 `scripts/sync-external-plugins.py` 同步；升级时按 Qoder 市场版本人工比对后同步。

## 何时用

- 「把这个单体项目拆成微服务」
- 「分析项目并给出微服务划分方案」
- 「用算法划分并评估质量」
- 「按已有拆分方案重构为微服务工程」

主入口 [skills/microservice-split/SKILL.md](skills/microservice-split/SKILL.md)，含 8 处确认门禁与完整流程（Stage 0 需求确认 → Stage 1 依赖提取 → Stage 2 划分 → Stage 3 确认与调整 → Stage 4 重构 → Stage 5 交付）。

## 前提

- **Java 21+**（Stage 1 静态分析器 JAR 硬性要求）；Stage 4 编译 JDK 不低于项目 `java.version`
- **Maven**（重构编译与启动验证）
- Python 由 `uv` 自动管理（`pyproject.toml`：`networkx`、`python-louvain`），脚本调用形态为 `uv run --project <SKILL_DIR> ...`
- 支持 Spring Boot 2.x / 3.x / 4.0.x；不支持纯 WAR / 无 Spring Boot 的老应用（web.xml + Servlet/JSP、Struts、EJB、Ant）
- 交付边界：以 `mvn -DskipTests compile` 编译通过为准；运行期联调、internal 接口鉴权、分布式事务不在范围

## 输出

默认工作区 `<TARGET_PATH 同级>/<项目名>-split-workspace/`：

- `01-dependencies/`：静态类依赖数据
- `02-analysis/`：逐文件标签/摘要与进度
- `03-division/`：系统树、服务划分方案、质量评估、共享类检测、复核建议
- `04-reconstruction/`：重构清单、迁移与跨服务重构结果、最终重构报告

## 分工

- 需求设计与需求拆解归 `product-design` / `agile-dev`，Java 编码规范归 `java`；本插件管单体拆微服务的分析与重构落地。
- 共享库 `common` 与 Feign 重构是拆分手段，不替代运行期分布式事务方案。