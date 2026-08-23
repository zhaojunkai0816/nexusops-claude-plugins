# 插件能力脚本化（lint hook 系列）——待续

> 2026-08-23 起。目标：把各规范插件里「模式匹配可查、无需语义理解」的死规则提取成 lint 脚本 + PostToolUse hook，机械规则自动兜底、语义规则留给 skill + CRG。判据见 [插件开发规范](../rules/plugin-development.md)「选型判据」。
> java 已跑通模板（commit `ae0bc3d`，v0.7.0），后续插件按同构模式复制。

## 已完成

- **java 插件 lint hook**（模板跑通，v0.7.0）：
  - 结构：`hooks/scripts/java-lint.sh`（总入口：文件发现/过滤/聚合）+ `hooks/scripts/rules/` 一规则一文件（J01-J14 共 13 条，`_lib.sh` 共享 `emit_hits`，`_` 前缀不参与自动发现）+ `java-lint-hook.sh`（stdin JSON 解析，非 .java 静默跳过）。
  - 规则：javax→jakarta / junit4 / hutool / printStackTrace / System.out / 日志拼接 / saveOrUpdate / 单行 javadoc / 行尾注释 / 类级 @Validated / DTO 缩写 / 集合 List 后缀 / 手写防御性校验。
  - 验证：反例 13 类全命中、正例零误报；nexusops-base 全仓回归 98 条全为真实存量债、J01-J06/J08/J12/J14 零误报。
  - 精度处理（后续插件会复用的经验）：J11 豁免 `@ConfigurationProperties`（Spring 标准配置属性校验，非违规）；J10 剥字符串字面量后再匹配（URL/文案里的 `//` 不误报）。

## 未完成（按优先级）

1. **dev → master 合并 + push**（java lint 提交还在 dev；仓库约定 master 须含最新插件内容；push 后**重启 Claude Code** 生效——marketplace 缓存不自动刷新）。
2. **pytest 插件 lint**（价值最高）：Allure 注解完备性（每方法 `@allure.id`/`title`/`severity`，id 重复检测）、API 测试禁 `suite/sub_suite`、Epic/Feature/Tag 未走 `constants/allure.py` 常量（硬编码字符串检测）、AO 层红线（`ao/` 目录出现 `model_dump(`/`check_`/`TestContext`）、Service 层 `check_` 软断言、测试目录连字符检测。静态分析为主，建议 Python 实现（AST/grep 混合），规则契约同 java（`<行号>\t<码>\t<提示>`）。
3. **react 插件 lint**：硬编码色值（`bg-blue-500`/`#[hex]`/`rgba(`）、静态方法（裸 `message.success(`/`Modal.confirm(`）、`Number(id)`/`parseInt(id)`、`@reference "@/`、scoped css 缺 `nexusops-` 前缀。
4. **jacoco 插件覆盖率 ratchet 脚本**：`git diff` 变更类列表 → 解析 jacoco CSV → 对比缓存基线 JSON → 输出涨跌，自动化「新增/修改类覆盖率不下降」人工 ratchet。
5. **requirements-lint / changelog-gen**（锦上添花）：requirements 文档技术细节泄漏 grep 审计（`platform:*`/`@RequirePermission` 等）、conventional-commits → CHANGELOG 生成。
6. **既有 ainmm check 脚本收编**：`check-ai-signature.sh` 等三个「项目复制」模式脚本可升级为插件 hook/命令，免复制。

## 关键约束（做后续项时遵守）

- hook 失败**静默 exit 0**（plugin-development §五硬约束）；lint 反馈走 PostToolUse exit 2 → stderr 送 Claude（非阻断，编辑已落盘）。
- lint 只收**机械可查**规则；语义类（分层依赖/枚举 code+label/设计取舍）留 skill，不塞 lint。
- 版本/描述改动三处同步：`plugin.json` + 根 `marketplace.json`（逐字一致）+ 根 README 插件行。
- glob 陷阱：规则发现 glob 别写 `[0-9]*` 匹配字母开头文件名（java 踩过，改为 `*.sh` + `_` 前缀跳过）。
- 真实仓回归必做：每个新 lint 上线前拿 nexusops-base / devops-react / devops-pytest 全仓扫一遍，抽样核实高命中规则、消灭误报再发版（J11 误报即回归发现的）。

## 既有 bug / 已知边界

- lint 是行级 grep，不做完整语法分析：多行日志拼接（跨行 `+`）查不到；J10 行尾注释对 char 字面量剥离覆盖有限（`'a'` 已剥，转义 `'\''` 极端场景可能漏）。可接受——lint 是兜底非全量。
- nexusops-base 存量债 98 条（J13 56 / J05 29 / J09 10 / J10 3）不要求清——hook 只对新编辑文件即时反馈，存量按接触时改。
