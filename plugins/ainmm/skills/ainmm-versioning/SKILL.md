---
name: ainmm-versioning
description: 版本管理方法论（非全员模块，版本化交付项目才用）——提交规范（Conventional Commits：格式/type→版本位矩阵/BREAKING 显式/AI 跑脚本改版本字段、禁手写数字/敏感信息禁令——提交信息与代码注释禁密码 token 密钥）、AI 时代版本模型（构建身份≠发布版本、版本号由 nexusops-rules version plan 从提交推导、开发期版本字段冻结、AI 直接决定并发起发版，人只确认 major 与 publish）、SemVer 语义、多模块版本布局（${revision} 锁步/parent ref 漏跟）、CHANGELOG 生成（发布说明/release notes/周报月报/应用商店更新文案）、Gate0 版本门禁（freeze / bump 存在性 / pom 同步，nexusops-rules version check）。当用户要「版本 bump/版本号怎么升/SemVer/版本治理/多模块版本同步/pom 版本一致性/发版前版本检查/提交规范/commit message 怎么写/提交信息或注释里出现密码 token 密钥/敏感信息进了 git 历史/生成 changelog/写发布说明/版本更新日志/应用商店更新文案」，或问发版流程、release-please、提交与版本映射时使用。不要用于：非版本化交付项目（纯文档/个人脚本——但 CHANGELOG 生成/周报汇总任何 git 项目可用）、AI 署名门禁（默认装，属 ainmm:ainmm-norms）、docs 结构与 memory 设计（查 ainmm:ainmm-knowledge）、非 git 来源的内容汇总。
disable-model-invocation: true
---

# ainmm-versioning —— 版本管理方法论（三层一体）

> **Windows 提示**：文中 `python3` 命令在 Windows 上按 `python3 → python → py` 择一执行（Windows 无 `python3` 常名）。

正交能力（**非全员模块，禁自动加载**——不占项目上下文/不因提到版本相关词被 Claude 自动加载；不设 `user-invocable: false`，用户可 `/ainmm:ainmm-versioning` 显式调）。

由 `/ainmm:initialize` 2.6 / `/ainmm:reorg` 在**用户确认启用版本模块**后读本 skill 的 references 落地；独立场景——用户主动要求版本治理/提交规范/CHANGELOG 生成方法论或 `/ainmm:ainmm-versioning` 显式调——也可按本 skill 出方案。解决**版本化交付**场景——发版产物给下游、多模块版本依赖漏跟、产物缓存、发布说明产出。

## 适用范围判定

启用本方法的项目信号：发版产物给下游（库/基础组件）、多模块 Maven（模块间版本依赖）、容器/CI 交付（`deploy/`、Dockerfile、`CHANGELOG.md` 已存在、已有发版提交 `chore(release): vX.Y.Z`）。信号缺失/拿不准 → 不启用或问用户；`/ainmm:initialize` 装配时按此判定。**例外**：CHANGELOG 生成（发布说明/周报/月报/商店文案）任何 git 项目可单独用，不受版本模块启用判定约束。

## 三层模型（信号 → 决策 → 记录）

1. **提交规范（信号层）**：Conventional Commits——type 是版本位的计算输入 + CHANGELOG 分类依据。
   - 全文 [references/commit-convention.md](references/commit-convention.md)：格式、type→版本位→CHANGELOG 归类统一矩阵、release 提交。
   - AI 纪律：**AI 跑脚本改版本字段、禁手写数字、直接发起发版**，人只确认 major/publish、禁 AI 署名。
   - 敏感信息禁令：**凡进 git 历史的文本——提交信息与代码注释同罪——禁密码/token/密钥**，`nexusops-rules commit` 凭据规则 security-credential-* 双面兜底。
