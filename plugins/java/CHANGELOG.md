# Changelog

`java` 插件的版本变更记录，版本号与 [`plugin.json`](.claude-plugin/plugin.json) / [`marketplace.json`](../../.claude-plugin/marketplace.json) 同步；由 [`scripts/generate-changelog.sh`](../../scripts/generate-changelog.sh) 基于 git 历史生成，发版 bump 后重跑更新。

本插件由 java-coding、junit 演进而来，早期版本段包含其时期记录。

## 1.36.4 - 2026-12-02

### 变更

- 按写作风格报告落地编排资产化与祈使句改写

## 1.36.3 - 2026-12-02

### 修复

- 栈 hook 启动器安装提示改指 PREREQUISITES，doc 同步新命令

### 变更

- refactor!: 规则包下沉预设仓，hook 改通用 lint 命令
- feat(host)!: 市场 hook 切到 nexusops-host，删除五套适配器

## 1.36.2 - 2026-11-30

### 变更

- refactor(ainmm)!: knowledge 插件合并回 ainmm 为单一 ainmm-knowledge skill；日志落点锚定 git 项目根

## 1.36.1 - 2026-11-30

### 变更

- 去掉 nexusops-obs CLI、观测日志改项目级 .claude/logs、全仓删除 RATIONALE、ainmm-init 模板资产化 + git hook 安装脚本、清理署名口径与写作啰嗦

## 1.36.0 - 2026-11-30

### 变更

- 门禁收拢只写一次——Gate0-6 底稿单文件归 ainmm-init（门序/判定口径/各栈命令形态速查/前端可视化验证，init 直接 seed 项目 rules 自动加载），删 norms+java/react/vue 四份 gates 文件与 go/python Gate 命令节；质量门工具链配置归 project-scaffold（pyproject/依赖基线/black 迁移/golangci/Makefile 五模板迁入并吸收工具链纪律，python/go quality-gates 解散），references 分组 standards/+templates/，新增 /project:migrate 存量对账与迁移手动入口；栈 skill 零引 gates（项目 rules 自动加载+底稿兜底），agile-dev/autotest/code-review 引用面同步清理

## 1.35.0 - 2026-11-30

### 变更

- 陷阱清单收编 ainmm 统一维护——java/react/vue/pytest 底稿+general 迁 ainmm-init/references/pitfalls(init 自带自 seed,无底稿栈不预写);python/go 按付费准入删底稿与正文陷阱节;vue/react 踩坑返工收敛团队硬规则;栈 skill 零提项目侧 pitfalls(gates 只写对照陷阱清单);pitfalls-layout 落条目准入与升维付费制,self-improving 补复发升维路由

## 1.34.4 - 2026-11-28

### 新增

- 全 20 skill 内容深审与格式收敛——E/A/R 手术、机制解释收割 RATIONALE、注释机检接入

### 文档

- AGENTS.md 新增 skill 设计三原则（简洁至上/自由度匹配/单职责）与语义修改禁脚本纪律

### 变更

- 全仓 md 语法层修复，self-lint 接入 md-format 门禁第四步（第三方快照隔离）

## 1.34.3 - 2026-11-28

### 修复

- description 删除否定边界与归属路由，正文边界收敛为执行约束

## 1.34.2 - 2026-11-27

### 变更

- feat(ainmm,knowledge,project,agile-dev)!: 上下文初始化/生命周期/结构重组归位；project 初始化一步串骨架 + ainmm:init

## 1.34.1 - 2026-11-27

### 变更

- feat(ainmm,project,web)!: 版本管理迁 project、骨架合并为 project-scaffold、设计系统迁 web

## 1.34.0 - 2026-11-27

### 新增

- 注释标准新增 ORM 同文规则 S8

## 1.33.3 - 2026-11-26

### 文档

- 修复正文排版提醒并同步性能产物落点

## 1.33.2 - 2026-11-26

### 文档

- maven-project-config 补 wrapper 取舍与本地凭据文件

## 1.33.1 - 2026-11-26

### 文档

- maven-project-config 补充 monorepo 后端根约定

## 1.33.0 - 2026-11-26

### 新增

- 新增 Maven 配置项目化与依赖治理 skill

## 1.32.2 - 2026-11-23

### 修复

