# 通用形态 docs 结构选项（init/reorg 共用）

> 本文件是 `ainmm:ainmm-norms` skill 的 reference（项目 docs 结构装配）。命令执行装配流程时按本文件选型与落地——用 AskUserQuestion 让用户从若干候选结构里选一套，**用户确认后才创建**。聚合通用形态候选结构（目录树 + 定位 + 适用信号 + AGENTS.md 目录段写法）；**敏捷需求流形态**结构见同目录 [agile-docs-layout.md](agile-docs-layout.md)，本文件不含需求流内容。
> 选型原则：**不自动判定、不预设单一样板**——init 扫描项目产物形态，动态组装匹配候选给用户确认，确认后落盘。

## 全量候选结构

### A · 应用/服务型

- **定位**：后端应用、平台、中间件服务，不跑需求流但需要完整设计文档。
- **适用信号**：`pom.xml`/`build.gradle` 应用（非库）、独立服务、`deploy/` compose/k8s 脚本、多模块业务应用。
- **目录树**：
  ```
  docs/
  ├── README.md          # 文档库索引
  ├── architecture/      # 系统架构、模块划分、技术选型
  ├── design/            # 核心方案/详设（状态机、流程、接口契约）
  ├── data-model/        # 数据模型、表结构
  └── ops/               # 部署、运维、配置说明
  ```
- **AGENTS.md 目录段**：
  ```
  - `docs/` —— 项目文档库（详见 docs/README.md）：architecture/ 架构 · design/ 详设 · data-model/ 数据模型 · ops/ 部署运维
  ```

### B · 库/组件型

- **定位**：被消费的 lib/组件/SDK，文档面向调用方。
- **适用信号**：`package.json` 有 `exports`/`files` 字段、产物被外层依赖、Maven 坐标被外部引用、有版本 bump 与发版产物。
- **目录树**：
  ```
  docs/
  ├── README.md          # 文档库索引
  ├── guide/             # 快速开始、核心概念、使用指南
  ├── api/               # API 参考（方法/参数/返回）
  ├── examples/          # 示例工程/用例
  └── changelog/         # 版本变更说明
  ```
- **AGENTS.md 目录段**：
  ```
  - `docs/` —— 项目文档库（详见 docs/README.md）：guide/ 快速开始 · api/ API 参考 · examples/ 示例 · changelog/ 版本变更
  ```

### C · CLI/工具/脚本型

- **定位**：命令行工具、脚本集合、配置库，文档面向使用者排障。
- **适用信号**：`bin/` 入口、CLI 命令、`scripts/` 集合、Taskfile/Makefile 工具。
- **目录树**：
  ```
  docs/
  ├── README.md          # 文档库索引
  ├── guide/             # 安装、配置、使用指南
  └── troubleshooting/   # 常见问题与排错
  ```
- **AGENTS.md 目录段**：
  ```
  - `docs/` —— 项目文档库（详见 docs/README.md）：guide/ 安装与使用 · troubleshooting/ 常见问题
  ```

### D · 纯文档/知识型

- **定位**：文档仓库、规范库、知识库，docs 即主体。
- **适用信号**：纯 `*.md` 仓库、规范/流程文档集、个人知识库，无代码产物或代码是附庸。
- **目录树**：
  ```
  docs/
  ├── README.md          # 文档库索引
  └── topics/            # 按主题组织的知识文档
  ```
- **AGENTS.md 目录段**：
  ```
  - `docs/` —— 项目文档库（详见 docs/README.md）：topics/ 主题文档
  ```

### 需求驱动型（敏捷需求流）

结构见 [agile-docs-layout.md](agile-docs-layout.md)（requirements/spec/architecture/backlog + `.claude/rules/docs-convention.md` 落点薄索引）。**只有用户在此确认选它，才建需求管理目录并产 docs-convention.md**——不因扫描到 DDD/需求信号自动建。

### 最小兜底型

- **定位**：形态不明 / 后续可能演进的项目，先占位不预建子目录。
- **目录树**：仅 `docs/README.md`，无子目录。
- **AGENTS.md 目录段**：
  ```
  - `docs/` —— 项目文档库（详见 docs/README.md）。子目录按主题出现时再建，不预建空目录。
  ```
- 后续跑 `/ainmm:update` 时出现需求目录/结构需求 → 提示重新选择结构补装（用户确认）。

## 选型：扫描证据 → 动态组装候选 → 用户确认

命令收集项目证据后按以下规则组装 AskUserQuestion 候选（**推荐项置首，上限 4 项**——超出时丢弃距信号最远的项；未展示的候选仍在磁盘本文件全量可读）：

- 命中需求流信号（已有 `docs/requirements/` 等目录 / 用户明说要跑 `/agile-dev` / DDD 分层业务系统）→ **需求驱动型**（推荐）。
- `package.json` 有 `exports`/`files` 或被消费产物信号 → **库/组件型**（推荐）；已装版本模块的库项目尤其配。
- 有 `bin/` CLI 入口或 `scripts/` 集合 → **CLI/工具型**（推荐）。
- 后端应用（pom Spring/独立服务/deploy 脚本）且**无**需求流信号 → **应用/服务型**（推荐）。
- 纯 `*.md` 知识仓库 → **纯文档型**（推荐）。
- 全无强信号 / 形态不明 → **最小兜底型**（推荐）+ 其余结构各一（供用户按需挑）。
- 已存在 `docs/` 且结构可辨 → 把**当前结构**也作为一选项（不强制改）。

> 每个候选项正文给：结构名 + 一句定位 + 目录树预览（AskUserQuestion 的 preview 字段）。用户确认的选择即「装配方案」的 docs 字段，写入步骤 3/4 执行。

## 创建动作（用户确认后，init 步骤 4 / reorg 执行）

- 按所选结构的目录树建目录，每空目录放 `.gitkeep`（已有目录跳过，同 init 一贯原则，不覆盖项目既有内容）。
- `docs/README.md` 索引按所选结构列目录（模板见 `ainmm:ainmm-norms` 的 references/context-template.md 的 docs/README 骨架）。
- AGENTS.md「目录结构」段按所选结构的 AGENTS.md 目录段写法填。
- **需求驱动型**额外产 `.claude/rules/docs-convention.md` 落点薄索引（模板见 agile-docs-layout.md「docs-convention.md」段）；其余结构不产。
- 选最小兜底型 → 不建任何子目录，仅 README 索引占位。