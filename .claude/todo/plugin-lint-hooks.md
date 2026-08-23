# 插件能力脚本化（lint hook 系列）——待续

> 2026-08-23 起。目标：把各规范插件里「模式匹配可查、无需语义理解」的死规则提取成 lint 脚本 + PostToolUse hook，机械规则自动兜底、语义规则留给 skill + CRG。判据见 [插件开发规范](../rules/plugin-development.md)「选型判据」。
> java 已跑通模板（commit `ae0bc3d`，v0.7.0），后续插件按同构模式复制。

## 已完成

- **java 插件 lint hook**（模板跑通，v0.7.0）：
  - 结构：`hooks/scripts/java-lint.sh`（总入口：文件发现/过滤/聚合）+ `hooks/scripts/rules/` 一规则一文件（J01-J14 共 13 条，`_lib.sh` 共享 `emit_hits`，`_` 前缀不参与自动发现）+ `java-lint-hook.sh`（stdin JSON 解析，非 .java 静默跳过）。
  - 规则：javax→jakarta / junit4 / hutool / printStackTrace / System.out / 日志拼接 / saveOrUpdate / 单行 javadoc / 行尾注释 / 类级 @Validated / DTO 缩写 / 集合 List 后缀 / 手写防御性校验。
  - 验证：反例 13 类全命中、正例零误报；nexusops-base 全仓回归 98 条全为真实存量债、J01-J06/J08/J12/J14 零误报。
  - 精度处理（后续插件会复用的经验）：J11 豁免 `@ConfigurationProperties`（Spring 标准配置属性校验，非违规）；J10 剥字符串字面量后再匹配（URL/文案里的 `//` 不误报）。
- **pytest 插件 lint hook**（同构复制 java 模板，v0.4.0）：
  - 结构同 java：`pytest-lint.sh` 总入口 + `rules/` 一规则一文件（P01-P12 共 12 条）+ `pytest-lint-hook.sh`（stdin JSON 解析，非 .py 静默跳过）。
  - 规则：Allure 注解完备性（AST：每 test_ 方法必填 title/severity/id + 文件内 id 重复检测）/ 标签混用（suite/sub_suite）/ Epic-Feature-Tag 硬编码字符串 / AO 层红线（model_dump/check_/TestContext/依赖 Service）/ Service 软断言 / Service 手搓 Request / Service 直用 api_client / 手写 attach / HTTP 200 判成功 / 测试目录连字符 / 裸 pydantic BaseModel / 直接 faker。
  - 验证：反例 12 类全命中、正例零误报；nexusops-devops-pytest 全仓回归 184 条（P01 86 / P06 51 / P03 43 / P07 3 / P09 1）全为真实存量债，与预调研 grep 计数逐一吻合；P02/P04/P05/P08/P10/P11/P12 零命中零误报。
  - 精度处理（后续插件会复用的经验）：P01 跳过 `@pytest.fixture`（fixture 恰以 test_ 命名不误报——回归发现）；`@smoke`/`@pytest.mark.smoke` 视为已满足 severity（项目约定自动映射）；P03 只查字面量调用、story 不查（中文名取自 requirements 是惯例）；P04 依赖 Service 的模式须覆盖 `from services.xxx import` 子模块形式；P06 排除字符不含 `.`（`models.TagRequest(` 带前缀手搓也要报）。