- 跨进程状态锁与事件一致性校验 + 合成 prompt 过滤

### 文档

- 收口 Gate 术语——域插件用语义名，编号只在交付链

### 变更

- Gate 术语收口同步升版

## 1.32.1 - 2026-11-23

### 修复

- skill 基线对齐 Boot 4/Jackson 3——历史写法下沉 reference - redis-cache：Value 序列化器换代 GenericJacksonJsonRedisSerializer（Spring Data Redis 4.x / Jackson 3，构造器签名核对过 4.1.0 javadoc），模板改 JsonMapper.builder() 风格，RCE 口径（NON_FINAL + 白名单）不变；java.time/Optional 内建免注册模块 - 新增 redis-cache-legacy.md：Boot 3 / Jackson 2 存量写法对照（双代差异表 + 旧模板段 + 升级迁移点），SKILL.md 主内容只留基线决断式答案、末行指路 - ddd-code-style：外部调用反例 RestTemplate 换 RestClient；java-autoconfigure：禁用定制器改基线名 JsonMapperBuilderCustomizer - java-pitfalls：Jackson 条目补定制器换代对照与 Redis 双代指针；新增「HTTP 客户端换代」条目（RestTemplate 全家 7.1 弃用 → RestClient / RestTestClient） - repo-lint 全绿；新 WARN repo-tombstone 命中为外部世界弃用知识，按规则保留
- 官方 hooks 规范对齐审计修复——门禁竞态 / Windows 覆盖 / 报告截断 / 压缩让路

## 1.32.0 - 2026-11-23

### 新增

- 全量插件补全 CHANGELOG 并接线发版维护
- Lombok 样板红线接线 + skill 补 record 优先判定（java 1.32.0）

## 1.31.7 - 2026-11-20

### 新增

- 命令调用统一为「命令 + 一段描述」，选项改交互问询

## 1.31.6 - 2026-11-20

### 变更

- 移除记忆规则生成并清理规则路径与正文日期

## 1.31.5 - 2026-11-20

### 新增

- 测试结果摘要并修正栈 lint 跨工具预检

### 修复

- 插件运行时文本改说人话并新增用户可见文案规范

### 变更

- 用 if 过滤无关 Bash 与栈 lint 触发
- 瘦身 Stop 与 SessionStart 重复探测

## 1.31.4 - 2026-11-19

### 修复

- 导出 nexusops-rules env 并清理死变量

### 变更

- 清理正文排版 WARN，incident 接入 devops-engineer
- 观测流水按会话×hook 分文件并补 sid

## 1.31.3 - 2026-11-18

### 文档

- 全量正文治理，524 处可读性 ERROR 清零

## 1.31.2 - 2026-11-18

### 新增

- 版本纪律改为 Unreleased 累积与发版提交锚点

## 1.31.1 - 2026-11-18

### 修复

- 构造器注入口径改为强制，注入规范措辞统一

## 1.31.0 - 2026-11-18

### 变更

- 装配 eslint/prettier/ruff 工具链并同步 ts 栈规则迁移
- feat(plugins)!: hook 适配器档位对齐 CLI 6.0.0（ERROR/WARN），文档口径统一全拼规则 ID

## 1.30.2 - 2026-11-17

### 变更

- 过程产物 untrack + git hooks 硬门挂载 + 脚本注释定标

## 1.30.1 - 2026-11-17

### 新增

- hook 观测日志时间改本地可读格式

## 1.30.0 - 2026-11-17

### 新增

- 参数上限与分层依赖确定性门，门禁输出补规则闭环指针

## 1.29.1 - 2026-11-17

### 新增

- 配置载体统一 project.yaml 三件套（hooks/repo-lint/ainmm/文档全量收口）

## 1.29.0 - 2026-11-17

### 修复

- 单测口径对齐 Boot 4.1 的 JUnit 6

## 1.28.0 - 2026-11-17

### 修复

- skill 全量评审修复——93 skill 按 skill-judge 静态评审后全量整改 + 25 插件 minor bump

## 1.27.0 - 2026-11-17

### 新增

- guardian 过程守卫插件 + 全适配器观测日志埋点与 stdin 模拟测试

## 1.26.1 - 2026-11-16

### 变更

- 移除 Knife4j 兼容路线，接口文档统一 springdoc 3.2

