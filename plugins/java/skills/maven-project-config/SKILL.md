---
name: maven-project-config
description: Maven 配置项目化（克隆即用）。当用户要「Maven 配置跟项目走、新克隆的仓库开箱能构建、统一团队 Maven 与 JDK 版本、加 Maven wrapper、锁 Maven 版本、加/修 enforcer 版本校验（锁 Maven 与 JDK 版本）、settings/镜像/私仓凭据放哪、checkstyle 配置拷贝后漂移检查、本地消费 sibling 基础仓脚本化、构建脚本裸调 mvn 想收口」时使用。不要用于：依赖版本选型与升级（java:maven-dependency）、模块自身版本 freeze/bump（project:version-management）、构建失败的代码层排错。
argument-hint: "[项目根路径，如：.]"
---

# maven-project-config —— Maven 配置项目化（克隆即用）

> **Windows 提示**：文中 `python3` 命令在 Windows 上按 `python3 → python → py` 择一执行。

唯一验收标准：**新机器克隆 + 装好 JDK，直接 `./mvnw install` 成功**——不靠口头约定、不靠本机手工前置。凡是「看文档才知道要装 / 要拷 / 要先 install 某个仓」的配置，都还没跟项目走。

可执行逻辑脚本化：随本 skill `scripts/` 分发漂移比对与 sibling 安装两个脚本，按 skill 实际安装路径调用。

## 一、五件盘点

逐件判定现状，缺口进第二步补装：

| 件 | 跟项目走的判据 | 不跟项目走的表现 |
| --- | --- | --- |
| Maven 版本 | 仓内有 mvnw + `.mvn/wrapper/`，distributionUrl 锁版本 | 文档写「装 Maven 3.9.x」，脚本裸调 mvn |
| 构建前置校验 | enforcer 在构建链上验 Maven/JDK 版本 | 版本只写在 PREREQUISITES 文字里 |
| settings / 凭据 | 仓内只有占位模板，真实凭据在本机或 CI | settings.xml / 镜像 URL 想进仓 |
| checkstyle 配置 | 仓根两件套与插件正典零漂移 | 手工拷贝，无漂移检查 |
| sibling 仓消费 | 一条脚本命令装好 sibling 依赖 | 文档写「cd ../base && mvn install」 |

盘点命令：看仓根有无 `mvnw`、`.mvn/`；grep 父 pom 链有无 `maven-enforcer-plugin`；grep 构建脚本有无 `command -v mvn` 后的裸调用；跑第五节的漂移脚本。

## 二、wrapper 落位

**要不要 wrapper（团队视角先判）**：wrapper 的价值是自动下载正确版本；代价是内网环境要多一套下载凭据（wrapper 只认 `MVNW_*`，不读 settings.xml）。团队已统一维护 `~/.m2/settings.xml`、CI 又自带 Maven 工具时，**只保留 enforcer 锁版本更省事**；内网镜像可匿名读、或需要离线自举时才加 wrapper。加 wrapper 时按下面执行：

```bash
mvn wrapper:wrapper -Dmaven=<团队约定版本>
```

- 提交 `mvnw`、`mvnw.cmd`、`.mvn/wrapper/maven-wrapper.properties`（只提交这三个，`maven-wrapper.jar` 按新式脚本无需入库）。
- 版本号与 CI 实际用的版本对齐，**问用户拍板**；distributionUrl 默认官方源，内网环境改内网镜像 URL（同样问用户）。
- `.gitattributes` 声明 `mvnw text eol=lf` / `mvnw.cmd text eol=crlf`，否则 Windows 克隆执行失败。
- **切换必须同批或紧随**：构建脚本 / CI 里的裸 `mvn` 不切 `./mvnw`，版本锁形同虚设。存量切换细节见 [references/ci-adoption.md](references/ci-adoption.md)。
- 落点校验：`.mvn` 所在目录即 Maven 认定的项目根（`${maven.multiModuleProjectDirectory}`）——父 pom 有基于它解析配置（如 checkstyle configLocation）的，加 wrapper 后全量构建一次验证。
- **前后端同仓（monorepo）**：Maven 根可在子目录（如 `server/`）——wrapper、`.mvn/`、聚合 pom 与 checkstyle 配置一并放该目录，命令写 `./server/mvnw -f server/pom.xml …`；`${maven.multiModuleProjectDirectory}` 随之等于该目录，构建脚本 / CI / Dockerfile 的调用点同步切换。

## 三、enforcer 双锁

构建即验版本，不让错误版本跑出半成品：

- `requireMavenVersion` 锁 Maven 最低/区间版本；`requireJavaVersion` 锁 JDK，取值与 compiler 插件的 `release` 对齐（同一事实一处）。
- 放入 `pluginManagement` + `plugins`（只入 pluginManagement 不生效）。
- **落位判定树**（按有效性排序）：
  1. 团队父 pom（多仓继承的那份）——一次生效全团队，首选。
  2. 各分组 pom 分别加——仓内自治，但同一规则重复 N 份，记 note。
  3. **聚合根 pom——无效**：`<modules>` 不是继承关系，聚合根插件不传给子模块，写了等于没锁。