- **react 插件 lint hook**（同构复制 java 模板，v0.4.0）：
  - 结构同 java：`react-lint.sh` 总入口（.tsx/.ts/.css）+ `rules/` 一规则一文件（R01-R07 共 7 条）+ `react-lint-hook.sh`（stdin JSON 解析，非 .tsx/.ts/.css 静默跳过）。
  - 规则：Tailwind 原生色阶/任意值色类、css 硬编码色值（剥注释+var 兜底）、内联 style 硬编码色值、antd 静态方法（import 直导 message/notification + Modal.confirm 静态调用）、Snowflake ID 禁 Number()/parseInt()、@reference @ 别名、scoped css 缺 nexusops- 前缀。
  - 验证：反例 7 类全命中（含跨行注释/var 兜底/Number(width) 非 id/styles 豁免等边界不误报）；nexusops-devops-react 全仓回归 12 条（R05 11 / R04 1）全为真实存量债、零误报。
  - 精度处理（后续插件会复用的经验）：R02/R07 豁免 `styles/` 目录（token 绑定层，antd 原生默认兜底/全局工具类合法）；R02 剥跨行注释（css 注释里常引用 rgb() 示例）+ var(...) 兜底；R04 行首锚定 `^import`（feedback.ts 等文档注释里的示例 import 不误报）；R05 id 词尾边界（`Number(width)` 不误报）；ts 裸 hex 不查（avatarColor.ts 固定分类色板常量是文档注明的合法场景，只查 className/css/内联 style 三处）；css 自定义变量前缀规则噪声大（注释里 `--fix`/`--no-cache` 伪命中）不进 lint。

## 未完成（按优先级）

1. **jacoco 插件覆盖率 ratchet 脚本**：`git diff` 变更类列表 → 解析 jacoco CSV → 对比缓存基线 JSON → 输出涨跌，自动化「新增/修改类覆盖率不下降」人工 ratchet。
3. **requirements-lint / changelog-gen**（锦上添花）：requirements 文档技术细节泄漏 grep 审计（`platform:*`/`@RequirePermission` 等）、conventional-commits → CHANGELOG 生成。
4. **既有 ainmm check 脚本收编**：`check-ai-signature.sh` 等三个「项目复制」模式脚本可升级为插件 hook/命令，免复制。
5. ~~dev → master 合并 + push~~：与 memory「提交落 dev 不碰 master」冲突，按 memory 执行——dev push 即发布（消费方跟 dev），不动 master。

## 关键约束（做后续项时遵守）

- hook 失败**静默 exit 0**（plugin-development §五硬约束）；lint 反馈走 PostToolUse exit 2 → stderr 送 Claude（非阻断，编辑已落盘）。
- lint 只收**机械可查**规则；语义类（分层依赖/枚举 code+label/设计取舍）留 skill，不塞 lint。
- 版本/描述改动三处同步：`plugin.json` + 根 `marketplace.json`（逐字一致）+ 根 README 插件行。
- glob 陷阱：规则发现 glob 别写 `[0-9]*` 匹配字母开头文件名（java 踩过，改为 `*.sh` + `_` 前缀跳过）。
- 真实仓回归必做：每个新 lint 上线前拿 nexusops-base / devops-react / devops-pytest 全仓扫一遍，抽样核实高命中规则、消灭误报再发版（J11 误报即回归发现的）。

## 既有 bug / 已知边界

- lint 是行级 grep，不做完整语法分析：多行日志拼接（跨行 `+`）查不到；J10 行尾注释对 char 字面量剥离覆盖有限（`'a'` 已剥，转义 `'\''` 极端场景可能漏）。可接受——lint 是兜底非全量。
- nexusops-base 存量债 98 条（J13 56 / J05 29 / J09 10 / J10 3）不要求清——hook 只对新编辑文件即时反馈，存量按接触时改。
- nexusops-devops-pytest 存量债 184 条（P01 86 / P06 51 / P03 43 / P07 3 / P09 1）同样不要求清，存量按接触时改。
- nexusops-devops-react 存量债 12 条（R05 11 / R04 1）同样不要求清，存量按接触时改。
- pytest lint 已知边界：P02 识别 API 测试靠 epic_*/feature_* 路径启发（tests/api/ 直挂的旧文件不触发 suite 禁用，靠混用检测兜底）；P10 只查 `tests/` 下路径组件；P01 是文件内 id 查重（跨文件重复靠 allure 报告侧/CI 查）。
