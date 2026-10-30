# 版本管理规范（提交规范 → SemVer 版本 → CHANGELOG）

> **适用范围（选装模块）**：本规范解决「版本化交付」场景——发版产物给下游、多模块版本依赖、产物缓存、发布说明产出。库/服务/基础组件适用；纯文档、无发版产物、无下游消费版本的项目不启用（`/ainmm:initialize` 形态判定），未启用项目无版本 bump/CHANGELOG 约束、不装 Gate0 版本门禁。**例外**：CHANGELOG 生成（发布说明/周报/月报）任何 git 项目可单独用（见 [changelog.md](changelog.md)）。
> 三层一体：**提交规范（信号）→ 版本纪律（决策）→ CHANGELOG（记录）**。提交规范全文在 [commit-convention.md](commit-convention.md)；CHANGELOG 生成方法在 [changelog.md](changelog.md)；本文件管 SemVer 语义与版本纪律。
> 项目填实版（真实版本号、模块结构、发版方式/发版脚本路径、当前策略）由 `ainmm:initialize` 生成到项目 `.claude/rules/versioning.md`（仅启用版本模块的项目）。
> 落地：Gate0 提交前门禁——[scripts/check-version-freeze.sh](scripts/check-version-freeze.sh)（版本字段冻结：普通提交禁带版本字段变更）+ [scripts/check-pom-version-sync.sh](scripts/check-pom-version-sync.sh)（Maven 字面版本布局的一致性门禁）+ [scripts/check-secrets.sh](scripts/check-secrets.sh)（敏感信息禁令：pre-commit 扫 staged diff——注释行一并命中——+ commit-msg 扫提交信息，见 commit-convention.md「敏感信息禁令」）。**AI 署名门禁与版本无关**（commit-msg 剥离 AI trailer），默认装，见 `ainmm:ainmm-norms` 的 `references/scripts/check-ai-signature.sh`，不由本 skill 覆盖。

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

## 二、AI 时代版本模型：构建身份 ≠ 发布版本

AI 高频改码下，版本管理的第一性原理是**把「每次构建的唯一标识」与「对外发布的正式版本」分开**：

1. **构建身份 ≠ 发布版本**——每次提交有唯一可追溯的构建身份（CI 生成、带 sha/构建号），正式版本是低频的 SemVer，由人拍板。
2. **版本号是算出来的，不是写出来的**——下一个版本由发版脚本从 Conventional Commits 推导（type → 版本位映射见 [commit-convention.md](commit-convention.md) 矩阵），版本字段只允许发版脚本改。
3. **人只拍板「何时发」**——发什么版本（脚本算）、怎么发（脚本跑），都不进人的操作清单。

### 分工

- **AI**：写代码 + 按提交规范产出提交（type 准确、BREAKING 显式）——AI 唯一的版本相关职责。
- **发版脚本**：算版本 → 生成 CHANGELOG → 改版本字段 → tag → 发产物。**本地与 CI 跑同一份**（本地 dry-run 预览，CI 带凭据真发）。
- **人**：合并 PR 时确认 type 准确性（尤其 BREAKING）、决定何时触发发版、批 major。

### 开发期（版本字段冻结）

- **AI / 人不改版本字段**（package.json `version` / pom `<revision>` / manifest.json `version`）——普通提交不带版本变更，Gate0 `check-version-freeze.sh` 拦截。
- 产物可追溯由**构建身份**承担：镜像 tag `X.Y.Z-<sha>` / CI 构建号 / 唯一 SNAPSHOT——下游区分产物靠 sha 化标识，不靠人改版本号。这替代旧的「逐改动 bump」纪律，同时消灭「忘升」（下游拿旧产物缓存）与「乱升」（AI 顺手 bump）两类事故。
- **存量例外**：低频纯人工交付、暂无发版脚本的项目，可保留「改动即 bump」模式（多模块规则见第三节），门禁退回「产品代码改动必须 bump + 写 CHANGELOG」的存在性检查——一旦上发版脚本即切回本模型。

### 发版期（脚本一条龙）

```text
scripts/release（本地 / CI 同一份）
  1. precheck    工作区干净、在主分支、与远端同步
  2. compute     从提交历史按 type 矩阵推导 next version（feat→minor，fix/perf→patch，BREAKING→major）
  3. changelog   从同一段提交生成 CHANGELOG（方法见 changelog.md），禁手写条目
  4. bump        改版本字段（Java: versions:set-property 改 <revision>；前端: 改 package.json——只允许脚本改）
  5. tag         git tag vX.Y.Z + 发版提交 chore(release): vX.Y.Z（--no-verify 过 freeze 门禁）
  6. publish     本地默认 --dry-run 只打印计划；CI 带凭据才真 deploy/publish
```

**护栏四条**：
- 版本字段写权独占发版脚本，AI / 人禁改。
- BREAKING 必须显式标记（`!` 或 footer），major 必过人。
- tag 即真相源，已发版本不可重发（同版本号构建幂等失败）。
- 发布单一路径，只有发版脚本能 deploy/publish。

## 三、多模块版本布局与一致性

### 布局选型：`${revision}` 锁步（推荐）vs 字面版本（存量）

