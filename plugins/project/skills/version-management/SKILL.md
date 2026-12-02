---
name: version-management
description: "版本管理方法论（非全员模块，版本化交付项目才用）：提交规范、版本模型与 SemVer、多模块版本同步、功能点变更记录与发布说明、发版建议与 Gate0 版本门禁。当用户要「版本 bump、SemVer、多模块版本同步、pom 版本一致性、发版前版本检查、提交规范、commit message 怎么写、生成 changelog、写发布说明、判断要不要发版」时使用。"
disable-model-invocation: true
---

# version-management —— 版本管理方法论（三层一体）

> Windows 提示：文中 `python3` 命令在 Windows 上按 `python3 → python → py` 择一执行（Windows 无 `python3` 常名）。

正交能力（非全员模块，禁自动加载：不占项目上下文、不因提到版本相关词被 Claude 自动加载；不设 `user-invocable: false`，用户可 `/project:version-management` 显式调）。

由项目的初始化 / 重组流程在用户确认启用版本模块后读本 skill 的 references 落地；独立场景（用户主动要求版本治理/提交规范/发布说明生成方法论，或 `/project:version-management` 显式调）也可按本 skill 出方案。解决版本化交付场景：发版产物给下游、多模块版本依赖漏跟、产物缓存、发布说明产出。

## 适用范围判定

启用本方法的项目信号：发版产物给下游（库/基础组件）、多模块 Maven（模块间版本依赖）、容器/CI 交付（`deploy/`、Dockerfile、`CHANGELOG.md` 已存在、已有发版提交 `chore(release): vX.Y.Z`）。信号缺失/拿不准 → 不启用或问用户；项目初始化流程装配时按此判定。例外：CHANGELOG 生成（发布说明/周报/月报/商店文案）任何 git 项目可单独用，不受版本模块启用判定约束。

## 三层模型（信号 → 决策 → 记录）

1. 提交规范（信号层）：Conventional Commits，type 是版本位的计算输入 + 发布说明分组依据。
   - 全文与映射矩阵：[references/commit-convention.md](references/commit-convention.md)。
   - AI 纪律：AI 跑发版脚本写版本字段、禁手写数字、直接发起发版，人只确认 major/publish。
   - 署名与会话 id 按 norms 口径自动注入，不剥除。
   - 敏感信息禁令：凡进 git 历史的文本（提交信息与代码注释同罪）禁密码/token/密钥。
   - 兜底：`nexusops-plugins commit` 凭据规则 security-credential-* 双面扫。
2. 版本纪律（决策层）：AI 时代模型，构建身份 ≠ 发布版本。开发期版本字段冻结、只登记功能点；版本号唯一写入口是发版脚本，普通提交零写入。
   - 发版期 AI 发起、项目执行：`nexusops-plugins version plan` 只读算版本、给发版建议与发布说明原料。
   - 版本写盘 / 发版提交 / publish 归项目脚本或 CI。
   - 发版提交 `chore(release): vX.Y.Z` 即版本锚点，CLI 是可选加速与校验、不决定发版形态。
   - 人只确认 major 与 publish/deploy 两处。
   - major 只给下游可见契约破坏（规则 ID / API / 档位与退出码 / JSON·hook 协议 / 命令·选项），help 文案、人读输出格式、内部重构不算。
   - 无发版脚本的项目也走同一标准：开发期冻结、发布点统一写版本。
   - 按项目形态分档：产品库 / 持续部署服务 / 前端 monorepo（release-please）/ 无发版脚本。
   - Java 多模块用 `${revision}` + flatten。
   - 全文 [references/versioning.md](references/versioning.md)。
3. 功能点变更记录（记录层）：只记用户/下游可感知的产品特性与行为变化，开发期按功能点登记，不按提交罗列；内部重构/测试/构建/依赖不记。
   - 发版时用 `version plan` 核对漏记，再按 [changelog.md](references/changelog.md) 翻译成发布说明。

