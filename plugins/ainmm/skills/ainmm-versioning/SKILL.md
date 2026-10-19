---
name: ainmm-versioning
description: 版本管理方法论（非全员模块，版本化交付项目才用）——SemVer 语义 + 开发期版本 bump 纪律（改了模块但下游/容器拿旧产物） + Gate0 提交前版本门禁脚本（check-version-bump.sh / check-pom-version-sync.sh + pre-commit 接入）。当用户要「版本 bump/版本号怎么升/CHANGELOG/SemVer/版本治理/多模块版本同步/pom 版本一致性/发版前版本检查」时使用。不要用于：非版本化交付项目（纯文档/个人脚本）、AI 署名门禁（默认装，属 ainmm:ainmm-norms）、docs 结构与 memory 设计。
disable-model-invocation: true
---

# ainmm-versioning —— 版本管理方法论

正交能力（**非全员模块，禁自动加载**——不占项目上下文/不因提到版本相关词被 Claude 自动加载；不设 `user-invocable: false`，用户可 `/ainmm:ainmm-versioning` 显式调）。由 `/ainmm:init` 2.6 / `/ainmm:reorg` 在**用户确认启用版本模块**后读本 skill 的 references 落地；独立场景——用户主动要求版本治理方法论或 `/ainmm:ainmm-versioning` 显式调——也可按本 skill 出方案。解决**版本化交付**场景——发版产物给下游、多模块版本依赖漏跟、产物缓存。**纯文档 / 无发版产物 / 无下游消费版本的项目不启用**，无 bump/CHANGELOG 约束、不装版本门禁。细节在 `references/`。

## 适用范围判定

启用本方法的项目信号：发版产物给下游（库/基础组件）、多模块 Maven（模块间版本依赖）、容器/CI 交付（`deploy/`、Dockerfile、`CHANGELOG.md` 已存在、git tag 含版本号）。信号缺失/拿不准 → 不启用或问用户；`/ainmm:init` 装配时按此判定，也可直接按本 skill 评估项目该不该启用。

## SemVer 语义要点

`MAJOR.MINOR.PATCH`：破坏性变更升 MAJOR、新增向后兼容功能升 MINOR、修复升 PATCH。开发期（0.y.z）可灵活 bump MINOR。完整规则见 [references/versioning.md](references/versioning.md)。

## 开发期 bump 纪律（核心）

**改了模块必须同步 bump 版本 + 写 CHANGELOG**——否则下游/容器拿到旧产物缓存。多模块 Maven：改子模块要同步 parent ref / 版本属性。**项目填实版**（真实版本号、模块结构、当前策略）由 init 扫项目现状生成到项目 `.claude/rules/versioning.md`，编码时以项目版为准；方法论模板在本 skill [references/versioning.md](references/versioning.md)。

## Gate0 版本门禁（提交前）

- [references/scripts/check-version-bump.sh](references/scripts/check-version-bump.sh) —— 产品代码改动必须 bump + CHANGELOG（Gate0 兜底）。
- [references/scripts/check-pom-version-sync.sh](references/scripts/check-pom-version-sync.sh) —— Maven 版本一致性（parent ref / 版本属性漏跟拦截），仅 Maven 项目。
- 接入：前端（有 npm）→ `.husky/pre-commit`；无 npm 仓库 → `.githooks/pre-commit` + `git config core.hooksPath .githooks`。不覆盖已有 hook，只提示接入方式。
- **AI 署名门禁与版本无关**（commit-msg 剥离 AI trailer，默认装），属 `ainmm:ainmm-norms`，不由本 skill 覆盖。

## 何时读 reference

本 skill 给版本方法论骨架。SemVer 完整规则 + 各期 bump 纪律 + 门禁脚本语义在 [references/versioning.md](references/versioning.md)；脚本模板在 [references/scripts/](references/scripts/)，接入时按项目实际复制到 `scripts/`。