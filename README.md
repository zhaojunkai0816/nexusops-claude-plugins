# nexusops-plugins

NexusOps 团队的 Claude Code 插件 marketplace。参考阿里端到端交付 2.0 体系，落地为 Claude Code 插件：基础设施 + 原子能力插件（独立可调）+ 第三方 skill 收录（vendor 单一维护源）+ agile-dev 交付命令（design/dev 编排完整交付链）。

## 插件列表

### 基础设施

| 插件 | 说明 |
| --- | --- |
| [code-review-graph](plugins/code-review-graph/) | code-review-graph 图谱全套（hook + skill + mod）：git post-commit hook 提交即增量更新本仓库图谱 + /code-review-graph:setup :update :doctor 命令 + **code-review-graph 使用手册 skill**（30 个 MCP 工具选型/参数/陷阱 + 六大工作流 + **接入自理**——agent 确认后自装 CLI/配 .mcp.json+.mcp.json.example/register+build/装 hook，不甩用户 + CLI 参考 + FAQ 含上游 install 残留清理；agent 查图谱的方法论真相源）+ **mod 图谱新鲜度守护**（周期/git 操作后检测落后自动追平 + 常驻状态行健康常亮 + /crg 侧栏**操作台**——每仓 [更新/建图/重建/诊断] 按钮直接干活（反馈全在面板不弹 toast、[诊断] 面板内菜单选操作）、发现 workspace 未接仓一键接入 register+build+进配置、带状区自适应工具栏（状态着色+落后时[更新落后]一键修）+ CRG MCP 查询结果附着标注（落后时现场警示+立即更新）），依赖项目已建图谱 |

| [yuque](plugins/yuque/) | 语雀官方 MCP 接入（MCP 型，零 skill：.mcp.json 注册官方 yuque-mcp，npx -y 免安装）；token 不进插件仓库——${YUQUE_PERSONAL_TOKEN} 展开引用、真实 token 放 ~/.claude/.env（变量名 YUQUE_PERSONAL_TOKEN 源码核实，YUQUE_TOKEN 无效）。管语雀 MCP 通道，个人知识流水归 yuque-personal（独立 marketplace） |
| [mysql](plugins/mysql/) | MySQL MCP 接入（MCP 型，零 skill：.mcp.json 注册社区 mysql_mcp_server，uvx 免安装）；连接信息 ${MYSQL_*} 展开引用放 ~/.claude/.env（仅 MYSQL_USER 必填，DATABASE 不配=多库模式），上游警告 Claude Code 下项目 .env 不生效必须走 env 块；建议只读账号。管 MySQL 查询通道，库表设计与迁移方法论归 db |

### 原子能力插件（规范 + 技能 + agent，独立可调）

每个原子插件聚焦一种能力，含 agent（执行者，独立可调）+ 方法论 skill + 通用规范 skill/reference（去耦后跨项目适用）。agent 只引用项目本地 rules、不自带规则内容、不硬编码项目专属引用；通用规范进 skill/reference，项目专属规则留项目本地 .claude/rules/。各 agent 亦被 agile-dev 命令调度（design/dev，命名空间区分不冲突）。