## 发版推导与 Gate0 版本门禁

### 推导与门禁命令

- 工具定位（`nexusops-plugins` CLI ≥ 0.12.0，可选加速与校验）：CLI 做算、查、写版本、记部署基线。
- CLI 推导版本、给发版建议、输出发布说明原料、校验一致性。
- CLI 不发版、不提交、不改 CHANGELOG。
- 版本字段由 `version apply` 或发版脚本写。
- 装不装 CLI 是项目选择。
- 持续部署服务通常不装 release 门禁，产品库建议装冻结门禁。
- 版本推导：`nexusops-plugins version plan [--base <ref>] [--current <x.y.z>]`
  - 从 Conventional Commits 算 next version、给发版建议（`bump: none` 即不发版），输出发布说明原料（只读）。
  - 基线缺省取最近 `chore(release)` 发版提交，规则实现与文档在独立 CLI 仓。
- 冻结门禁：`nexusops-plugins version check --mode freeze`
  - 普通提交禁带版本字段变更，发版提交 `--no-verify` 过。
  - 所有采用 Unreleased 累积的项目都用这一道，不区分有无流水线。
- Maven 一致性门禁：`nexusops-plugins version check --pom-sync`
  - 拦 parent ref / 版本属性漏跟，仅 Maven 项目，`${revision}` 锁步布局下结构性不需要。

### 版本号怎么写

- 唯一写入口是 `version apply` 或发版脚本，开发期任何提交都不写版本字段（freeze 门禁拦）。
- 发版点：`version plan` 给建议 → `version apply` 按布局写盘 → 发版提交 `chore(release): vX.Y.Z`。
- 持续部署应用用 `version deploy` 打 `deploy/*` 基线。
- `version plan --since-deploy` 只看上次部署以来的提交。
- AI 不手写数字。
- 人只确认 major 与 publish/deploy。
- 写点按形态：
  - 前端改 `package.json` 的 `version`。
  - Maven `${revision}` 锁步改父 pom 的 `<revision>`。
  - Maven 字面布局一次改模块 `<version>` + 父 pom 属性 + 下游引用属性。
  - 浏览器扩展改 `manifest.json`。
  - 持续部署应用可不维护版本号，构建身份用 `X.Y.Z-<sha>`。

### 项目侧 hook 接入与署名

- 项目 git hook 薄入口：[version-gate.sh](references/scripts/version-gate.sh)
  - 复制到项目 `scripts/`，`MODE` 固定 `freeze`，Maven 项目置 `POM_SYNC=1`。
  - CLI 缺失时如实提示并放行。
- 敏感信息禁令兜底走项目 harness 初始化安装的两道门禁，占位符放行，检不住 ≠ 允许写。
  - pre-commit → `scripts/commit-gate.sh`：调 `nexusops-plugins commit` 扫凭据与提交纪律。
  - commit-msg → `scripts/check-ai-signature.sh`：`commit --message-file`，扫消息凭据与署名。
- 接入：前端（husky 管理）→ `.husky/pre-commit`，无 npm 仓库 → 直装 `.git/hooks/pre-commit`。
  - 追加一行转发，逻辑本体在版本化的 scripts/，`core.hooksPath` 已设则加到该目录。
  - 不覆盖已有 hook，只追加。
- 署名与会话 id 注入与版本无关（commit-msg，默认装），属项目 harness，不由本 skill 覆盖。

## 何时读 reference

本 skill 给三层骨架。以下按需读：

- 提交格式与映射矩阵：[references/commit-convention.md](references/commit-convention.md)。
- SemVer、版本模型、多模块布局、前端/Java 落地全文：[references/versioning.md](references/versioning.md)。
- 功能点变更记录与发布说明生成方法与变体：[references/changelog.md](references/changelog.md)。
- 脚本模板：[references/scripts/](references/scripts/)，接入时按项目实际复制到 `scripts/`。
