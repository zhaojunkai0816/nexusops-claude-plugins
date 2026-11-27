---
name: maven-dependency
description: Maven 依赖全生命周期治理。当用户要「新增/删除/升级依赖、依赖版本该放哪、BOM/dependencyManagement 收敛统一版本、加第三方库选 scope、依赖冲突排查、版本收敛、多版本混引清理、依赖健康巡检/体检、升级第三方库评估影响面」，或 pom 依赖混乱想整理时使用。不要用于：Maven/wrapper/enforcer 构建配置项目化（java:maven-project-config）、模块自身版本 freeze/bump（project:version-management）、框架级整体升版（refactor:refactor-method）。
argument-hint: "[任务描述，如：新增 easyexcel 依赖 / 依赖体检 / 升级 jjwt]"
---

# maven-dependency —— Maven 依赖全生命周期治理

> **Windows 提示**：文中 `python3` 命令在 Windows 上按 `python3 → python → py` 择一执行。

依赖治理的唯一目标：**版本只有一个真相源，每个依赖声明位置可解释**。pom 里出现第二个版本说法（模块字面、兄弟 pom 属性、未定义占位符），就是漂移的开始。

边界（各归各处，本 skill 不越界）：

- 自身模块版本的 freeze/bump → `project:version-management` 与项目 versioning 规则。
- 红线拦截 → lint CLI 仓的规则流程。
- 漏洞审查 → `security:audit`。
- 框架级升版 → `refactor:refactor-method` 的 uplift 轨。

本 skill 只做依赖口径与收敛。

## 一、落位判定树

新增一个依赖前先判「版本真相源放哪」，按类型分四支：

1. **内部坐标**（本仓或 sibling 仓的模块构件）：真相源=目标模块自己的 pom → 本仓分组 pom 的 dM + 版本属性引用；模块 pom 引无版本。**禁**模块字面版本、**禁**引用兄弟 pom 定义的属性（属性只沿 parent 链继承）。
2. **第三方、团队多仓共用**（或属团队技术栈契约）：进团队父 pom（base 仓根）的版本属性 + dM，或 BOM import；下游仓零声明直接引无版本。
3. **第三方、仅本仓多模块共用**：进本组（分组 pom）版本属性 + 本组 dM；模块引无版本。
4. **第三方、单模块独用**：仍走分组 pom 属性化（模块字面属违规）；单模块仓无分组层时，属性与 dM 可直接放该 pom。

灰色判例：跨分组共用但**不属团队级**（本地开发工具类，其他仓不用）→ 各分组各自属性化（域内自治），属性注释互指同一版本；不硬拉进团队父 pom，避免 base 背本仓工具债。

## 二、scope / exclusions / optional 纪律

- **scope 判定**：只测试用 → `test`；容器/运行环境提供 → `provided`；编译不直接引用、运行时才加载（驱动、实现）→ `runtime`；默认 `compile` 不放宽。
- **exclusions**：每处必须带一行注释写「剔除哪个传递依赖 + 为什么」（防旧漏洞、防双栈、防日志实现冲突）；无理由的 exclusion 等于埋雷，不写。
- **optional**：只对「库型构件」用（给下游选择权）；应用模块内部依赖禁 optional（下游拿不到会运行时炸）。
- **删除依赖**：先查引用面（代码 import + 配置引用 + 反射/SPI 字符串），确认零引用再删；删后全量编译验证，不靠单模块编译通过下结论。

## 三、冲突排查与收敛

```bash
./mvnw dependency:tree -Dverbose -Dscope=runtime    # 有 wrapper 用 wrapper；无则 mvn
```

- 按模块缩小面（`-pl <模块> -am`）；输出重定向到文件再判读，别在控制台扫。
- 四类关键行（`omitted for conflict` / `omitted for duplicate` / `version managed from` / 箭头语义）、dM 仲裁规则、收敛三步法见 [references/conflict-resolution.md](references/conflict-resolution.md)。
- 收敛主战场在 dM 与属性——Maven 的 dM 仲裁优先于传递依赖 mediation，改模块声明顺序治标不治本。

## 四、健康巡检

一次性体检整个仓（纯静态，不调 mvn、不联网）：

```bash
python3 <skill目录>/scripts/dependency_audit.py --repo-root . \
  --sibling-root ../base --parent-pom ../base/pom.xml \
  --report .claude/reports/java/dependency-audit-<YYYYMMDD>.md
```

- 入参：`--repo-root` 仓根（缺省 `.`）；`--sibling-root` 内部坐标基准仓（可重复）；`--parent-pom` 外部父 pom（补有效属性/dM）；`--report` 落盘路径（缺省仅 stdout）；`--rules R1,R4` 跑子集；`--known-pairs` 扩展双栈/命名对照表。
- 规则集：R1 第三方字面版本 / R2 同 GA 多版本 / R3 未定义属性引用 / R4 内部版本混引 / R5 双栈坐标 / R6 命名口径分裂 / R7 文档版本漂移 / R8 悬空内部引用 / R9 属性跨 pom 复制。判定细节见脚本头注释。
- 退出码：0 零发现；1 有发现；2 环境错误（pom 缺失/XML 不合法）。**这是分析工具语义——禁止接进 pre-commit 当门禁**，拦截需求走 lint CLI 仓的规则流程。
- 报告落 `.claude/reports/java/`（首次落 `.claude/reports/.gitignore`：`*` + `!.gitignore`），不入库。

判读与修复排序：**先修会炸的**（R3 未定义属性、R4 混引、R8 悬空）→ 再修双口径（R9）→ 卫生项（R1/R2/R5/R6）→ 文档（R7）。修不修、哪些记 debt 由用户拍板。

## 五、升级专项

升级按 patch / minor / major / 框架级分四档：框架级（Spring Boot / Cloud / JDK 大版本线）出口到 `refactor:refactor-method` 的 uplift 轨，其余三档按 playbook 走。

- 四档判据、破坏性评估四步、团队 base 仓 ↔ 下游仓 4 处 bump 联动与回滚口径，统一维护在 [references/upgrade-playbook.md](references/upgrade-playbook.md)，本文件不复述。
- 发布动作（`mvn deploy`）永远由用户确认，本地 `install` 足够完成联动验证。

## 判例（正反对照）

<Good>
新增一个仅本仓两个模块用的库：版本属性 + dM 进分组 pom → 模块两处引无版本 → `dependency:tree` 确认解析到目标版本、无 conflict 行 → 全量编译 + 受影响单测 → 对应单元 CHANGELOG 记一条。体检报告 R1/R2 不新增。
</Good>

<Bad>
- 在 web 模块 pom 直接写 `<version>4.0.0</version>`，另一模块再写一遍（同 GA 两处字面，升级时漏一处）。
- 引用兄弟分组 pom 里定义的属性（Maven 属性不跨兄弟继承，解析成字面量占位符）。
- 升级时只改下游仓不动 base，base install 后下游仍解析旧版本。
- 用 `mvn deploy` 当本地验证。
</Bad>

## 验证清单

- [ ] 新依赖通过了落位判定树，版本真相源唯一（无模块字面、无兄弟 pom 属性引用）
- [ ] scope 合理，exclusions/optional 各带理由注释
- [ ] `dependency:tree` 无新增 conflict 行；同 GA 单版本
- [ ] 内部坐标版本与目标仓当前版本一致（audit R4 零发现）
- [ ] 升级批次有前后依赖树快照与测试证据；跨仓按 base→下游顺序验证
- [ ] 巡检报告落 `.claude/reports/java/`，修复排序经用户拍板