无团队父 pom 且单模块仓：enforcer 直接落该 pom 的 build/plugins；多模块仓无父 pom 时各分组 pom 分别加（选第 2 档）。

规则选型（版本区间怎么定、dependencyConvergence 误报代价）见 [references/enforcer-rules.md](references/enforcer-rules.md)。

## 四、`.mvn/` 与 settings 红线

- `.mvn/maven.config` 只放不带敏感信息的延续参数（如 `-T 1C`），一行一个参数。
- **settings.xml / 镜像 / 私仓凭据永不进仓**：真实凭据放本机 `~/.m2/settings.xml` 或 CI 凭据注入；仓内最多放 `docs/` 下的占位符模板（`${env.MAVEN_USER}` 形式），并注明怎么落到各自机器。
- 用 wrapper 且内网镜像需鉴权时：凭据放项目内 gitignored 的 `.mvn/maven-wrapper.env`（模板 `.example` 入库），在生成的 `mvnw` 顶部加 3 行 source——不改 shell、便于团队分发；wrapper 重新生成后需补回这 3 行（Windows 用 `.env.cmd`）。
- 私仓发布坐标（`distributionManagement`）放团队父 pom 唯一定义处，业务仓继承，不在各仓重复。

## 五、checkstyle 接线与漂移检查

- 正典（唯一真相源）在本插件 `java:java-coding-style` 的 `references/checkstyle-comments.xml` 与 `checkstyle-suppressions.xml`，**不在下游仓建第二份维护副本**。
- 接线：两件套拷到仓根；父 pom 的 maven-checkstyle-plugin 用 `${maven.multiModuleProjectDirectory}/checkstyle-comments.xml` 引用（多模块仓根拷一份全模块生效）。
- 漂移检查（只读，不改文件）：

```bash
python3 <skill目录>/scripts/checkstyle_drift.py --repo-root .
```

- 出参：每个文件一行 `EQUAL` / `DRIFT（差异行数 + 前几行摘要）` / `MISSING(仓根)` / `MISSING(正典)`。
- 退出码：0 零漂移；1 有漂移或缺件；2 路径错误。
- 漂移处置：先 `diff` 给用户确认再以正典覆盖——下游可能在 suppressions 里有意定制；覆盖属用户拍板项。插件正典升级后，在下游仓复跑本脚本。

## 六、sibling 本地消费链

多仓协作里基础仓（团队 base）尚未发布到私服时，下游靠本地 `mvn install` 消费。把它脚本化进项目：

```bash
bash <skill目录>/scripts/install_sibling.sh --sibling ../base [--modules a,b] [--with-tests]
```

- 优先用 sibling 仓自己的 `./mvnw`（有 wrapper 则版本一致），无则回退系统 `mvn`。
- 默认 `-DskipTests`；`--modules` 传模块目录时走 `-pl <模块> -am install`。
- 出参：判定行 `SIBLING-INSTALLED <范围>` / `SIBLING-INSTALL-FAILED <原因>`。
- 退出码：0 成功；1 构建失败；2 sibling 路径不存在或 mvn 不可用。
- 落位：技能脚本只是通用实现；项目内建议固化为 `scripts/install-base.sh` 薄封装（默认 sibling 路径写进项目配置），AGENTS / README 只写封装入口。

## 判例（正反对照）

<Good>
新仓接入：盘点缺 wrapper 与 enforcer → `mvn wrapper:wrapper -Dmaven=3.9.9`（用户确认版本与内网镜像）→ enforcer 加进团队父 pom 锁 Maven 3.9+ / JDK 25 → 构建脚本全部切 `./mvnw` → 漂移脚本报 EQUAL 入 CI 巡检 → 新机器克隆后仅 `./mvnw -DskipTests install` 即通过，README 无需讲前置。
</Good>

<Bad>
wrapper 加了但 CI 与 build 脚本仍裸调系统 mvn（两者版本可能不同，锁虚设）；enforcer 写进纯聚合根 pom（modules 不继承，等于没写）；settings.xml 连镜像凭据一起提交进仓；checkstyle 文件在各仓各改各的，正典升级后无人知道哪份是准的。
</Bad>

## 验证清单（克隆即用五问）

- [ ] 新克隆无任何手工步骤，`./mvnw -DskipTests install` 通过（sibling 依赖已脚本化或已发布私服）
- [ ] wrapper 锁的 Maven 版本与 CI 一致，构建脚本 / CI 已全部走 `./mvnw`
- [ ] enforcer 在有效落位（非聚合根），JDK 取值与 compiler release 一致
- [ ] 仓内零凭据零真实镜像配置；settings 模板只有占位符
- [ ] checkstyle 两件套与插件正典零漂移；漂移检查已入巡检
