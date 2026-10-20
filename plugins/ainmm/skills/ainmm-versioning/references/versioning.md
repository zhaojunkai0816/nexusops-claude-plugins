# 版本管理规范（SemVer + 开发期 bump）

> **适用范围（选装模块）**：本规范解决「版本化交付」场景——发版产物给下游、多模块版本依赖漏跟、产物缓存。库/服务/基础组件适用；纯文档、无发版产物、无下游消费版本的项目可不启用（`/ainmm:initialize` 形态判定），未启用项目无 bump/CHANGELOG 约束、不装 Gate0 版本门禁。
> ainmm-guide 的版本管理方法论 reference。两部分：① SemVer 通用规则；② 开发期版本 bump 纪律（解决「改了模块但下游/容器拿到旧产物」的缓存问题）。
> 项目填实版（真实版本号、模块结构、当前版本策略）由 `ainmm:initialize` 生成到项目 `.claude/rules/versioning.md`（仅启用版本模块的项目）。
> 落地：Gate0 提交前门禁脚本——[scripts/check-version-bump.sh](scripts/check-version-bump.sh)（产品代码改动必须 bump + 写 CHANGELOG）+ [scripts/check-pom-version-sync.sh](scripts/check-pom-version-sync.sh)（Maven 版本一致性：parent ref / 版本属性漏跟拦截）。**AI 署名门禁与版本无关**（commit-msg 剥离 AI trailer），默认装，见 `ainmm:ainmm-norms` 的 `references/scripts/check-ai-signature.sh`，不由本 skill 覆盖。

## 一、SemVer 通用规则