## 1.26.0 - 2026-11-16

### 新增

- 模板脚手架抽离与 Java 基线切 Spring Boot 4.1

## 1.25.0 - 2026-11-16

### 新增

- 测试按受影响集跑，禁止小修全量重跑

## 1.24.1 - 2026-11-16

### 新增

- Java 注释门去掉 @author/@date

## 1.24.0 - 2026-11-15

### 新增

- 补齐 AI 执行幻觉的确定性兜底——门禁健康探测/测试伴随提醒/仓库自检

## 1.23.0 - 2026-11-15

### 新增

- 注释规范升级——C4 访问器豁免、S5 扩展 @Operation、新增 S7，登记 J29 注释门投影

## 1.22.0 - 2026-11-14

### 新增

- 登记 J27/J28 数据访问依赖收口规则，最低 CLI 2.9.0

## 1.21.0 - 2026-11-14

### 新增

- 字段约束升为需求一等载体——story 增字段约束表，R 编号贯穿契约/DB/测试对账

## 1.20.0 - 2026-11-14

### 新增

- 铺开批次 1 首个 eval case（分层订单接口：Javadoc 门 + @Schema 铁律 + DDD 归层三指纹）+ vue Δ+1.000 回填
- 注释门与 @Schema 铁律升为无条件默认标准——eval 实测条件式表述在裸上下文不迁移，主文顶部立「默认强制标准」块 1.20.0

### 修复

- eval 超时预算纪律——重插件链式加载提 timeout 900s + eval-report 整臂全异常标 Δ 无效

## 1.19.5 - 2026-11-14

### 新增

- API 设计规范补自定义请求头命名约束（禁 X- 前缀，RFC 6648）并升版 1.19.5

## 1.19.4 - 2026-11-13

### 新增

- project.local KEY 去掉组织品牌前缀

## 1.19.3 - 2026-11-12

### 修复

- Stop 复查只拦 B 红线，W 交 PostToolUse（不再每轮复读）

## 1.19.2 - 2026-11-12

### 文档

- 修正 README 中已退役的 .py hook 脚本引用
- 手动全量扫描补 --respect-gitignore 建议——gitignored 构建产物默认在枚举面内（java 1.19.2 / react 1.9.2 / vue 1.9.2）

## 1.19.1 - 2026-11-11

### 变更

- 清理 hook 适配器死代码与 hook-status 运行时残留

## 1.19.0 - 2026-11-11

### 变更

- feat(plugins)!: hooks 全部接入 nexusops-rules CLI，Python 引擎退役

## 1.18.0 - 2026-11-11

### 新增

- lint 规则 AST 精查——tree-sitter 探测后取用 + stdlib ast 深化

### 修复

- hook 状态落点归 git 仓库根，时间改本地可读格式

## 1.17.0 - 2026-11-11

### 新增

- hook 分层防线加固——Stop 收尾复查/PreToolUse 门禁/失败模式开关

## 1.16.2 - 2026-11-10

### 新增

- 领域服务改用 @Service 装配，删除 web 装配 Config 反模式

## 1.16.1 - 2026-11-10

### 修复

- 补齐 Windows/macOS 跨平台兼容

## 1.16.0 - 2026-11-10

### 新增

- lint 规则 Python 化并强制标准（P0-P2 全量）

## 1.15.3 - 2026-11-10

### 文档

- 补充共享根包 split package 取舍与归零路径

## 1.15.2 - 2026-11-10

### 修复

- 收紧 DDD 四件套与 converter 判据

## 1.15.1 - 2026-11-10

### 文档

- 记录 MyBatis-Plus 3.5.17+ IService/ServiceImpl 包路径变更

## 1.15.0 - 2026-11-09

### 修复

- 全链 Windows 兼容——shell 形式调用 + python 解释器解析链 + mod 探测

## 1.14.0 - 2026-11-07

### 新增

- 测试源码分级豁免与中文 docstring 句号加固

## 1.13.1 - 2026-11-07

### 新增

- 机器私有信息收口 workspace.local、记忆本地化与生成 rules 瘦身

## 1.13.0 - 2026-11-06

### 新增

- 新增 Java 注释门标准并接入交付链

## 1.12.2 - 2026-11-06