| 插件 | agent | skills / references |
| --- | --- | --- |
| [java](plugins/java/) | （规范 skill + lint hook，无 agent） | ddd-code-style（+ mybatis-plus ref）+ java-coding-style（+ java-code-style/enum-convention/util-selection/java-pitfalls/control-flow ref——控制流结构与分支密度：三轴复杂度预算（嵌套深度/圈复杂度/重复模式）+ 五手法（卫语句/提取降维/表驱动/流式谓词/状态机显式化）+ 扁平 if 瀑布规则表化）+ java-validation + java-logging + java-error-handling（异常体系与错误响应：HTTP 状态码 vs 响应体 code 两层机制/异常三分层/错误码分段/全局异常处理器/过滤器与异步链路坑，+ error-infrastructure/global-exception-handler 自建模板 ref）+ java-autoconfigure（自动装配与公共库 starter：装配姿势三档（默认/惰性/@Enable）/条件守卫铁律（Class 只判类路径须叠 Bean）/Boot 3 imports 注册/@ConditionalOnMissingBean 覆盖点/SPI+Noop 兜底/第三方封装/库纯净性，+ autoconfigure-templates 自建模板 ref）+ java-concurrency-guard（防并发与防重：分布式锁 vs 幂等关键辨析（短持有续期防超卖 vs 长持有 TTL 防连点不可互替）/限流令牌桶/熔断状态机/SpEL key 业务维度/fail-open 取舍/AOP 自调用失效/三层防线（应用锁→幂等→DB 乐观锁），+ guard-templates 自建模板 ref）+ java-sensitive-data（敏感数据三态隔离：DB 密文/内存明文/输出掩码各归其层/脱敏只发生在 Jackson 序列化层不改内存值/SM4-GCM 透明加解密（TypeHandler 写加密读解密）/密文特性三连（IV 随机禁唯一索引、精确匹配盲索引、模糊查询天然不支持）/XML 动态 SQL 显式 typeHandler 红线/解密失败降级/密钥不进日志，+ sensitive-data-templates 自建模板 ref）+ redis-cache（Redis 缓存使用规范：key 命名空间+服务前缀隔离/TTL 纪律（禁永不过期/正负缓存分离防穿透/抖动防雪崩）/read-through 回源单点收口/cache-aside 一致性（先更库后删缓存）/序列化多态 NON_FINAL 必配白名单防 RCE+独立 ObjectMapper/Lettuce 缓存与 Redisson 锁并存各自连接各自配置/Lua 原子复合操作，+ redis-cache-templates 自建模板 ref）+ java-api-doc（接口文档 swagger+knife4j：knife4j-openapi3-jakarta starter 禁混 springfox/@Tag 分组+@Operation 业务语义 summary+@Schema 边界与 null 语义注解纪律/@Hidden 内部端点/starter 默认 OpenAPI Bean 收口/packages-to-scan/Bearer SecurityScheme 免手贴 token/生产屏蔽双开关/防漂移与 @Schema 不泄敏感样例，+ java-api-doc-templates 自建模板 ref）+ java-api-design（REST 设计原则：资源建模/幂等/序列化约定/版本 + 契约产出物组织：真相源随阶段切换·按业务域拆分·全局约定单一真相源，借鉴 CodeBuddy api-design-principles 蒸馏）+ mapstruct + lombok + junit（JUnit5 单测写法）+ flyway-consolidate（Flyway 迁移文件整合实操，上线前 `/java:flyway-consolidate` 调：扫描摸底→业务域划分设计拍板→终态式（默认）/拼接式生成→空库回放 schema+data dump 比对零差异→存量库重置指引；SKILL.md 单文件自包含，上线后只前向禁合并）+ **PostToolUse lint hook 两档分流**（Edit/Write 落盘 .java 自动查 19 条机械规则，B 红线档 exit 2 反馈强修 / W 提醒档 additionalContext 注入酌情：javax→jakarta/junit4/hutool/printStackTrace/System.out/日志拼接/saveOrUpdate/单行 javadoc/行尾注释/类级 @Validated/DTO 缩写/集合 List 后缀/手写校验 + swagger 文档注解提醒 J15 + 性能提醒 J16-J18 + 控制流提醒 J19-J20（嵌套 ≥5 层/else-if 链 ≥5 分支，W 档），rules/ 一规则一文件可扩展，javax/junit4 探测 Spring Boot 2 存量项目自动跳过，详见 [plugins/java/README](plugins/java/README.md)） |
| [react](plugins/react/) | （规范 skill + lint hook，无 agent） | react-coding-method（框架级通用方法论；项目特化技术选型靠 agent Grep 现状，不绑 UI 库/样式/构建框架）+ **PostToolUse lint hook**（Edit/Write 落盘 .tsx/.ts/.css 自动查 8 条机械规则，B 红线档 exit 2 反馈强修 / W 提醒档 additionalContext 注入酌情：Tailwind 原生色阶/任意值色类/css·内联 style 硬编码色值/antd 静态方法/Snowflake ID 丢精度/@reference @ 别名/scoped css 前缀（项目 .claude/react.yaml css_prefix 配置驱动，未配置不查）/布局 px 硬编码（提醒档），rules/ 一规则一文件可扩展，详见 [plugins/react/README](plugins/react/README.md)） |
| [vue](plugins/vue/) | （规范 skill + lint hook，无 agent） | vue-coding-method（框架级通用方法论，Vue 3 组合式 API 基线；项目特化技术选型靠 agent Grep 现状，不绑 UI 库/样式/构建框架）+ 专项四件套（vue-standards 编码规范：SFC 结构/命名/目录骨架/路由组织/ESLint 基线/注释三层 / vue-state-management：Pinia setup store/storeToRefs/$patch/readonly 导出/Vuex 存量 / vue-performance：v-if vs v-show/computed 拆分/虚拟滚动/路由懒加载·异步组件/shallowRef / vue-test：Vitest+@vue/test-utils/stubs·emitted 断言/jsdom 坑）+ **PostToolUse lint hook**（Edit/Write 落盘 .vue/.ts/.css 自动查 2 条机械规则起步：Snowflake ID 丢精度（B 红线档 exit 2 反馈强修）/ 硬编码色值（W 提醒档 additionalContext 注入酌情），rules/ 一规则一文件可扩展，待首个 Vue 项目实战扩充；Element Plus 无官方 CLI/MCP 不做独立收录插件，EP 高频陷阱进 vue-pitfalls 参考，详见 [plugins/vue/README](plugins/vue/README.md)） |
| [devops](plugins/devops/) | （纯规范 skill，无 agent） | 本地 Docker 部署规范双 skill + 插件级 Docker MCP（.mcp.json 注册 mcp-server-docker，配置见 mcp-docker ref）（不做生产 CI/CD）：docker（镜像选型 / Dockerfile / compose 编排三合一，SKILL.md 路由 + 红线速览，references 按场景分子目录、规范与全文模板分文件——docker-images：基础/中间件镜像清单 + REGISTRY 镜像源/禁 Docker Hub 裸名/**双架构纪律**（单架构源 tag 后缀制/架构敏感镜像 `${VAR:?}` 守卫+部署脚本注入/.env 禁配 `*_IMAGE`/QEMU 静默降级识别/buildx 交叉构建多平台 --push）/版本 pin 禁 digest；java/：宿主构建只 COPY/基础镜像 ARG 注入/禁 `# syntax=` 指令/非 root UID 1001/alpine vs ubuntu 用户语法坑/挂载点预建 chown/ENTRYPOINT exec 收 SIGTERM/JVM 两档，+ 生产/dev 全文模板含跨架构 ARG 形态；nginx/：React 两种进镜像（基础镜像 ARG 注入）+ nginx.conf 六条惯例 SPA try_files·剥前缀反代·resolver 127.0.0.11·host-gateway + alpine/pnpm musl 原生绑定补装，+ 全文模板；compose/：分层拆文件/固定 project name=网络名/跨 compose external network+脚本门控/memswap=memlimit 配额红线/healthcheck 全覆盖含 rocketmq bash /dev/tcp/rocketmq user root 坑/架构敏感镜像行守卫形态，+ infra·app 全文模板）+ deploy（部署脚本：公共库+薄壳/set -euo pipefail/架构解析注入镜像（uname -m 归一化→tag 后缀→幂等拼装，.env 禁配架构敏感镜像行）/应用镜像交叉构建 buildx --platform 多平台 --push/健康门控+失败自动回滚/裸网络 label 毒坑/构建产物校验门禁，+ deploy-common 与 build-image 全文模板 ref），详见 [plugins/devops/README](plugins/devops/README.md) |
| [ainmm](plugins/ainmm/) | （hook + 纯规范 skill，无 agent） | AI Native 成熟度评估 + 上下文脚手架：init 产 AGENTS.md/docs/MEMORY + 机制 rules 探索填实 + **可选模块按项目形态装配非全家桶**（**CRG 代码图谱接入/补全**——.claude/code-review-graph.yaml + .mcp.json/.mcp.json.example + register/build + git post-commit hook + code-exploration rule，确认后 agent 自理；版本模块（提交规范 + 版本纪律 + CHANGELOG 生成三合一，原 changelog 插件能力并入）+ Gate0 版本门禁仅版本化交付项目装、**敏捷需求文档骨架** requirements/spec/backlog + 落点约定 + .claude/rules/docs-convention.md 落点薄索引仅需求驱动项目装供 agile-dev 落盘交接、库/工具/纯文档项目走通用 docs 形态；AI 署名门禁与版本无关默认装）+ reorg 老项目重组 + update 增量同步漂移（含形态漂移对账 + CRG 五面对账 yaml↔工作区↔图谱↔hook↔.mcp.json）；ainmm-guide skill（评估五维度 ML1-ML5 / 提升路径）、ainmm-norms skill（协作规范 + **代码探索规范 CRG 优先**——结构性代码问题先查图谱再 Grep，repo_root 必传等硬约束 + 降级链，版本管理选装）、ainmm-self-improving skill（Self-Improving 持续学习闭环：任务收尾五类学习事件提取→判据路由落既有载体→update 效果回写→SOP ② 注入，零新载体）、ainmm-observation skill（自进化观测报告）；**插件级观测采集**（settings hook 快照 + mod 进程内补采——skill 真实展开/agent 真实启动与 offer/每 turn token 用量与瞬时上下文水位（ctx），全局台账 ~/.claude/observation/ 跨项目聚合，报告按 mod 优先快照兜底去重，AINMM_OBS_ENABLED=false 可关）。借鉴 AINMM 框架 + 淘天 AI Coding 工程化 + AgentLoop 经验自进化 |
| [autotest](plugins/autotest/) | （规范 skill + lint hook + mod，无 agent） | 自动化测试三合一：**接口测试**——pytest-api-autotest（hidden 接口测试一体：方法论总纲+开发全流程+架构审查三合一，规则 ref 7→4 收拢：structure（四层+建模+目录）/ assertion（响应+DB）/ allure / pitfalls——硬约束单一真相源，pitfalls 为 ainmm:initialize 的陷阱骨架契约）+ 开发全流程与架构审查收进同 skill（dev-workflow / case-design 四类接口用例设计合一 / architecture-review）+ bdd（Gherkin 业务流程测试，tests/scenario/ 目录、step_defs 免 test_ 前缀，+ gherkin 语法/step 定义/场景绑定/hooks 报告 4 份源码蒸馏 ref）+ unit-test（utils 单测+pytest-cov）+ **PostToolUse lint hook 两档分流**（Edit/Write 落盘 .py 自动查 12 条机械规则：B 档强修——标签混用/硬编码 Epic-Feature-Tag/AO 层红线/Service 软断言·手搓 Request·api_client/手写 attach/直接 faker；W 档提醒——Allure 注解完备+id 重复/HTTP 200 判成功/连字符目录/裸 BaseModel（依赖项目采用前提的规则不强拦），rules/ 一规则一文件可扩展）；**UI 自动化**——playwright-ui-autotest（选器/web-first 断言/自动等待/用例隔离/稳定性/失败分类/自愈（语义锚点 + 失败语义重定位 + 治愈人工复核）；+ local-app-verification ref：with_server.py 多服务器编排 + 侦察-行动 + networkidle 陷阱，借鉴 Apache-2.0 webapp-testing。项目特化靠 agent Grep 现状）；**补测闭环**——autotest-loop（原 jacoco-autotest-loop：覆盖率驱动 store/analyze/suggest/diff/trend 循环 + ROI 排队 + `.autotest-loop/` 工作区，skill 下挂 scripts + references + assets 脚手架）+ autotest-loop-cli（原 jacoco-cli：本地覆盖率 CLI 用法）+ **mod 覆盖率驾驶舱**（/jacoco-loop 只读面板：四区两态+刷新三时机+userConfig 两键，Claude Code v2.1.287+）；内置 `lib/nexusops-autotest-loop-cli.jar` 2.4.0（双源输入/项目维度/看板 `report serve`/默认排除实体类）+ `bin/` 挂 PATH（CLI 前身 nexusops-jacoco）+ **质量度量**——quality-metrics（unclebob crapper/mutator/dryer 外置 CLI 方法论：CRAP 风险排序/变异幸存/重复检测，已装则用未装不阻塞，见「外置质量工具族」）。覆盖率采集归 jacoco 插件，详见 [plugins/autotest/README](plugins/autotest/README.md) |
| [webapp-testing](plugins/webapp-testing/) | （纯方法论，无 agent） | webapp-testing（Web 应用交互实测引导，自研、流程借鉴 CodeBuddy webapp-testing：六步——检查项目→推断启动命令→后台起服务（PID/端口占用/就绪轮询/只清自己的进程）→分流（有前端走浏览器、纯 API 走 curl）→登录三策略（有头手动登录/cookie·token 注入/API 登录，Linux 无桌面降级，凭据不落盘）→playwright-cli 实测（快照/逐动作截图/录屏）出如实报告；Smart Context Awareness 先扫对话上下文跳过已知、确认一轮问完；+ app-lifecycle / login-strategies 2 个 ref）。管跑起来实测出报告，写测试代码归 autotest，浏览器 CLI 能力归 playwright-cli |
| [code-review](plugins/code-review/) | （纯方法论，无 agent） | code-review-method（审查者+被审者双视角，借鉴官方 superpowers；**按规模分诊审查深度**——小改动逐行深审/大改动浅审结构性问题并建议拆分、CRG 影响半径修正档位，借鉴 CodeBuddy ai-review 的 PR 规模分诊；单 skill 一体横切审查信号库 reference/——衍生自 awesome-skills/code-review-skill（MIT），已重构为中文信号库：通用缺陷含各栈高危模式 / 质量反模式 / 性能 / 安全 / 架构，扫到可疑维度按需读） |
| [performance](plugins/performance/) | （纯方法论，无 agent） | 跨栈通用两层：performance-testing（接口/服务负载：k6 场景脚本进 git、thresholds 超阈值退出码即门禁、明确不用 JMeter；场景分层 smoke/load/stress/spike/soak；环境与数据三要素；什么算过；基线建立与退化对比 `scripts/compare_baseline.py`）+ web-performance-testing（前端指标门：Lighthouse CI / bundle 体积 / Web Vitals / React Profiler·Vue DevTools 取证）。栈专项分布在各栈插件：java-performance-testing（JMH/JVM 取证）、python-performance-testing（profiling/内存）、db-performance-testing（EXPLAIN/慢查询）。管「怎么测、什么算过」，编码层怎么写才快归各栈性能 coding skill |
| [tdd](plugins/tdd/) | （纯方法论，无 agent） | tdd-method（红-绿-重构循环 + 铁律 + 反合理化清单；+ writing-good-tests（两原则/变异检查）+ green-strategies（Fake It/三角化/技术债交接，借鉴 CodeBuddy tdd-workflows）+ refactoring-triggers（量化触发器/坏味道→手法）3 个 ref）。纯方法论、与语言无关，具体写法查 java:junit / autotest 等 |
| [debug](plugins/debug/) | （纯方法论，无 agent） | debug-method（错误三轴分类 + 排查六步 + Five Whys + 假设评分制 + 策略选择矩阵 + 栈帧分析 + 分布式调试；+ error-taxonomy/hypothesis-driven-debugging/stack-trace-analysis/distributed-debugging 4 个 ref，借鉴 CodeBuddy error-debugging + debugging-toolkit 合并改造）。纯方法论、与语言无关，修复回归测试查 tdd:tdd-method |
| [project](plugins/project/) | （纯标准清单 skill，无 agent） | 标准（插件级 references/ 七份：java——Java17/Boot3.5/MyBatis-Plus3.5/MapStruct/PG+Flyway11/Knife4j4.5 版本表+必配/按需公共依赖+DDD 五模块；python——Python3.12+uv+FastAPI+pydantic v2+SQLAlchemy 2.0+Alembic+ruff+mypy strict+pytest+import-linter 版本表+必配清单+api/service/repository/models/clients 分层+Dockerfile 多阶段；react——React19+Tailwind4+vitest（UI 组件库未确定默认 shadcn/ui，禁手搓）；vue——Vue3+element-plus+Tailwind4+vitest（禁手搓）；vanilla——纯前端无框架 Vite+TS5+Tailwind4+原生 DOM/Web Components；autotest——uv 管包（强制，poetry/pip 存量必须迁移）必配依赖禁「按需补」+pytest.ini 四 marker+AO 四层骨架+pre-commit ruff 门禁（行宽单处配置，gitee nexusops 镜像源）；images——temurin 17-jre 宿主构建只 COPY 非 root/PG16/compose）+ 双 skill 操作标准：new（初始化正向对表落盘，必先用 AskUserQuestion 确认技术栈/UI 组件库/版本基线（未确认禁编码），收尾全局架构篇料齐即产 + 质量度量 CLI 机器级检查条件步）/ update（存量项目反向对账补齐：缺→确认补/漂→问不擅动/按需→跳，合并式不覆盖，换栈只识别指路，幂等）。与 /ainmm:initialize 分工——本插件管工程骨架、ainmm 管 AI 上下文；标准 How 归各栈插件单向引用不复制 |
| [security](plugins/security/) | pentester | secure-coding-method（攻击面防御清单：注入/输出编码/SSRF/文件/安全头与 Cookie/CSRF 五路/日志防泄漏；+ attack-surface-checklist / auth-patterns 2 个 ref（密码哈希/JWT/OAuth PKCE/会话/IDOR/限流），借鉴 CodeBuddy backend-api-security 改造）+ frontend-anti-tamper（前端反调试与反爬防护：该不该上的决策树 + 8 种 DevTools 探测器原理/误报面选型 + 惩罚渐进升级 + 分层反爬架构；+ detectors / punishment-design / defense-architecture 3 个 ref，锚定 disable-devtool 类通用方案泛化）+ pentest-method（授权渗透测试六阶段：授权三要素 P0 门槛/侦察/枚举/漏洞逐面验证/受控利用/报告；+ recon-and-enumeration / web-vuln-testing / report-template 3 个 ref，仅限已书面授权目标）。方法论三面：写安全防御 / 前端反爬 / 授权渗透验证；落码执行归 agile-dev:security-developer（必载 secure-coding-method），安全测试/渗透发现的问题交它修——轻量回归归 agile-dev:security-tester、完整复验归 pentester，非渗透形态审计归 code-review/security-review |
| [a11y](plugins/a11y/) | （纯方法论，无 agent） | a11y-audit-method（WCAG 2.2 A/AA 审查执行清单：POUR 四原则逐条 good/bad 对照 + 读屏走查脚本（VoiceOver/NVDA）+ 缺陷三级分级 critical/serious/moderate + 常见组件改法（模态焦点陷阱/live region/标签页/表单错误）；+ wcag-aa-checklist / screen-reader-walkthrough 2 个 ref。原 agile-dev 内 accessibility-specialist 专属清单，按原子能力分层提取）。深审执行者归 agile-dev:uiux-reviewer 的 a11y 深审模式（跨插件加载），浏览器实操归 chrome-devtools-mcp（已收录） |
| [chrome-devtools-mcp](plugins/chrome-devtools-mcp/) | （MCP server + 配套 skill，收录） | Chrome DevTools 官方 MCP 插件（Google Chrome DevTools Team，Apache 2.0，收录自上游 1.9.0）：装后 npx 拉起 DevTools MCP server（浏览器自动化/网络/性能/快照/lighthouse）+ 7 个配套 skill——chrome-devtools（工具总纲）/ a11y-debugging（web.dev a11y 审查）/ chrome-devtools-cli（shell 自动化）/ cookie-debugging / debug-optimize-lcp（LCP 调优）/ memory-leak-debugging（堆快照）/ troubleshooting。a11y 审查方法论归 a11y:a11y-audit-method、深审执行者归 agile-dev:uiux-reviewer，本插件管浏览器实操工具 |
| [db](plugins/db/) | （纯方法论，无 agent） | db-design-migration（schema 设计：选型矩阵/反规范化权衡/索引策略/多租户三模式 + 产出物组织：知识/工程分层·按业务域拆分·字段字典单一真相源·空库不预铺迁移体系 + 零停机迁移：Expand-Contract/NOT NULL 三步/Blue-Green 双写/回滚；+ schema-design / schema-deliverables / zero-downtime-migration 3 个 ref，PG 主 + MySQL 差异，借鉴 CodeBuddy database-migrations + database-design 改造）。补 architect 数据层深度 |
| [incident](plugins/incident/) | （纯方法论，无 agent） | incident-response（SEV 分级 + 先止血后根因响应流程 + blameless postmortem + on-call 交接；+ runbook-template / postmortem-template / oncall-handoff 3 个 ref，根因排查衔接 debug:debug-method、行动项沉淀衔接 ainmm rules/MEMORY，借鉴 CodeBuddy incident-response） |
| [product-design](plugins/product-design/) | （纯方法论，无 agent） | product-design-method（+ requirements-lifecycle/cases-e2e 2 个 ref，串联 pm- 系列产出工作流）+ pm-prd（写 epic `_index.md`）/ pm-story-split（拆 `story-*.md`，对齐三层体系）/ pm-brainstorm / pm-prioritize |
| [jacoco](plugins/jacoco/) | （纯 skill，无 agent） | **覆盖率采集专项**（2026-10 整合后瘦身）：jacoco skill（采集四档——单元/运行时/jar/Docker 出 `.exec` + Maven HTML + ratchet 门禁）。补测闭环/CLI 用法/驾驶舱已迁 autotest 插件（`autotest:autotest-loop` / `autotest:autotest-loop-cli` + `/jacoco-loop`），bin/lib 一并迁走，详见 [plugins/jacoco/README](plugins/jacoco/README.md) |
| [python](plugins/python/) | （规范 skill 集，无 agent） | Python 服务端（FastAPI）编码规范七 skill：python-quality-gates（工程四道闸：pyproject 单一真相源/ruff 格式+lint+import 排序/mypy strict/pre-commit 与 CI 同构/coverage ratchet/import-linter 分层契约/pip-audit+deptry/Gate1-4/存量 black 迁移，+ pyproject 全文模板、依赖基线准入、black 迁移 3 个 ref）+ python-coding-method（类型优先/边界模型化/FastAPI 分层落位/分批编码+Gate/Python 陷阱，+ FastAPI 落位、30+ 条陷阱 2 个 ref）+ python-api-design（pydantic v2 请求响应查询模型分离/统一错误结构与错误码/分页幂等版本/OpenAPI 契约，+ 模板 ref）+ python-data-access（SQLAlchemy 2.0 typed/session 事务边界/N+1/审计软删乐观锁/防注入/Alembic 纪律，+ SQLAlchemy 模板、Alembic 工作流 2 个 ref）+ python-async-runtime（async 禁同步阻塞/强制 timeout/TaskGroup/优雅关闭/GIL/分布式锁）+ python-testing（fixture 分层/TestClient/dependency_overrides/DB 事务回滚/respx/polyfactory/time-machine/契约测试）+ python-observability（logging+structlog/trace_id/访问错误日志/PII 脱敏/Prometheus）。Python 3.12 + uv + ruff + FastAPI + pydantic v2 + SQLAlchemy 2.0 + Alembic（工具链强制 uv + ruff，禁新项目 poetry/pip/black/isort/flake8，存量必须迁移），仅 FastAPI 栈；工程骨架标准归 project |
| [skill-design](plugins/skill-design/) | （纯方法论，无 agent） | skill-design-method（Agent Skill 设计方法论：**两层规范对照**——agentskills.io 开放规范基线 × Claude Code 扩展字段、写作基线取交集（name=目录名/description≤1024）+ 官方文档整篇快照随 skill 分发；三层渐进加载与描述列表预算（关键用例前置）；description 写法（只写触发条件不总结工作流 + 两段式边界）；构建三原则（泛化不过拟合/解释为什么/提取重复模式）；TDD 式构建（RED 压力场景记合理化借口→GREEN 最小→REFACTOR 堵借口）+ 四类型测试策略；评测驱动迭代（A/B 对照/Grader·Comparator·Analyzer 三角色）与六条局限适用判据（操作型 skill 触发率天然低等）；五种设计模式 Tool Wrapper/Generator/Reviewer/Inversion/Pipeline 选型与组合。蒸馏自淘天《Agent Skill规范、构建与设计模式》+ Claude Code 官方文档；自动化评测工具执行归官方 skill-creator/skill-upper） |
| [component-cli](plugins/component-cli/) | （纯方法论，无 agent） | component-cli-method（组件库知识 CLI 构建方法论：把自研组件库封装成 agent 可查询的离线 CLI——五个决策点（知识面优先级/数据源/版本策略/交付形态/命令命名）+ 六阶段路线（数据契约 → 抽取管线 → 运行时数据层 → 命令面 → skill·MCP·setup 接入 → 质量门与发布）+ 数据契约（MetadataStore/ComponentData/PropData，双语成对字段、跨版本稳定 schema、版本快照解析）+ 抽取管线（组件发现/props 表/示例/token/语义槽/变更日志，数据派生不手写、空 props 校验门、同步 fail-closed）+ 命令面（list/info/doc/demo/token/semantic/changelog + usage/lint/doctor/env + migrate + mcp/setup + upgrade，全局 --format/--version/--lang/--detail，JSON 契约、错误码、退出码 0/1/2）+ agent 接入（skill 何时用、MCP 工具与注解、setup 幂等写 Claude/Cursor/VS Code/Codex/GitHub Actions）+ 源适配（Markdown/TS 类型/Storybook/token/changeset）+ 质量门（抽取校验、测试无副作用、发布同步、版本对齐、spec 纪律）+ P0/P1/P2 陷阱；refs 含 data-contract/extraction-pipeline/command-surface/agent-integration/source-adapters/quality-and-release/scaffold-templates。管「怎么给自研组件库做 CLI」；查询 antd 现成能力用 antd 插件） |

### 第三方 skill 收录（vendor 单一维护源）

收集此前散落在 `~/.claude/skills`、`~/.trae-cn/skills`、`~/.agents/skills` 与 nexusops 项目 `.claude/skills` 的第三方/社区 skill——**vendor 原样收录**进插件（不改写内容），git 版本化、marketplace 分发，消灭多份手工副本（单一维护源）。与自研方法论插件分离；升级 upstream = 整目录替换 + bump version。各插件 README 记录了副本来源与新旧取舍。

既有插件的 vendor 增补：`code-review` += code-review-skill（awesome-skills 审查清单库，2026-10-20 已并入同插件 code-review-method 单 skill——无 upstream.json 本就非同步收录）。`code-review-graph` 历史描述声称的「4 个图谱配套 skill」从未落地（描述漂移，0.5.0 已修正），现以自研 **code-review-graph 使用手册 skill** 取代（30 工具 + 工作流 + FAQ，上游 4 个英文 skill 的中文超集）。**不收录** skill-creator——官方 marketplace 已有同名插件，避免双份。

**2026-10 起新约定：新收第三方 skill 一律单独插件**（不再往既有插件里塞）。每个收录插件目录放一个 `upstream.json`，记录"代码抄自哪个上游仓库哪个子目录、哪次提交"，以及唯一的本地适配（路径改写规则）；上游同步用 `scripts/upstream.py`：

```bash
python3 scripts/upstream.py check                  # 查所有收录插件的上游有没有新版本
python3 scripts/upstream.py diff <plugin-name>     # 核对内容 = 上游 + 已声明改写（查未登记手改）
python3 scripts/upstream.py update <plugin-name>   # 拉上游最新，整目录替换，自动重放路径改写
```

收录边界：上游**内容**（SKILL.md 正文 / references / data / 脚本逻辑）禁改；**配置**适配（装载路径、frontmatter 可见性等）允许，但必须走 `upstream.json` 的 `replacements` 声明（update 自动重放）或放插件层文件——未登记的手改会被 update 冲掉。

| 收录插件 | 上游 | 说明 |
| --- | --- | --- |
| [ui-ux-pro-max](plugins/ui-ux-pro-max/) | [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill)（MIT） | UI/UX 设计 skill 家族（skills_root 整目录同步，上游新增 skill 自动跟上）：主 skill 可搜索设计数据库（84 风格/192 配色/74 字体搭配/98 UX 准则 ×22 技术栈），`search.py --design-system` 产设计系统/`--domain` 深查/`--stack` 落地指南；姊妹 skill design-system（三层令牌+组件规格）/ui-styling（shadcn+Tailwind）/design（logo/CIP/横幅等物料）/brand/slides/banner-design；设计知识查询归它，产品设计流程归 product-design，前端编码规范归 react |
| [frontend-design](plugins/frontend-design/) | [anthropics/skills](https://github.com/anthropics/skills)（Apache-2.0，官方） | 前端设计美学：先定大胆美学方向再动手，字体/配色/动效/构图/氛围五抓手，避千篇一律 AI 味审美；原样收录零适配（可见性等配置由用户指定）；"有设计感"归它，设计知识查询归 ui-ux-pro-max，前端编码规范归 react |
| [antd](plugins/antd/) | [ant-design/ant-design-cli](https://github.com/ant-design/ant-design-cli)（MIT，官方） | antd 组件知识 CLI skill：`@ant-design/cli` 离线知识快照（antd v3-v6）——写码前查 API（info/demo/semantic/token/design.md）、doc/list 全量文档与组件清单、migrate 跨版本迁移 + changelog 对比、doctor/env/usage/lint 项目诊断、bug 反馈预览确认后提交；插件级 .mcp.json 内置官方 antd MCP（`npx @ant-design/cli mcp`，8 工具 2 提示词，配置变体见插件 docs/mcp.md）。管 antd 知识查询/诊断/迁移，React 编码方法论归 react |
| [vercel-composition-patterns](plugins/vercel-composition-patterns/) | [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills)（MIT，官方） | React 组合模式：复合组件拆布尔 prop / children 优先 render props / 显式 variants / 状态提升下放 / Context 窄接口 / React 19 禁 forwardRef，每规则 incorrect vs correct 对照 + AGENTS.md 聚合全文。管组件怎么组合、怎么设计可复用 API，性能优化归 vercel-react-best-practices，编码方法论与 lint 红线归 react |
| [vercel-react-best-practices](plugins/vercel-react-best-practices/) | [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills)（MIT，官方） | React/Next.js 性能优化 70 规则 8 类按影响分级（async- 消瀑布/bundle- 包体/server- 服务端取数/client- 取数/rerender- 重渲染/rendering- 渲染 hydration/js- 微优化/advanced- 进阶），每规则 incorrect vs correct + 影响量化 + AGENTS.md 聚合全文。管怎么跑得快，组件组合归 vercel-composition-patterns，编码方法论与 lint 红线归 react |
| [playwright-cli](plugins/playwright-cli/) | [microsoft/playwright-cli](https://github.com/microsoft/playwright-cli)（Apache-2.0，官方） | Playwright CLI 浏览器自动化：agent 经 playwright-cli 命令直接驱动浏览器（导航/填表/截图/数据提取/测试生成/tracing/video/storage state/request mock），快照落 .playwright-cli/ 文件不灌上下文，token 效率优于 MCP 形态；CLI 本体 npm 全局装、skill Setup 自理。管 agent 操作浏览器干活，写测试代码方法论归 autotest:playwright-ui-autotest，实测引导归 webapp-testing，MCP 形态归 microsoft/playwright-mcp（不重复收录） |
| [modern-web-app](plugins/modern-web-app/) | [CodeBuddy cb_teams marketplace](https://cnb.cool/codebuddy/cbteamsmarketplace)（复制适配，无公开 git 上游、不参与 upstream.py 同步） | Vite+React+TS+Tailwind+shadcn 脚手架：init-webapp.sh 一条命令产全配置新项目（Tailwind 3.4.19 带 shadcn 主题/40+ shadcn 组件预装/Radix 全依赖/路径别名 @//Node 20+ 自动 pin Vite/带 package-lock 可复现），已适配 ${CLAUDE_PLUGIN_ROOT} 绝对路径调用。管 shadcn 栈新项目脚手架，React 编码方法论归 react，设计知识归 ui-ux-pro-max，antd 栈项目用 antd |
| [lucide-icons](plugins/lucide-icons/) | [CodeBuddy cb_teams marketplace](https://cnb.cool/codebuddy/cbteamsmarketplace)（复制适配，无公开 git 上游、不参与 upstream.py 同步；脚本 MIT） | Lucide 图标 CLI：node CLI 搜/下/定制 1000+ 图标——search 模糊搜索、list/info 元数据、download 产 SVG 或全类型 React 组件（定制 color/size/stroke-width）、refresh 刷缓存（24h TTL，lucide-static 可离线）；首次用在 scripts/ npm install（Node ≥18，更新后需重装）。管图标资源获取（UI 禁 emoji 当图标），antd 项目 @ant-design/icons 知识归 antd，React 编码归 react |

### 外置质量工具族（unclebob 四库——非收录 vendor，机器级安装）

以下四库是 Uncle Bob（Robert C. Martin）2026 开源的质量度量 CLI 工具族，**不按收录流程 vendor**（非 skill 形态，机器级安装一次装多项目复用），由 skill 方法论接线消费：

| 仓库 | 干什么 | 接线 |
| --- | --- | --- |
| [unclebob/crapper](https://github.com/unclebob/crapper)（BSD-0-Clause） | CRAP 风险分 = CC² × (1−覆盖率)³ + CC，六语言，写 `.metrics/crap.edn` | `autotest:quality-metrics`——补测排队风险权重 |
| [unclebob/mutator](https://github.com/unclebob/mutator)（BSD-0-Clause） | 变异测试，幸存变异体 = 断言薄弱（运行时依赖兄弟 crapper） | `autotest:quality-metrics`——tdd 变异检查工具化 |
| [unclebob/dryer](https://github.com/unclebob/dryer)（BSD-0-Clause） | 结构重复检测（Jaccard 指纹），写 `.metrics/dry.edn` | `autotest:quality-metrics` + `code-review:code-review-method` 审查对照 |
| [unclebob/uml-viewer](https://github.com/unclebob/uml-viewer) | 动态 UML 可视化（CRAP/变异分着色，需 Clojure CLI + Java 21+） | 暂不接入（与 CRG 职能重叠；仓库暂无 LICENSE 文件，仅致谢） |

安装布局真相源：`autotest:quality-metrics` 第一节（`QUALITY_TOOLS_DIR` 缺省 `~/Code/open`，**mutator 与 crapper 必须同级**）；`project:new` / `project:update` 的初始化/对账流程含齐备检查步 + 项目 `.metrics/` gitignore 确认。集成裁定见 [docs/decisions/adr-20261103-quality-metrics-cli-integration.md](docs/decisions/adr-20261103-quality-metrics-cli-integration.md)。

### 敏捷交付命令 + 角色 agent 集

| 插件 | 说明 |
| --- | --- |
| [agile-dev](plugins/agile-dev/) | **交付命令**：`/agile-dev:director <任务>`（智能调度总入口：主会话当总监判任务性质选派角色、编排完整交付链，单点任务触敏感面/跨模块/改公共契约升格全链门控——agent 嵌套调度子代理不可用，编排一律主会话层）/ `/agile-dev:design <需求>`（主会话当 PO：调度 product-manager 脑暴 + 汇总定稿 + product-reviewer 产品评审门（质量五维含业务规则四查+规范质检），产定稿需规 story 落项目文档库）/ `agile-dev:dev <specId>`（主会话编排技术交付链：前置校验（需规过评审，未过补审）→architect 技术方案→前后端编码→**两段式评审门**（product-spec-reviewer spec 合规：漏做/多做/走样 → code-reviewer 工程质量）→部署/健康→测试覆盖（`--test` 测试补全：qa 一体补测——补测设计+落码+自验）→收尾（现场清理+知识沉淀判断））。**角色 agent 集**：16 个 `@agile-dev:<role>`（general-agent / product-manager / product-reviewer / uiux-designer / uiux-reviewer / architect / java-developer / python-developer / react-developer / vue-developer / security-developer / security-tester / product-spec-reviewer / code-reviewer / qa / devops-engineer）独立可调，只调单个角色做事（临时让 PM 脑暴需求、让 uiux-designer 出线框、让 uiux-reviewer 评界面视觉/审 a11y、让 code-reviewer 看 diff）不必拉起整条流水线。需规落 docs/requirements/、呈现详设落 docs/spec/（读 ainmm initialize 产的 .claude/rules/docs-convention.md 决定落点），工程产物落 .claude/specs/。测试（qa 覆盖核对）与运维（devops 部署/健康）是 dev 命令内调度环节，不单开命令 |

## 架构理念

三层设计（对应端到端交付 2.0）：
- **基础设施**：通知、图谱自动化等事件驱动 hook，无需语义理解。
- **原子能力插件**：每种能力聚焦一个插件（agent + 方法论 skill + 规范 reference），独立可调（`/<plugin>:<agent>` 或 `/skill`）。agent 亦被 agile-dev 命令调度，靠命名空间区分不冲突（仿官方 feature-dev 与 code-review 同名 agent 共存）。
- **敏捷交付命令**`agile-dev`：command 编排（不用 workflow 脚本）——design（主会话当 PO 调度 PM + product-reviewer 评审门产需规）、dev（主会话编排技术交付链，按 architect 方案调度），主会话调度角色 agent、阶段门控、产物落盘。线性链路用命令比确定性 workflow 灵活：按复杂度动态调度、门控失败当场返工/问用户。观测反哺交 ainmm（ainmm:ainmm-observation 自进化观测报告），不重复造 loop 飞轮。

Harness 约束（agent 读项目本地 `.claude/rules/`，不凭记忆）+ Spec 流水线（需求对齐→质检→方案→编码→自检→测试）+ 独立会话质检（对抗确认偏差）+ 观测反哺（ainmm 自进化观测）——对应 2.0 的"可追溯/可验证/可优化"。

## 安装

本 marketplace 托管在阿里云 codeup 私库，默认引用 `dev` 分支。在任意项目里跑：

```
/plugin marketplace add git@codeup.aliyun.com:nexusops/ai/nexusops-claude-plugins.git#dev
/plugin install <plugin-name>@nexusops-plugins
```

- URL 末尾 `#dev` 指定 `dev` 分支；不带 `#` 会拉仓库默认分支（master）。
- `<plugin-name>` 见上方插件列表，例如 `java@nexusops-plugins`、`agile-dev@nexusops-plugins`，可多次 `/plugin install`。
- 私库走 SSH，需本机已配 codeup 的 SSH key（能 `git pull` 该仓库即可）。

## 更新

发布方 push 新版本后，消费方刷新本地副本：

```
/plugin marketplace update
```

然后**重启 Claude Code**（marketplace 缓存不自动刷新）。

> 安装/升级的常见坑与症状速查见 [docs/troubleshooting/plugin-install-update.md](docs/troubleshooting/plugin-install-update.md)。

> **版本触发条件**：`marketplace.json` 每个插件带 `version` 字段，只有 `version` 变了才当作新版本下发。所以每次发版要 bump 对应插件的 `version`（`marketplace.json` 与该插件 `plugin.json` 两处同步），否则 push 了 `/plugin marketplace update` 也收不到更新。

### 启用全部插件（项目级样板）

逐条 `/plugin install` 太累，可在**项目根** `.claude/settings.json` 写一份，把 marketplace 和全部插件一次配齐。这份配置随项目走，团队协作者 clone 后信任该目录即被提示安装：

```json
{
  "extraKnownMarketplaces": {
    "nexusops-plugins": {
      "source": {
        "source": "git",
        "url": "git@codeup.aliyun.com:nexusops/ai/nexusops-claude-plugins.git",
        "ref": "dev"
      }
    }
  },
  "enabledPlugins": {
    "code-review-graph@nexusops-plugins": true,
    "java@nexusops-plugins": true,
    "react@nexusops-plugins": true,
    "devops@nexusops-plugins": true,
    "ainmm@nexusops-plugins": true,
    "autotest@nexusops-plugins": true,
    "webapp-testing@nexusops-plugins": true,
    "code-review@nexusops-plugins": true,
    "performance@nexusops-plugins": true,
    "tdd@nexusops-plugins": true,
    "debug@nexusops-plugins": true,
    "security@nexusops-plugins": true,
    "a11y@nexusops-plugins": true,
    "db@nexusops-plugins": true,
    "incident@nexusops-plugins": true,
    "product-design@nexusops-plugins": true,
    "agile-dev@nexusops-plugins": true,
    "jacoco@nexusops-plugins": true,
    "python@nexusops-plugins": true,
    "ui-ux-pro-max@nexusops-plugins": true,
    "frontend-design@nexusops-plugins": true,
    "antd@nexusops-plugins": true,
    "vercel-composition-patterns@nexusops-plugins": true,
    "vercel-react-best-practices@nexusops-plugins": true,
    "playwright-cli@nexusops-plugins": true,
    "modern-web-app@nexusops-plugins": true,
    "lucide-icons@nexusops-plugins": true,
    "yuque@nexusops-plugins": true,
    "mysql@nexusops-plugins": true,
    "skill-design@nexusops-plugins": true
  }
}
```

> 写到**项目根 `.claude/settings.json`**（不是全局 `~/.claude/settings.json`），配置进 git 跟项目走，团队成员 clone 后即生效。
> `ref: "dev"` 跟 dev 分支；要跟稳定版改 `"master"`。改完重启 Claude Code 生效。
> 私库走 SSH，需本机已配 codeup 的 SSH key。
> 不想要的插件把对应行删掉或改 `false` 即可。

### 上下文成本控制（消费侧瘦身）

每个启用插件的 skill，其 name + description（+ `when_to_use`，合计截断 1536 字符）**每轮常驻上下文**——本 marketplace 33 插件、70+ skill，全启用不是零成本。按项目实际控制：

- **按需启用**（最直接）：`enabledPlugins` 只开项目真用的栈；纯前端项目不必开 java/autotest/db/mysql。
- **`skillOverrides` 降为 `"name-only"`**：偶尔用、不想占描述预算的 skill，在 `.claude/settings.json` 里置 name-only（列表只留名字、不带 description；显式 `/调` 与 agent 语义加载不受影响）：

```json
{
  "skillOverrides": {
    "skill-name@plugin-name": "name-only"
  }
}
```

- **预算调节**（兜底手段）：`skillListingBudgetFraction`（skill 列表占上下文比例，默认偏小）/ `skillListingMaxDescChars`（单条描述上限）。
- **测量先行**：`/context` 看当前会话上下文构成，再决定裁谁（官方机制详见 `docs/references/claude/skills.md` skillOverrides 节）。

## 本机开发调试（可选）

在本仓库 clone 上开发时，可改用 `file` 源，改完即时生效、不用 push：

```json
{
  "extraKnownMarketplaces": {
    "nexusops-plugins": {
      "source": {
        "source": "file",
        "path": "<本机 clone 路径>/.claude-plugin/marketplace.json"
      }
    }
  }
}
```

> `path` 改成本机 clone 仓库的实际路径。改完重启 Claude Code 生效。
> 同一台机器全局 `extraKnownMarketplaces` 同名只认一个源：开发机用 `file` 源即时调试，别的项目/别的机器用 git 源跟随更新。

## 仓库布局

```
nexusops-plugins/
├── .claude-plugin/marketplace.json    # marketplace 清单
├── docs/                              # 项目知识库（docs/README.md 知识地图）：domain 概念 / decisions 设计裁定 ADR / references 参考资料 / topics 主题 / troubleshooting 排错
└── plugins/<plugin-name>/             # 每个插件一个子目录
    ├── .claude-plugin/plugin.json
    └── hooks/ 或 skills/...
```

新增插件：在 `plugins/` 下建子目录 + 在 `marketplace.json` 的 `plugins[]` 加一项。
