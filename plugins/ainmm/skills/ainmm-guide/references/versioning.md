# 版本管理规范（SemVer + 开发期 bump）

> ainmm-guide 的版本管理方法论 reference。两部分：① SemVer 通用规则；② 开发期版本 bump 纪律（解决「改了模块但下游/容器拿到旧产物」的缓存问题）。
> 项目填实版（真实版本号、模块结构、当前版本策略）由 `ainmm:init` 生成到项目 `.claude/rules/versioning.md`。
> 落地：Gate0 提交前门禁用 [scripts/check-version-bump.sh](scripts/check-version-bump.sh) 强制「产品代码改动必须 bump 版本 + 写 CHANGELOG」。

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

### bump 要改的位置（按项目构建结构）

- **Maven 多模块**：改动的子模块自身 pom `<version>`；继承父 pom 版本的子模块加显式 `<version>` 再升（不动父 pom 自身版本）；父 pom `<properties>` 里对应 `<xxx.version>` 属性升版（供 dependencyManagement + 下游引用）；下游仓父 pom 对应版本属性升版。
- **前端（package.json）**：改动的包 `version` 字段升版。
- **浏览器扩展（manifest.json）**：`version` 字段升版。

### 验证（Gate）

- 被引用模块重新 install/发布成功（BUILD SUCCESS，新版产物发布）。
- 下游编译通过（解析到新版本，无旧产物残留）。
- 容器重建后启动无 `FileNotFoundException` / 版本冲突。

### 提交规范

- **版本 bump 与功能改动同一次提交**（commit message 体现改动内容即可，版本号变化是配套）。
- 不单独提「chore: bump version」——它是改动的附属，不是独立动作。
- Gate0 脚本 `check-version-bump.sh` 强制：产品代码改动必须同步 staged 版本文件 + CHANGELOG，缺则拦截。
