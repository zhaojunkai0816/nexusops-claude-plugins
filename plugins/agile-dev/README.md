# agile-dev

敏捷团队角色 agent 集。12 个角色 agent，每个 `@agile-dev:<role>` 独立可调；编排类角色（总监/PO）由命令的主会话扮演（agent 嵌套调度子代理不可用），不想自己挑角色用 `/agile-dev:director`、要做需求设计用 `/agile-dev:design`。

## 这是什么

一组敏捷开发角色 agent。当只需要单个角色做事——临时让 PM 脑暴个需求、让 product-reviewer 评审下需求文档、让 uiux-designer 出个线框、让 java-developer 写个接口、让 code-reviewer 看段 diff、让 devops-engineer 验服务健康——直接 `@agile-dev:<role>` 调，不必拉起一整条流水线。每个 agent 跑在独立会话里，产出自然 markdown。不知道该调哪个角色、或想把任务一站式从需求做到交付时，`/agile-dev:director` 让主会话当总监判任务性质选派角色、编排完整链路（agent 嵌套调度子代理当前不可用，编排一律在主会话层）。

## 交付命令（完整交付链，命令编排不用 workflow）

当要走完整交付链时用命令——主会话调度角色 agent，阶段门控、产物落盘，不依赖 workflow 脚本（线性链路用命令比确定性 workflow 更灵活：按复杂度动态调度、门控失败当场返工/问用户）。单角色仍可 `@agile-dev:<role>` 独立调：

| 命令 | 负责 | 干什么 |
| --- | --- | --- |
| [/agile-dev:director](commands/director.md) | 主会话（总监） | 智能调度总入口：判任务性质选派角色、全权编排完整交付链（门控同 design/dev），汇总交付 |
| [/agile-dev:design](commands/design.md) | 主会话（PO） | 主会话当 PO：调度 product-manager 分头脑暴写需求方案 + 汇总定稿（对照产品视角红线），过 product-reviewer 独立产品评审门（质量五维加权评分 + 规范质检），产定稿需规 story 落项目文档库 |
| [/agile-dev:dev](commands/dev.md) | architect | 统筹技术交付链：业务规则审查（FAIL 则止）→ 技术方案 plan → 前后端编码（每批跑 Gate）→ 两段式评审门（spec-reviewer 合规 → code-reviewer 质量，FAIL/block 返工重审）→ 部署/健康 → 测试覆盖（质量门） |

```
/agile-dev:director 这个需求从设计做到上线，你来安排
/agile-dev:design 这个需求帮我出规范需规 --pms 2
/agile-dev:dev story-user-login --stack all
```

- **测试与运维不单开命令**：tester 覆盖核对、devops 部署/健康是 dev 命令内的调度环节；单角色仍可 `@agile-dev:tester` / `@agile-dev:devops-engineer` 独立调。
- **落盘两路**：需规落项目文档库 `docs/requirements/`、呈现详设落 `docs/spec/`（读 ainmm init 产的 `.claude/rules/docs-convention.md` 决定落点，仅敏捷需求流形态项目有），工程产物（plan/tasks/review/test）落 `.claude/specs/<specId>/`。

## 12 个角色

