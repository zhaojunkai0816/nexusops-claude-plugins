# AGENTS.md / docs/ / MEMORY.md 上下文模板

> init skill 生成 ML1 起点骨架时参照。占位符 `<...>` 标注"按项目实际填"，不臆造；扫到真实信息则替换占位符。
> 借鉴 AINMM 框架（ML1 已感知级），来源 https://mp.weixin.qq.com/s/VBbr0jqHSQQn1W-iwRuG8g

## AGENTS.md 骨架（~100-200 行，地图而非手册）

```markdown
# <项目名>

<一句话项目定位。例：售后挽回系统，承载……业务。>

## 技术栈

- 后端：<语言/框架/版本，按项目实际。例 Java 17 + Spring Boot 3.x + MyBatis-Plus>
- 前端：<框架/版本。例 React 19 + antd v6 + Tailwind v4>
- 数据层：<DB/缓存/MQ。例 PostgreSQL + Redis + RocketMQ>
- 部署：<容器/compose/k8s。例 deploy-compose-dev.sh 全栈>

## 业务领域

<一句话核心业务概念/术语，让 AI 理解业务语境而非只懂技术栈。例：挽回=流失用户召回；触达=外发消息；权益=用户在作用域内的可操作范围。>

## 目录结构

<项目根关键目录 + 一句话用途。只列 AI 不知道会写错的，不面面俱到。>

- `src/main/java/...` —— 后端，DDD 四层 web/biz/domain/infra
- `frontend/` —— 前端
- `deploy/` —— 部署脚本
- `docs/` —— 项目文档库（详见 docs/README.md）。落点约定（需求开发工作流按此落盘）：
  - `docs/requirements/epic-<kebab>/feature-<kebab>/story-<简短标识>.md` —— 需规（产品视角：用户故事+AC+业务规则+非目标）
  - `docs/spec/story-<简短标识>.md` —— 呈现详设（线框/字段规格/状态机/文案，文头反向链接 story；无呈现细节则不产）
  - `docs/architecture/<子系统>/<主题>.md` —— 架构蓝图（跨 epic/feature，归架构师人工）
  - `docs/backlog/` —— 需求池（未确认要做）
  - 工程产物（plan/tasks/review/test）落工作空间 `.claude/specs/<specId>/`，不进 docs/
  - <扫项目 docs/ 现状填实际 epic/feature 清单与命名前缀；空项目写"暂无，按规约新建">

## 关键编码约定（AI 不知道就会写错的，放这；写不够好的放 docs/）

- <例：业务枚举必须 code+label，禁裸 name()>
- <例：Snowflake ID 序列化为 String>
- <例：注释禁单行 javadoc>

> 完整陷阱清单按栈分文件在 `.claude/pitfalls/`（按需读），红线精选 + 索引在 `.claude/rules/known-bad-patterns.md`（自动加载）。两者若无则删本行。

## 本地开发

- 起：<按项目实际。例 ./deploy/deploy-compose-dev.sh>
- 测：<按项目实际>
- 部署预发：<按项目实际>

## 禁止事项（🚫 红线）

- <例：禁 hutool，字符串走 commons-lang3>
- <例：禁手写防御性校验，用 base-validation 注解>
- <例：commit 禁 AI 署名 trailer>

## AI 能力边界（让 AI 知道它能干什么）

- 可部署：通过 <CLI 工具名> 提交发布
- 可端到端验证：<协议桥/网关入口，若有>
```

## docs/README.md 骨架（索引，非手册）

```markdown
# docs/ —— 设计与架构文档

> AGENTS.md 做地图指路，本目录做手册存细节。

## 目录索引

- `architecture/` —— 架构设计（若有）
- `data-model/` —— 数据模型（若有）
- `<其他按项目实际>`

## 约定

- "AI 不知道就会写错"的进 AGENTS.md，"只是写不够好"的进本目录。
- 文档跟 repo 走、git 跟踪、团队共享。
```

## MEMORY.md 骨架（根，空索引）

```markdown
# Memory Index

<!-- 一条记忆一行，格式：- [标题](.claude/memory/<name>.md) — 钩子 -->
<!-- 记忆正文存 .claude/memory/<name>.md（frontmatter: name/description/metadata.type） -->
<!-- 详见 ainmm:ainmm-guide 的 references/memory-convention.md -->
```

## init 生成时的判定

- **已有 AGENTS.md**：不覆盖，提示用户"已存在，init 只补缺失项（docs/ 骨架/MEMORY.md）"。
- **技术栈/目录结构**：扫项目实际（pom.xml/package.json/目录树）填，占位符只在扫不到时保留。
- **禁止事项**：扫项目本地 `.claude/rules/known-bad-patterns.md`（红线精选）若有，提炼前几条进 AGENTS.md「禁止事项」（但 AGENTS.md 只放提炼后的红线，不复制全文）。完整清单在 `.claude/pitfalls/`，不在 AGENTS.md 重复。
- **不碰**：`.claude/rules/`（项目规则，init 不动）、代码文件。
