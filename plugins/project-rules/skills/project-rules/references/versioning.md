# 版本规范（SemVer）

> [SemVer](https://semver.org/lang/zh-CN/) — `主版本号.次版本号.修订号 (Major.Minor.Patch)`，如 `1.2.3`。

## 版本号递增规则

- **主版本号 (Major)**：做了不兼容的 API 修改时递增，并将次版本号、修订号重置为 0。
- **次版本号 (Minor)**：向下兼容的功能性新增时递增，并将修订号重置为 0。
- **修订号 (Patch)**：向下兼容的问题修正时递增。

## 关键规则

- **格式**：`X.Y.Z`，X / Y / Z 均为非负整数，禁止数字前补零（`1.01.0` 错误）。
- **初始开发**：`0.y.z` 用于初始开发阶段，API 可能随时变动；`1.0.0` 标志公共 API 稳定。
- **先行版本**：稳定版本后用连字符 `-` 加标识符，如 `1.0.0-alpha` / `1.0.0-beta.1`；优先级低于对应稳定版本。
- **构建信息**：版本号后用 `+` 加标识符，如 `1.0.0+20260630`；比较优先级时忽略。
- **不可变性**：已发布版本内容禁止修改，任何修改须发布新版本。

## 版本比较

从左到右依次比较 Major / Minor / Patch，第一个不同数字决定优先级；三者都相同则先行版本低于稳定版本：

```text
1.0.0-alpha < 1.0.0-alpha.1 < 1.0.0-beta < 1.0.0 < 1.0.1 < 1.1.0 < 2.0.0
```

## 项目现状

当前处于 `0.y.z-SNAPSHOT` 初始开发阶段，**永远不突破 `1.0.0`**（API 尚未稳定，保持 `0.y.z` 开发版本）。各模块按改动独立 bump 修订号，不再全员统一版本。

## 开发期版本操作规则（每次改动 bump）

> 解决「改了 base 但下游/容器拿到旧 jar」的缓存问题：用版本号变化强制 Maven 重新解析、Docker 重建镜像，杜绝快照缓存复用。

### 规则

- **每次改动 bump 修订号**：改了某 base 子模块，该模块版本 `0.0.N-SNAPSHOT` → `0.0.N+1-SNAPSHOT`。开发期只动修订号（patch 位），不碰次版本号/主版本号，永不突破 `1.0.0`。
- **只 bump 改动的模块**：未改动的模块保持原版本，不连带升。例：本次改了 core/web/security/observability/log，只这 5 个升 `0.0.2-SNAPSHOT`，persistence/cache/mq 等保持 `0.0.1-SNAPSHOT`。
- **下游同步**：base 模块升版后，引用它的下游仓（项目各后端，按项目实际）父 pom 里对应 `<项目-base-X.version>` 属性（按项目实际属性名）同步升到新版本。经传递依赖引入的模块（如 log 经 web 传递）下游无需显式版本属性，但需确认传递链解析正确。

### bump 要改的位置

1. **改动的子模块自身 pom**：`<version>` 元素升新版。
   - 有显式 `<version>` 的模块（web/observability/log/desensitize/encrypt/lock 等）：直接改版本号。
   - 继承父 pom 版本的模块（core/security 等无显式 `<version>`）：**加显式 `<version>`** 再升，不动父 pom 自身版本（避免连带未改模块）。
2. **base 父 pom 的 `<properties>`**：对应模块的 `<项目-base-X.version>` 属性（按项目实际属性名）升新版（供 `dependencyManagement` 解析内部 + 下游引用）。
3. **下游仓父 pom**（项目各后端，按项目实际）：对应 `<项目-base-X.version>` 属性（按项目实际属性名）升新版。
4. **base 父 pom 自身版本**：**不动**（保持 `0.0.1-SNAPSHOT`），子模块用显式 version 覆盖。

### 验证（Gate）

- 项目 base 模块（若有）`mvn -q install -DskipTests` BUILD SUCCESS（新版 jar 发布到 .m2）。
- 下游 `mvn compile` 通过（解析到新版本，无旧 jar 残留）。
- 容器重建后启动无 `FileNotFoundException`/版本冲突。

### 提交规范

- 版本 bump 与功能改动**同一次提交**（commit message 体现改动内容即可，版本号变化是配套）。
- 不单独提「chore: bump version」——它是改动的附属，不是独立动作。