2. **版本纪律（决策层）**：AI 时代模型——**构建身份 ≠ 发布版本**。开发期版本字段冻结，变更登记在 CHANGELOG 的 `## [Unreleased]`。
   - 发版期 **AI 发起、项目执行**：`nexusops-rules version plan` 只读算版本与 CHANGELOG 原料，bump / 发版提交 / publish 归项目脚本或 CI，发版提交 `chore(release): vX.Y.Z` 即版本锚点，CLI 是可选加速与校验、不决定发版形态。人只确认 major 与 publish/deploy。
   - **major 只给下游可见契约破坏**（规则 ID / API / 档位与退出码 / JSON·hook 协议 / 命令·选项）；help 文案、人读输出格式、内部重构不算 major。
   - 存量无流水线项目也优先 Unreleased 累积 + 发布点统一发版，只有无法集中发版的纯手工逐笔交付才逐改动 bump（`version check --mode bump` 兜底）。
   - 按项目形态分档：产品库 / 持续部署服务 / 前端 monorepo（release-please）/ 存量手工；Java 多模块 `${revision}` + flatten。全文 [references/versioning.md](references/versioning.md)。
3. **CHANGELOG（记录层）**：提交即变更日志，发版时从提交历史生成，禁手写编造。AI 跑 `nexusops-rules version plan` 取分组原料，再按 [references/changelog.md](references/changelog.md) 的流程翻译（定范围 → 分类 → 翻译成用户语言 → 噪音过滤 → 格式/变体）。

## 发版推导与 Gate0 版本门禁

- **工具定位**（`nexusops-rules` CLI ≥ 0.12.0，可选加速与校验）：CLI 只做「算」与「查」——推导版本 / CHANGELOG 原料、校验版本一致性；不写文件、不发版、不决定发版形态。装不装是项目选择：持续部署服务通常不装 release 门禁，产品库建议装冻结门禁。
- `nexusops-rules version plan [--base <ref>] [--current <x.y.z>]` —— 版本推导：从 Conventional Commits 按矩阵算 next version + 输出 CHANGELOG 分组原料（只输出计划，不写文件；基线缺省取最近 `chore(release)` 发版提交；规则实现与文档在独立 CLI 仓）。
- `nexusops-rules version check --mode freeze` —— 版本字段冻结：普通提交禁带版本字段变更（发版提交 `--no-verify` 过）；**可集中发版的产品库 / 采用 Unreleased 累积的项目默认用**。
- `nexusops-rules version check --mode bump` —— 存量模式存在性门禁：产品代码有改动时，版本声明与 CHANGELOG 必须**同时**更新（缺一即拦；新增清单文件视为首次版本声明，初始脚手架不误拦）；**无法集中发版的纯手工逐笔交付才用**（不用 freeze）。
- `nexusops-rules version check --pom-sync` —— Maven 字面版本布局一致性（parent ref / 版本属性漏跟拦截），仅 Maven 项目；`${revision}` 锁步布局下结构性不需要。
- 项目 git hook 薄入口：[references/scripts/version-gate.sh](references/scripts/version-gate.sh)（复制到项目 `scripts/`，按发版模式改 `MODE`、Maven 项目置 `POM_SYNC=1`；CLI 缺失时如实提示并放行）。
- 敏感信息禁令兜底：pre-commit → `ainmm:ainmm-norms` 的 [commit-gate.sh](../ainmm-norms/references/scripts/commit-gate.sh)（调 `nexusops-rules commit`，staged diff 凭据 + 提交纪律）；commit-msg → [check-ai-signature.sh](../ainmm-norms/references/scripts/check-ai-signature.sh)（`commit --message-file`，消息凭据 + 署名）。占位符放行；检不住 ≠ 允许写。
- 接入：前端（husky 管理）→ `.husky/pre-commit`；无 npm 仓库 → 直装 `.git/hooks/pre-commit`（追加一行转发，逻辑本体在版本化的 scripts/；`core.hooksPath` 已设则加到该目录的 hook）。不覆盖已有 hook，只追加。
- **AI 署名门禁与版本无关**（commit-msg 剥离 AI trailer，默认装），属 `ainmm:ainmm-norms`，不由本 skill 覆盖。

## 何时读 reference

本 skill 给三层骨架。以下按需读：

- 提交格式与映射矩阵：[references/commit-convention.md](references/commit-convention.md)。
- SemVer 完整规则 + AI 时代版本模型（开发期冻结/发版脚本/存量逐改动/护栏）+ 多模块布局 + 前端/Java 落地 + 门禁脚本语义：[references/versioning.md](references/versioning.md)。
- CHANGELOG 生成方法与变体：[references/changelog.md](references/changelog.md)。
- 脚本模板：[references/scripts/](references/scripts/)，接入时按项目实际复制到 `scripts/`。