| agent | 角色 | 调用 | 干什么 |
| --- | --- | --- | --- |
| [product-manager](agents/product-manager.md) | 产品经理（PM） | `@agile-dev:product-manager` | 脑暴设计需求、写需求文档（用户故事+Given-When-Then AC+业务规则+非目标），多个 PM 分头出方案供对比 |
| [product-reviewer](agents/product-reviewer.md) | 产品评审员 | `@agile-dev:product-reviewer` | 独立会话对抗评审需求方案：质量五维加权评分（目标与价值/完整性/一致性/可测性/范围边界）+ 规范质检（技术污染/AC 用户行为/用户故事主语/命名/文档体系） |
| [uiux-designer](agents/uiux-designer.md) | UI/交互设计师 | `@agile-dev:uiux-designer` | 用户视角梳理、交互设计、线框/布局（低保真→细化）、设计系统（令牌+组件规格）、响应式断点规格、状态机/边界态、UX 文案、设计交接 |
| [uiux-reviewer](agents/uiux-reviewer.md) | UI/UX 视觉规范评审员 | `@agile-dev:uiux-reviewer` | 独立会话五维视觉评审（视觉层级/一致性/排版留白/色彩/可访问性加权评分，识图评审）+ 设计还原度对比（双图）+ 可执行改进建议（px/色值/对比度） |
| [architect](agents/architect.md) | 架构师 | `@agile-dev:architect` | 业务规则漏洞审查（独立会话）+ 技术方案、API 契约、数据模型、技术决策 |
| [java-developer](agents/java-developer.md) | 后端开发工程师 | `@agile-dev:java-developer` | Java DDD 四层（web/biz/domain/infra）+ API 落地 + 领域逻辑 + DB 落地，每批跑后端 Gate |
| [react-developer](agents/react-developer.md) | 前端开发工程师 | `@agile-dev:react-developer` | React 组件/页面/交互/状态/样式 + 可访问性 + 响应式，每批跑前端 Gate |
| [spec-reviewer](agents/spec-reviewer.md) | 需求符合度审查员 | `@agile-dev:spec-reviewer` | 对照需规+plan 独立审实现「恰好等于 spec」——漏做/多做（未被要求的功能一律删）/走样，FAIL 返工重审。两段式评审第一段 |
| [code-reviewer](agents/code-reviewer.md) | 代码审查员 | `@agile-dev:code-reviewer` | 独立会话对抗性 review、PR 审查，多角色（研发/SRE）+ 测试质量。两段式评审第二段（工程质量） |
| [accessibility-specialist](agents/accessibility-specialist.md) | 可访问性专家 | `@agile-dev:accessibility-specialist` | 对照 WCAG 2.2 AA 独立审界面实现（语义化/ARIA/键盘/焦点/对比度/缩放），按 `a11y:a11y-audit-method` 清单（POUR 逐条 + 读屏走查，a11y 插件已装则加载）执行，每条缺陷给组件级改法 |
| [tester](agents/tester.md) | 测试工程师 | `@agile-dev:tester` | AC 覆盖核对、用例设计、跑 pytest（Gate4） |
| [devops-engineer](agents/devops-engineer.md) | DevOps 工程师 | `@agile-dev:devops-engineer` | 部署/发布、环境健康验证、配置/密钥、CI/CD、监控、回滚 |

## 用法

```
/agile-dev:director 这个需求从设计做到上线，你来安排
@agile-dev:product-manager 这个需求脑暴下，给我出个方案
@agile-dev:product-reviewer 这段需求文档评审下，质量和规范都给个结论
@agile-dev:uiux-designer 这个页面帮我出线框 + 设计令牌
@agile-dev:uiux-reviewer 评下登录页的视觉规范，设计稿和实现截图都给你
@agile-dev:architect 这段定稿 spec 帮我审业务规则漏洞 + 出技术方案
@agile-dev:java-developer 按 plan 实现 user-login 接口（DDD 四层）
@agile-dev:react-developer 实现登录页组件，对照 uiux-designer 的线框
@agile-dev:code-reviewer 看下当前分支的 diff 有没有问题
@agile-dev:accessibility-specialist 审下登录页的可访问性，键盘和读屏能不能用
@agile-dev:tester 核下 epic-x 这些 AC 的测试覆盖
@agile-dev:devops-engineer 验下 user-service 起没起、健康检查过没过
```

agent 按各自引用的方法论 skill（`product-design:` / `ui-ux-pro-max:` / `frontend-design:` / `java:` / `react:` / `pytest:` / `code-review:` / `tdd:` / `a11y:` 等）+ 项目 `.claude/rules/` 机制规则（`/ainmm:init` 已实例化填实，agent 运行时只读项目版、不加载 ainmm-norms skill 骨架）工作，产出 markdown。

## 角色分工边界