### 新增

- 技术栈版本基线全量刷新，删除 modern-web-app

## 1.12.1 - 2026-11-05

### 新增

- marketplace/plugin.json 描述精简为一句话说明

## 1.12.0 - 2026-11-04

### 新增

- 性能考虑设为编码必做，性能测试按栈拆分并新增 Gate5

## 1.11.1 - 2026-11-04

### 新增

- 测试代码纳入需求追踪——JUnit/Pytest/BDD/Vitest 用例带完整 ID；Python 注释纪律补齐

## 1.11.0 - 2026-11-04

### 新增

- 需求追踪标识符体系与码表/注释/OpenAPI 纪律——story 发号带域前缀、AC/R/BR/INV/D 可解析、错误码按限界上下文拆枚举

## 1.10.0 - 2026-11-04

### 新增

- java 新增 flyway-consolidate 迁移文件整合 skill——上线前按业务域收敛 Flyway 迁移（扫描分类+touch map 摸底→业务域划分设计拍板→终态式（默认）/拼接式生成→双库回放 schema+data dump 比对零差异硬门→存量库重置指引，上线后只前向禁合并），SKILL.md 单文件自包含 + scripts/ 3 脚本（classify_migrations 四类判别含版本冲突 exit 2 / touch_map 表归属摸底 / replay_verify --engine mysql|pg 参数化回放比对）+ known-bad-patterns 反模式十三·十四·十五（脚本落 scripts/ 文件不内嵌文档、必读内容不拆 reference 判据是条件性非行数、环境可变量命令流水线不进正文方法论留正文），marketplace db 条目回归 1.2.0 方法论原文修正中途提交带进的中间态，java 1.9.2→1.10.0

## 1.9.2 - 2026-11-04

### 新增

- 全量 32 插件 icon 落位——品牌标 Simple Icons 品牌色底/自研 Lucide 九种构图配方按域配色，ICON_MISSING 全清

### 修复

- 插件去项目关联成规并清存量——known-bad-patterns 新增反模式十二（「提炼自 …」来源归属整句删，项目名与团队泛化都不留/项目文档锚点禁/条件关联用团队 base 库泛称/外部开源借鉴只在 README 保留引用尊重开源）+ plugin-development 红线 Checklist 同步；存量清理 devops·python·java·project·code-review-graph·agile-dev·ainmm 的归属句与项目名锚点（python 1.1.0→1.1.1 / java 1.9.1→1.9.2 / project 1.6.0→1.6.1 / code-review-graph 1.7.0→1.7.1；devops 1.0.3、agile-dev 1.21.3 并入未推送同版本）

## 1.9.1 - 2026-11-02

### 新增

- skill 交付链接线补全——java 专项/文档注解/前端防护进装配清单 + 审查门触达面对照 + 反模式十一接线检查（agile-dev 1.18.0→1.19.0 / java 1.9.0→1.9.1）

## 1.9.0 - 2026-10-31

### 新增

- 跨表联查落位=Mapper 唯一例外——IService 收口/契约在 domain + 聚合两义澄清（1.8.1→1.9.0）

## 1.8.1 - 2026-10-30

### 新增

- 命名基准显式化——实体必带 Entity 后缀 + 转换器双端点名 PoEntity（1.8.0→1.8.1）

## 1.8.0 - 2026-10-30

### 新增

- DDD web→biz 签名口径 + converter 第一选择 + DTO 归位总表落进 skill（java 1.7.0→1.8.0 / agile-dev 1.17.0→1.18.0）

## 1.7.0 - 2026-10-30

### 新增

- 注释纪律接进编码路径——前端 Gate3 注释门+必覆盖对象清单、java DTO @Schema 前置铁律（vue 1.2.0 / react 1.2.0 / java 1.7.0）

## 1.6.0 - 2026-10-28

### 新增

- concurrency-guard 补虚拟线程开启后纪律（pin 载体/ThreadLocal 放大/禁池化），发版 1.6.0

## 1.5.0 - 2026-10-28

### 修复

- junit skill 测试 JVM 口径泛化——JDK 17 硬编码改「与编译目标同款（基线 21）」，发版 1.5.0

## 1.4.0 - 2026-10-24

### 新增