[SemVer](https://semver.org/lang/zh-CN/) — `主版本号.次版本号.修订号 (Major.Minor.Patch)`，如 `1.2.3`。

- **主版本号 (Major)**：不兼容的 API 修改时递增，次版本号、修订号重置为 0。
- **次版本号 (Minor)**：向下兼容的功能性新增时递增，修订号重置为 0。
- **修订号 (Patch)**：向下兼容的问题修正时递增。

**关键规则**：
- 格式 `X.Y.Z`，X / Y / Z 均为非负整数，禁数字前补零（`1.01.0` 错误）。
- 初始开发 `0.y.z`，API 可能随时变动；`1.0.0` 标志公共 API 稳定。
- 先行版本用 `-`（`1.0.0-alpha` / `1.0.0-beta.1`），优先级低于对应稳定版本。
- 构建信息用 `+`（`1.0.0+20260630`），比较时忽略。
- **不可变性**：已发布版本内容禁止修改，任何修改须发布新版本。

**版本比较**：从左到右比 Major / Minor / Patch，第一个不同数字决定优先级；相同则先行版本低于稳定版本：

```text
1.0.0-alpha < 1.0.0-alpha.1 < 1.0.0-beta < 1.0.0 < 1.0.1 < 1.1.0 < 2.0.0
```

## 二、开发期版本操作规则（每次改动 bump）

> 解决「改了模块但下游/容器拿到旧产物」的缓存问题：用版本号变化强制构建系统重新解析、重建镜像，杜绝缓存复用。

### 规则

- **每次改动 bump 修订号**：改了某模块，该模块版本 `0.0.N` → `0.0.N+1`（开发期只动修订号/patch 位，不碰次版本/主版本，按项目现状可永不突破 `1.0.0`）。
- **只 bump 改动的模块**：未改动模块保持原版本，不连带升。
- **下游同步**：被引用的模块升版后，引用它的下游仓对应版本属性同步升到新版本。经传递依赖引入的模块下游无需显式版本属性，但需确认传递链解析正确。

### 两类「版本耦合」别混（漏跟的根因）

「bump 漏跟」（父 pom 升版、子模块 parent ref 或版本属性没跟）来自两类**不同**的耦合，解法不同：

| 耦合 | 是什么 | 能不能消掉 |
| --- | --- | --- |
| **Maven 继承 parent ref**：父 pom `<version>` 变了，子模块 `<parent><version>` 必须跟 | Maven 机制——不一致要么编不过，要么静默解析到本地仓旧父 | 绕不开，只能自动化：lockstep 仓用 `${revision}`（一处升、全部自动跟）；否则靠 `check-pom-version-sync.sh` 提交前拦 |
| **依赖版本属性**：子模块 `<version>` 与父 pom `<properties><xxx.version>` 是**同一事实的两处声明** | 双真相源——bump 漏一处，下游 dependencyManagement 静默解析旧版 → 「下游/容器拿到旧产物」 | 能消掉：模块 `<version>` 引用父属性（单真相源），bump 只改一处 |

> **不是「子迭代→父迭代」的级联**：父 pom 属性是子模块版本在下游暴露的唯一声明，模块升版后它必须跟着变，这不是父 pom 连带升版。父 pom 自身版本（聚合器，如 `0.0.1-SNAPSHOT`）独立于各模块版本，不因某模块改动而 bump——bump 它只发生在框架层/依赖管理本身变化时。

### 单真相源（推荐，Maven 多模块）

子模块 `<version>` 不写死，引用父 pom `<properties>` 里的属性（bump 只改属性一处，模块自动跟）：

```xml
<!-- 父 pom：属性是版本唯一声明 -->
<properties>
  <nexusops-base-core.version>0.0.4-SNAPSHOT</nexusops-base-core.version>
</properties>
```

```xml
<!-- 子模块 pom：不写死 version，引用父属性 -->
<version>${nexusops-base-core.version}</version>
```

发布时用 [flatten-maven-plugin](https://www.mojohaus.org/flatten-maven-plugin/) 把 `${}` 解析掉（否则下游拿到带占位符的 pom）。若项目不用 flatten、坚持字面版本，则模块 `<version>` 与父属性必须**两处同时改**——交给 `check-pom-version-sync.sh` 兜底。

### bump 要改的位置（按项目构建结构）

- **Maven 多模块（单真相源）**：只改父 pom `<properties>` 里对应 `<xxx.version>` 属性；子模块 `<version>` 引用它。
- **Maven 多模块（字面版本）**：改动的子模块自身 `<version>` **和**父 pom `<properties>` 里对应属性两处同步（同一事实）。
- **父 pom 自身版本 bump**（聚合器/框架层升版）：同仓库内所有子模块 `<parent><version>` 同步——`mvn versions:set -DnewVersion=X` 一次性改齐，漏改由 `check-pom-version-sync.sh` 拦。
- **前端（package.json）**：改动的包 `version` 字段升版——package.json 是版本唯一声明。
  - **lock 不是版本文件，无需同步**：pnpm/yarn 的 lock（`pnpm-lock.yaml` / `yarn.lock`）不含应用自身版本，bump 后 lock 不变；npm 的 `package-lock.json` **含**应用版本（顶层 `version` + `packages[""].version` 两处），bump 后残留旧值属漂移但不影响构建——重生成或忽略均可。Gate0 也只把 package.json（非 lock）当版本文件。
- **浏览器扩展（manifest.json）**：`version` 字段升版。

### 验证（Gate）

- **Gate0 三脚本分工**：
  - `check-version-bump.sh`（pre-commit）——「产品代码改了必须 bump + 写 CHANGELOG」的存在性门禁（改没改、有没有 bump）。
  - `check-pom-version-sync.sh`（pre-commit）——「bump 后跟全没有」的一致性门禁：**任何 pom.xml 变更即触发**（纯 pom 改动也能兜住），校验 ① 子模块 `<parent><version>` == 父 pom 自身版本，② 父 pom `<properties><xxx.version>` == 对应子模块自身版本，不一致列出并拦截。
  - `check-ai-signature.sh`（commit-msg）——「commit message 无 AI 署名」的兜底门禁：先剥自动注入的 AI Co-Authored-By trailer，再拦截剩余 AI 署名（Co-Authored-By <AI 身份> / Generated with / Generated-by / 🤖）。
- 被引用模块重新 install/发布成功（BUILD SUCCESS，新版产物发布）。
- 下游编译通过（解析到新版本，无旧产物残留）。
- 容器重建后启动无 `FileNotFoundException` / 版本冲突。

### 提交规范

- **版本 bump 与功能改动同一次提交**（commit message 体现改动内容即可，版本号变化是配套）。
- 不单独提「chore: bump version」——它是改动的附属，不是独立动作。
- **commit message 禁 AI 署名 trailer**（正文结束即结束）——LLM 遵守是第一道防线，`check-ai-signature.sh`（commit-msg hook）兜底拦截并剥自动注入项。
- Gate0 三脚本强制：产品代码改动必须同步 staged 版本文件 + CHANGELOG（`check-version-bump.sh`）；pom 版本漏跟（parent ref / 版本属性不同步）提交前拦截（`check-pom-version-sync.sh`）；AI 署名提交前拦截（`check-ai-signature.sh`）。