- **总监是命令、design/dev 是固定链路直跳**：/agile-dev:director 判任务性质选派角色、编排完整链路（门控语义与 design/dev 一致，编排全在主会话层——agent 嵌套调度子代理当前不可用，PO 调 PM 也由主会话承担）；/agile-dev:design、/agile-dev:dev 是用户跳过总监路由、直入固定链路的快捷方式。
- **主会话当 PO 管、PM 写、reviewer 审**：/agile-dev:design 里主会话扮演 PO——管理调度 + 汇总定稿 + 拍板（不亲自写需求文档，归 PM）；product-manager 脑暴设计需求、写需求文档；product-reviewer 独立对抗评审需求方案（质量五维加权评分 + 产品视角红线 + 文档体系）。
- **architect 收缩聚焦技术**：需求文档先过 product-reviewer 产品评审，architect 只审业务规则漏洞（遗漏分支/矛盾规则/未覆盖边界）+ 出技术方案，产品视角评审不再重复。
- **设计工艺归 uiux-designer**：交互/线框/令牌/组件规格/状态机文案。需求文档只写到产品行为层（"用户要能做 X"），视觉/交互细节移出给 uiux-designer。
- **uiux-designer 产、uiux-reviewer 审**：设计工艺（交互/线框/令牌/组件规格）归 uiux-designer 产出；视觉规范评审（五维加权评分 + 还原度双图对比 + 可执行改法）归 uiux-reviewer 独立会话审——视觉层可访问性（对比度/字号/热区）它评，ARIA/键盘/读屏深审归 accessibility-specialist。
- **a11y 三层分工**：uiux-designer 设计期考虑（对比度目标/焦点顺序）、react-developer 编码自查（语义化/键盘）、accessibility-specialist 独立深审实现（WCAG 合规 + 组件级改法）——code-reviewer 不审 UI 还原/a11y（视觉还原归 uiux-reviewer、a11y 归 accessibility-specialist）。
- **前后端拆开**：java-developer 管 Java DDD/API/DB，react-developer 管 React/交互/a11y。两者按 architect 的 API 契约对接。
- **两段式评审**：spec-reviewer 审合规（漏做/多做/走样，实现是否恰好等于 spec）先行，code-reviewer 审工程质量（安全/性能/架构/测试质量）随后——合规没过质量评审白做；评审发现问题喂回同一个 developer 修后原审查者重审。
- **交付链闭环**：/agile-dev:director 定性路由后——主会话当 PO 调度 PM（脑暴/写需求）→ PO 汇总定稿 → product-reviewer（产品评审）→ architect（业务规则+方案）→ java/react（实现）→ spec-reviewer（合规门）→ code-reviewer（质量门）→ devops-engineer（部署/健康）→ tester（覆盖）。

## 可选外部 skill 依赖（增强非必需）

uiux-designer / react-developer 引用的 `ui-ux-pro-max`（设计参考库）、`frontend-design`（视觉审美主张）、`vercel-composition-patterns` / `vercel-react-best-practices`（React 深度）是**外部可选插件**——装了设计决策更丰富，没装则按通用方法做、不报错（agent 已条件式加载）。accessibility-specialist 引用的 `a11y:a11y-audit-method`（WCAG 审查执行清单）是本 marketplace 内独立插件（`/plugin install a11y@nexusops-plugins`），装了按清单执行、未装如实标注按 WCAG 通用方法。核心方法论全部在仓内（`product-design:` / `react:` / `java:` / `pytest:` / `code-review:` / `tdd:` / `a11y:` + `ui-ux-pro-max` 全家收录），本插件不硬依赖任何外部插件。

## agent 读项目 rules

本插件 agent 是 project-context 角色 agent（非通用方法论 skill）：跑在具体项目里时读项目 `.claude/rules/`（verification-gates 拿真实 Gate 命令、known-bad-patterns 拿项目红线精选——其索引指向 `.claude/pitfalls/<stack>-pitfalls.md` 完整清单、collaboration-contract 拿协作契约）。**这些机制 rules 是 agent 运行时的唯一机制真相源**——`/ainmm:init` 已把 `ainmm:ainmm-norms` skill 的方法论骨架实例化填实到项目（Gate 命令填真实值、踩坑填项目实情），agent 不再加载 ainmm-norms skill 骨架（骨架版命令是占位符，双份加载 = 双份真相源）。机制类规则存在则读、缺失如实标待确认（项目未 init，建议先跑 `/ainmm:init`）、不凭记忆、不阻塞；栈通用方法论仍在各自引用的 skill 里不丢。详见仓库 `.claude/rules/known-bad-patterns.md` 反模式一例外条款。