- 新建 autotest 插件——pytest/playwright/补测闭环三合一整合
- autotest-loop 双链驱动与测试分层边界——unit/autotest 双口径 label、四区 ROI 分级、防退化验收门（源自 gap 项目方法论反向填实）
- autotest 整合优化收尾 + agile-dev tester 一体补测接入 autotest 体系（1.9.0→1.10.0）
- 新增控制流结构与分支密度方法论——三轴复杂度预算+五手法 ref+J19/J20 lint 规则（1.3.0→1.4.0）

## 1.3.0 - 2026-10-21

### 修复

- ddd-code-style 补包结构白名单与最小示例 reference（java 1.2.0→1.3.0）

## 1.2.0 - 2026-10-21

### 新增

- CLAUDE.md 合并退役——项目指令单真相源 AGENTS.md（裁定 2026-10-21 一律删不留任何形态：独有通用内容并 AGENTS.md 对应段、Claude 专属移 .claude/rules/）；本仓删 CLAUDE.md（漂移差异先行合并）、ainmm update/reorg 改合并退役判定并加 prompt-audit//context 体检建议、pytest 硬编码项目约定引用删除、5 处「项目 CLAUDE.md」措辞双认、README 增消费侧上下文成本控制节并去个人绝对路径——官方文档优化待办 N1/N2/N4/N5 落地
- 官方文档优化第一批收尾——B1 claude plugin validate 入提交清单（全形态推广，AGENTS.md+rules checklist，jacoco 实测通过）；B3 栈绑定 23 skill 插 paths frontmatter 限定自动加载（java×16 /**.java、pytest×5+python /**.py、react 四扩展名；pytest-bdd 补 /**.feature 防 Gherkin 漏触发）；B4 skill-design 增 when_to_use 拆分规范 + 官方快照重拷 2026-10-21 版；B6 jacoco 三 skill 改裸命令优先、插件根解析降级（脚本路径仍解析，脚本内已 bin 优先）；B2 全量基线实测入档（java 1921/ainmm 1060/agile-dev 1023 居首，全启用 ~9.2k tok，paths 不减 always-on 注记）
- B2 always-on 裁剪第一轮（三大户 -707 tok/会话）+ B5 debug eval 试点——java 1921→1400（删 6 个 description「覆盖」内容清单段，本就踩 skill-design 反模式「description 绝不总结内容」+压超长开头，触发词原样保留）、ainmm 1060→919（3 个 command 巨型 description 压半，执行细节归正文）、agile-dev 1023→978（3 个 command 链路枚举压缩）；debug 插件新增 evals 试点两用例（间歇性失败排查/栈帧根因分析，llm criteria + tool_used skill-fired 双评分器，跑的时机由用户定），.gitignore 排除 evals/results/
- 官方文档优化第二三批收官 + 统一发版 11 插件——B7 marketplace 十插件 relevance 信号块（validate 过）；B8 userConfig 机制验证落地（ainmm AINMM_OBS_ENABLED 迁官方配置面板 + CLAUDE_PLUGIN_OPTION 优先 .env 回退零破坏，plugin-config.md 升三载体 userConfig 首选、下架插件例换 yuque，yuque/mysql 待窗口）；B9 agile-dev dependencies 九插件裸名声明（无 git tag 故不加约束）；B10/B17 code-reviewer+product-reviewer+uiux-reviewer 加 omitClaudeMd、code-reviewer 加 memory project（permissionMode 与 hooks/mcpServers 同为插件子代理忽略、skills 预载/isolation worktree/effort 评估否决有据）；B16 java/react README 增 LSP 搭配推荐；N6 ADR command-skill 双形态并存（存量 9 入口保留、新入口默认 skill）+ rules command 型恢复段；B11/B12/B15/B13/B18/N7/N8 评估结论关单（CLAUDE_PLUGIN_DATA 定位不匹不迁、fork 对指南型无意义、CRG bin/ 缓做等）；发版统一 bump ainmm1.4.0/agile-dev1.3.0/java1.2.0/react1.1.0/pytest1.1.0/python1.1.0/code-review1.2.0/crg1.3.0/skill-design1.1.0/jacoco1.1.0/debug1.1.0，manifest-check 全绿

## 1.1.1 - 2026-10-20

### 变更

- 产出物拆分改为信号触发档位制——不预设规模、默认最粗够用档、升档零成本

## 1.1.0 - 2026-10-20

### 新增

- 产出物组织规范推广至接口契约与领域知识——真相源分层+按业务域拆分

### 变更

- ainmm init 命令改全拼 initialize——防同名命令触发冲突

## 1.0.2 - 2026-10-20

### 修复

- java DDD 分层依赖方向纠错——调用方向与编译依赖方向分离，新增多模块 pom 依赖 reference

## 1.0.1 - 2026-10-20

### 变更

- 全量 skill description 按 skill-design 方法论修复——两段式边界+触发词前置+超长压缩

## 1.0.0 - 2026-10-19

### 变更

- 全量发布 1.0.0——30 个插件版本统一升 1.0.0 里程碑

## 0.14.0 - 2026-09-22

### 新增

- 新增 java-performance-coding skill（36 条高并发低 CPU 编码纪律，重构自京东技术编码实战技巧）+ lint W 档 J16-J18 性能提醒（Pattern 未静态化/SimpleDateFormat/循环内字符串拼接）

## 0.13.1 - 2026-08-29

### 修复

- 体检修复 P0×6+P1 批次——lint hook 存量误报/ainmm↔agile-dev 契约断裂/伪变量入口/cases-e2e 死链，13 插件发版

## 0.13.0 - 2026-08-28

### 新增

- 新增 java-api-doc skill——接口文档 swagger+knife4j 规范（提炼自 nexusops-base/platform swagger 实践）：栈与版本红线（knife4j-openapi3-jakarta starter=springdoc 系/swagger-annotations 2.2.19 对齐 knife4j 4.5.0 兼容矩阵父 pom 统一管/禁混 springfox 2.x 系注解——Boot 3 起不来同 javax→jakarta 断层）、注解纪律（类 @Tag 中文业务域分组/方法 @Operation summary 写业务语义不抄方法名 javadoc 与文档注解并存各服务各的读者/Request 与 Vo @Schema 带边界与 null 语义/内部端点 @Hidden/统一响应包装不逐方法堆 @ApiResponse）、配置收口（starter 默认 OpenAPI Bean @ConditionalOnMissingBean 覆盖点/packages-to-scan 防扫第三方端点/Bearer SecurityScheme doc.html Authorize 粘一次 token 全局生效/生产屏蔽双开关 knife4j.production+swagger-ui.enabled 缺一即递接口清单给攻击者）、防漂移与信息泄漏（改字段同步改文档注解/@Schema 不写真实敏感样例值掩码代替/Long 转 String 是 Jackson 层与文档注解无关），附 java-api-doc-templates 自建模板 reference（依赖骨架/SwaggerConfig 逐行口径/SecurityScheme/yml 开关/注解样例/红线）；lint hook 移植 react 两档分流——B 红线档 exit 2 反馈强修、W 提醒档 hookSpecificOutput.additionalContext 注入不强制（存量 J01-J14 零改动 3 列输出缺省 B 向后兼容），新增 J15 W 档「@RestController 缺 @Tag/接口方法缺 @Operation」提醒（双向扫注解块两种注解序都认、@Hidden 类与方法豁免、遇方法签名停不跨方法、宁漏勿扰——platform 全量回归 20 条 W 全为真实存量债且存量 47 条 B 档行为零变化、OrganizationContextController 等已规范文件零误报）；互链 java-api-design 边界（防触发抢范围）/java-pitfalls 两条散点（springfox 混入 Boot3/生产忘关文档页）/java-gates 两档说明，plugin.json+marketplace.json 同步 0.13.0

## 0.12.0 - 2026-08-28

### 新增

- 新增 redis-cache skill——Redis 缓存使用规范（提炼自 nexusops-base cache 实践）：key 设计（namespace:key 命名空间统一拼接禁裸 key/多服务共享实例叠 spring.application.name 服务前缀防串读/key 用 String 序列化可读/禁 KEYS 遍历）、TTL 纪律（写缓存必带 TTL 禁永不过期/TTL 随机抖动防雪崩/正负缓存分离——查无也缓存空串标记短 TTL 防穿透且实体重建后自愈）、read-through 回源单点收口（禁各 Service 散写查缓存-回源-回填/热点 key 防击穿回源加分布式锁互斥——lock 而非 idempotent 的场景）、cache-aside 一致性（先更 DB 后删缓存禁先删后更/短 TTL 是最终一致底线/用户可感知更新顺手删缓存）、序列化红线（Value 用 JSON 禁 JDK 原生序列化/多态 NON_FINAL 必配 PolymorphicTypeValidator 白名单缺一即 RCE 或失效/缓存独立 ObjectMapper 禁污染 Web 全局实例/读写类型一致性 ClassCastException 固有约束）、Lettuce 缓存与 Redisson 锁并存各自连接各自配置前缀互不拽依赖、统一薄封装入口禁散用裸 RedisTemplate、Lua 脚本原子复合操作、什么不进缓存（大 value/高频变/强一致/敏感裸值）、Redis 抖动读链路回源降级不整体打挂，附 redis-cache-templates 自建模板 reference（序列化配置逐行口径/buildKey+RedisCacheOperations+RedisClient/read-through 正负缓存+cache-aside+热点锁互斥/Lua 执行器+红线）；java-concurrency-guard（锁语义与 Redisson 并存互链）/java-coding-style 互链

## 0.11.0 - 2026-08-27

### 新增

- 新增 java-sensitive-data skill——敏感数据三态隔离规范（提炼自 nexusops-base desensitize/encrypt 实践）：三态模型（DB 密文/内存明文/输出掩码各归其层，脱敏加密平级互不依赖）、内存必须明文（脱敏改对象值污染下游是反模式）、敏感字段分级处理矩阵、脱敏三档开关（全局 enabled/类 @DesensitizeIgnore 导出原始数据/线程级 runWithoutDesensitize API 封闭）、SM4-GCM 透明加解密（TypeHandler 写加密读解密 null 直通/KeyProvider SPI 可换 KMS/多密钥 TypeHandler 子类）、密文特性三连（IV 随机密文不固定禁唯一索引等值比较/精确匹配盲索引/模糊查询天然不支持走非敏感冗余字段）、XML 动态 SQL 显式 typeHandler 红线（#{} 旁路是加密最大漏洞）、解密失败降级（NULL 默认不泄密文脏明文/THROW 轮换期）、脱敏不当访问控制，附 sensitive-data-templates 自建模板 reference（策略枚举+注解/BeanSerializerModifier 序列化层拦截/ThreadLocal API 封闭/EncryptTypeHandler+盲索引+多密钥+红线）；java-pitfalls 三条散点/java-coding-style/java-logging/mybatis 互链

## 0.10.0 - 2026-08-27

### 新增

- 新增 java-concurrency-guard skill——防并发/防重/流量防护选型与使用（提炼自 nexusops-base lock/idempotent/ratelimit 实践）：四件套选型决策表 + 锁 vs 幂等关键辨析（锁生命周期跟方法走（短持有 finally 释+watchdog 续期）防超卖、token 生命周期跟 TTL 走（长持有方法结束不释）防连点，互用皆防不住）、@DistributedLock 规范（key 必含业务维度/watchdog 缺省 vs 显式 expireTime 语义/锁内只放互斥操作/勿绕过操作接口）、@Idempotent 规范（userScoped 叠用户维度/TTL 按业务节奏/token 禁主动释放/key 超长 MD5/fail-open 默认资金类 fail-close）、限流熔断（SpEL 维度/单机桶语义/熔断标外部依赖调用/主动拒绝≠系统故障）、通用坑（AOP 自调用不走代理注解失效/SpEL 丢业务量全局串行/防护≠事务）、三层防线（应用锁→幂等→DB 乐观锁 @Version 兜底）、拦截错误码皆业务级 200 可直显（呼应 java-error-handling），附 guard-templates 自建模板 reference（SpEL 解析器缓存+四注解四切面+TokenStore fail-open+红线）；mybatis/java-coding-style/java-pitfalls/java-error-handling 互链

## 0.9.0 - 2026-08-27

### 新增

- 新增 java-autoconfigure skill——Spring Boot 自动装配与公共库 starter 编写规范（提炼自 nexusops-base 15 模块装配实践）：装配姿势三档（默认装配 matchIfMissing/惰性装配与第三方条件对齐（base-mq 踩坑）/@Enable 注解）、条件守卫四铁律（@ConditionalOnClass 守门防 NoClassDefFoundError/Class 只判类路径须叠 @ConditionalOnBean（sso 三重守卫）/多重守卫缺一不可/装配级硬依赖不标 optional）、Boot 3 用 AutoConfiguration.imports 注册非 spring.factories、每个提供 Bean 标 @ConditionalOnMissingBean 给下游覆盖点+资源型 Bean destroyMethod、EnvironmentPostProcessor 零配置默认值注入（显式配置则退出）、SPI 接口+Noop 兜底+ObjectProvider 可选协作、复用 vs 防循环判据（成环复制不成环复用）、第三方封装（@Import 吞 @Enable/裸库 vs starter/pom 收窄）、库纯净性三红线、抽操作接口可测性，附 autoconfigure-templates 自建模板 reference；java-pitfalls optional 依赖条目/java-coding-style 规则来源/global-exception-handler 可选协作者注互链

## 0.8.0 - 2026-08-27

### 新增

- 新增 java-error-handling skill——异常体系与错误响应规范（提炼自 nexusops-base core/web 实践）：HTTP 状态码 vs 响应体 code 两层机制（业务级错误返 200+业务码）、ApiResult 统一响应体、异常三分层（Biz/System/Parameter+基类设计三要点：RuntimeException/int 不存枚举/code+message 收敛）、错误码分段（0/10000 参数/11000 认证/20000 业务+领域百位子段/30000 系统/90000 兜底）、@RestControllerAdvice 映射总表（JSR-303 双路/请求格式聚合/404 DEBUG/兜底两级）、高频坑（过滤器异常到不了 ControllerAdvice/认证三码先子类后父类/沿 cause 链查找/上传超限早于 Controller/异步异常不传播），附 error-infrastructure 与 global-exception-handler 两个自建模板 reference；顺手对齐 java-api-design 四节原「不把业务失败硬塞 200」与团队两层机制的矛盾改指回本 skill，java-coding-style/java-logging/java-validation/ddd-code-style 关联段互链

## 0.7.0 - 2026-08-23

### 新增

- 新增 PostToolUse 红线 lint hook——rules/ 一规则一文件 13 条机械规则（javax→jakarta/junit4/hutool/printStackTrace/System.out/日志拼接/saveOrUpdate/单行 javadoc/行尾注释/类级 @Validated/DTO 缩写/集合 List 后缀/手写校验），Edit/Write 落盘 .java 自动查、违规经 exit 2 反馈 Claude 即时修复；J11 豁免 @ConfigurationProperties、J10 剥字符串字面量防 URL 误报，nexusops-base 回归零误报

## 0.6.0 - 2026-08-23

### 新增

- 新增 REST API 设计原则 skill（0.6.0）

### 变更

- 移除feature-e2e-dev插件，迁移到agile-dev交付命令

## 0.5.0 - 2026-08-12

### 新增

- 新增 mybatis skill（MyBatis-Plus DAO 层编码指引）

### 变更

- junit 插件并入 java 插件，junit skill 归入 java:junit

## 0.4.0 - 2026-08-11

### 新增

- Gate 按栈拆到 java/react + 版本管理纳入规范

## 0.3.0 - 2026-08-11

### 变更

- 技术栈陷阱从 ainmm 挪到各栈插件

## 0.2.0 - 2026-07-29

### 新增

- 实现端到端引擎与e2e-loop飞轮，对齐阿里端到端交付2.0体系
- add ddd-code-style skill and update related docs
- 新增 lombok skill——样板代码先想注解

### 文档

- add mockito jdk compatibility troubleshooting section
- add mybatis-plus infra落地规范文档并更新描述
- 批量精简各插件与市场的描述文案，新增pytest单元测试skill文档
- 为所有技能文档新增user-invocable: false配置

### 变更

- 批量优化插件描述与文档细节
- 移除项目本地rules依赖，改用插件skill加载规则
- 替换微信通知插件为Bark通知插件，更新文档与配置
- 完成 java-coding/react-coding 插件重命名与迁移
- 拆分重构枚举/工具类/映射规范文档

## 0.1.0 - 2026-07-28

### 新增

- 批量新增 Claude Code 原子插件与业务引擎，更新市场清单