- **`${revision}` 锁步**（Maven 3.5+ CI-friendly versions）：父 pom `<properties><revision>` 唯一声明，全部模块 `<version>${revision}</version>`，模块间依赖 `${project.version}`——一处升、全部自动跟，「parent ref 漏跟」**结构性消灭**，`check-pom-version-sync.sh` 不再需要。
- **字面版本**（存量布局）：模块 `<version>` 写死——一致性靠 `check-pom-version-sync.sh` 提交前拦（任何 pom.xml 变更即触发：① 子模块 `<parent><version>` == 父 pom 自身版本，② 父 pom `<properties><xxx.version>` == 对应子模块自身版本）。

### 两类「版本耦合」别混（漏跟的根因，字面布局下仍成立）

| 耦合 | 是什么 | 能不能消掉 |
| --- | --- | --- |
| **Maven 继承 parent ref**：父 pom `<version>` 变了，子模块 `<parent><version>` 必须跟 | Maven 机制——不一致要么编不过，要么静默解析到本地仓旧父 | 绕不开，只能自动化：锁步仓用 `${revision}`；字面仓靠 `check-pom-version-sync.sh` 拦 |
| **依赖版本属性**：子模块 `<version>` 与父 pom `<properties><xxx.version>` 是**同一事实的两处声明** | 双真相源——漏一处，下游 dependencyManagement 静默解析旧版 → 「下游/容器拿到旧产物」 | 能消掉：模块 `<version>` 引用父属性（单真相源），改版本只动一处 |

> **不是「子迭代→父迭代」的级联**（字面布局）：父 pom 属性是子模块版本在下游暴露的唯一声明，模块升版后它必须跟着变；父 pom 自身版本（聚合器）独立于各模块版本，不因某模块改动而 bump——只发生在框架层/依赖管理本身变化时。

### 版本变更位置参照（发版脚本 / 存量 bump 模式都用）

- **Maven `${revision}` 布局**：只改父 pom `<properties><revision>`——`mvn versions:set-property -Dproperty=revision -DnewVersion=X -DgenerateBackupPoms=false`。**禁 `versions:set`**：它对 `${revision}` 布局支持不完整，历史版本会把子模块 parent ref 的 `${revision}` 改写成字面量，破坏锁步布局。
- **Maven 字面布局**：改动模块自身 `<version>` **和**父 pom 对应 `<xxx.version>` 属性两处同步（同一事实）；父 pom 自身升版则全部子模块 parent ref 同步。
- **下游仓**：被引用模块发新版后，下游对应版本属性同步升到新版本；传递依赖无需显式版本属性，但需确认传递链解析正确。
- **前端（package.json）**：改动包的 `version` 字段——package.json 是版本唯一声明。**lock 不是版本文件**：pnpm/yarn lock 不含应用自身版本、bump 后不变；npm 的 package-lock.json 含应用版本，残留旧值属漂移但不影响构建，重生成或忽略均可。
- **浏览器扩展（manifest.json）**：`version` 字段。

### 验证（发版 / 发版后）

- 发版脚本跑通：compute → changelog → bump → tag → publish 各步成功（本地 dry-run 先预览）。
- 被引用模块新版本产物可拉取（deploy BUILD SUCCESS），下游编译解析到新版本、无旧产物残留。
- 容器重建后启动无 `FileNotFoundException` / 版本冲突。

## 四、前端 monorepo（pnpm）落地：release-please（单选）

- **release-please（manifest 模式）**：直接消费 Conventional Commits——合并进主分支后自动开 release PR（逐包版本 + 逐包 `CHANGELOG.md` 全算好），**人 merge 即发版**。本地可跑 `npx release-please release-pr` / `github-release`（与 CI 同一工具）。
- **单选理由（对 CHANGELOG 维护最省）**：从已有提交推导、**零附加物**——团队规范产出的提交就是版本与 CHANGELOG 的直接输入，CHANGELOG 维护零额外负担；release PR 是人拍板的落点，版本内容透明可改。
- 不选 **Changesets**：意图制要求每次改动附带一个 changeset 文件，AI 高频提交下是持续摩擦（未来确需逐包 bump 意图精控再引入）。
- 不选 **semantic-release**：monorepo 支持弱，且连「何时发」都自动化，违背「人只拍板何时发」原则。

## 五、Java 多模块落地：`${revision}` + flatten-maven-plugin

- 布局按第三节 `${revision}` 锁步；**必配 flatten-maven-plugin**（`updatePomFile=true` + `flattenMode=resolveCiFriendliesOnly`，flatten 绑 process-resources、flatten.clean 绑 clean），否则 install/deploy 出去的 POM 带占位符，下游解析失败。
- 日常构建：`mvn -Drevision=X.Y.Z-<sha>` 注入构建身份（或保持 `-SNAPSHOT` + 镜像 tag 带 sha），只 `install` / 打镜像、**不 deploy**——deploy 是发版动作，非 SNAPSHOT 构建号产物是不可变 release，逐提交 deploy 会污染制品库。
- 镜像 tag 用 `X.Y.Z-<sha>`：构建产物天然可追溯到 commit。
- 发版：第三节「版本变更位置参照」的 `versions:set-property` 路径 + 发版脚本一条龙（第二节）。

## 六、CHANGELOG 维护（记录层）

- **提交即变更日志**：CHANGELOG 条目从提交历史生成——release-please 自动（第四节）/ 发版脚本按 [changelog.md](changelog.md) 方法生成——禁手写条目、禁事后补；提交规范（[commit-convention.md](commit-convention.md)）是唯一上游。
- CHANGELOG 语气/格式可由项目根 `CHANGELOG_STYLE.md` 定制（生成方法与变体见 changelog.md）。
