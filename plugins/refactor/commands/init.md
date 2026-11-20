---
description: 项目级重构规范初始化（手动触发，每项目一次）。扫项目现状生成三件套：.claude/rules/refactoring.md（重构机制 rule：行为保真红线/老仓只读/基线协议/提交纪律）、project.local.yaml 的 `nexusops.refactor` 分节（机器可读真实值：scope/commands/baseline 策略，不进 git）、project.local.yaml 老仓路径 KEY 收口（REPO_<仓库名大写> 命名、不加组织/品牌前缀、只补缺不覆盖、未配置回退 ../<仓库名>）；可选决策 AskUserQuestion 强问（基线策略/保护路径/P0 行为域/老仓清单）不自动判定；遵守产物载体三问判据——不建根级事实文件，长期事实并项目既有载体，存量散落文件只出合并建议不代做；已有产物跳过，用户明确要求重来并确认后才重生成；不碰代码不臆造扫不到留占位。当用户要「初始化重构规范/配 refactor 项目配置/收口老仓路径/配重构基线」时使用。不要用于：执行重构（走 /refactor:start）、AGENTS.md 等全量上下文骨架（走 /ainmm:initialize）。
argument-hint: "无参数；已有产物默认跳过，说「重来」才重生成"
allowed-tools: Read, Glob, Grep, Bash, Write, Edit, AskUserQuestion, TodoWrite
---

# /refactor:init —— 项目级重构规范初始化

扫项目现状，产重构机制三件套，让后续 `/refactor:start` 有真实配置可依。方法论依据：`refactor:refactor-method`（先加载，MANDATORY）。原则与 `/ainmm:initialize` 一致：扫真实信息填实、不臆造、扫不到留 `<按项目实际填>`、已有跳过（用户明确要求重来并确认后才重生成）、不碰代码。

**进度跟踪**：开工先用 TodoWrite 按下方各阶段建任务清单——进入某阶段置 in_progress、完成即置 completed，让用户全程看得到进度。

**交互约定**：四项可选决策（老仓清单 / 基线策略 / 保护路径 / P0 行为域）AskUserQuestion 强问不自动判定；收尾必给「下一步精确命令」（三件套就绪后给 `/refactor:start`，可直接粘贴 + 一行理由）。

## 输入解析（不设参数语法）

把 `$ARGUMENTS` 当自由文本理解：用户说「重来/覆盖」时先 AskUserQuestion 确认，再重生成三件套；没说就跳过已有产物、只补缺失。

## 执行流程

### 1. 扫项目现状（收集证据）

- **技术栈与工具链**：构建文件（pom.xml/package.json/pyproject.toml/Taskfile/Makefile）→ 真实构建/测试/覆盖率命令（逐条提取，含模块限定写法）
- **仓库形态**：本仓单 git？工作区多仓（sibling git 仓）？monorepo？——决定 scope.include 的写法粒度
- **既有测试资产**：测试框架、套件位置、能跑哪些
- **project.local.yaml 现状**：有无本体/模板（`project.local.yaml` / `project.example.yaml`）、已有哪些 `REPO_*` KEY、`.gitignore` 有无 `project.local.yaml` 或 `*.local` 规则
- **敏感路径信号**：支付/资金、鉴权/权限、文件上传、外部调用、DB migration、CI/发布——作保护路径候选
- **CRG 现状**：`.claude/code-review-graph.yaml` 是否在、图谱建没建（只记录，接入归 code-review-graph 插件自理）
- **项目自有规范与 skill**：项目 `AGENTS.md` 有无「关键编码约定/禁止事项/文档落点」段、`.claude/rules/` 机制文件清单、`.claude/pitfalls/<栈>-pitfalls.md` 有无、`.claude/skills/` 下项目自建 skill 清单（读其 description 记触达面）——这些是 executor/architect 装配的项目特化真相源（项目特化优先于栈通用），装配方案里逐项声明接入
- **既有基线/事实记载**：根 README 原始仓段、docs/ 里有无基线提交记载、有无散落的事实文件（如历史遗留的根级 BASELINE.md）

### 2. AskUserQuestion 强问（不自动判定）

1. **老仓清单**：列扫到的 `REPO_*` KEY + 用户补充——每仓一个 KEY（命名 `REPO_<仓库名大写>`，不加组织/品牌前缀；项目已有 `project.local.yaml` 沿用既有命名，回显可改）
2. **基线策略**：特征化测试（推荐，transform/reimagine）/ 既有测试够用（uplift 且套件可信）/ 录制输出对比（老侧能跑但测试薄）
3. **保护路径**：敏感信号候选 + 用户增删
4. **P0 行为域**：哪些行为错一次就不可接受（计费/权限/审批流……按 ASSESS 信号列候选）

确认结果形成「装配方案」随输出回显（装什么/跳过什么 + 依据）。

### 3. 产出三件套（已有跳过；用户明确要求重来并确认后才重生成）

- **`.claude/rules/refactoring.md`**（~80 行，进 git）：行为保真红线（老仓零改动含运行隔离 scratch 副本）、基线协议约定（策略 + 证据账本指针）、逐单元提交纪律、deny 权限约定——**值从 yaml 引用，rule 只放语义**；扫不到的项留占位符
- **`project.local.yaml` 的 `nexusops.refactor` 分节**（不进 git；团队共享部分可提 `project.yaml` 同名分节，深合并覆盖）：

  ```yaml
  enabled: true
  scope:
    include: []        # 重构范围（目录/模块）
    protected: []      # 保护路径（红线，禁改）
  commands:
    build: <按项目实际填>
    test: <按项目实际填>
    coverage: <按项目实际填，可空>
  baseline:
    strategy: characterization   # characterization | existing-tests | record-output
  p0_domains: []     # P0 行为域
  ```

  老仓**不写路径**（运行时经解析器取值）；`.gitignore` 补 `project.local.yaml`（缺则补）
- **project.local.yaml KEY 收口**（只补缺不覆盖）：模板 `project.example.yaml` 进 git，本体 `project.local.yaml` 被 `.gitignore` 忽略（缺规则补 `project.local.yaml` / `*.local`）；新 KEY 扫同级目录（`../<仓库名>`）扫得到实际路径就填进本体，扫不到留注释占位待用户填；既有 KEY/值/注释一字不动
- **`.claude/refactor/` 工作空间说明**（骨架 README 一页）：`<name>/` 目录约定 + evidence/ 建议 ignore、状态文件建议提交的 .gitignore 建议（征用户确认后写）

### 4. 存量散落事实文件（只建议不代做）

发现根级散落的事实文件（历史遗留基线快照、图谱规模表等）：按载体三问判据给**合并建议**（内容归属哪个既有载体、哪些是过时过程态可直接删），列成清单输出，并提示「要落待办可写入根 TODO.md」——**不迁移、不删除、不改既有文件**。

### 5. 验证与输出

**对用户怎么说**：先说结论（生成了什么、哪些跳过、哪些需要你确认），再给产物路径与可复核命令；用户可见文本不出现内部代号（配置键名可保留为动作指引，但要说清改哪个文件）。

自检：三件套就位（或跳过有据）、KEY 解析逐个实测一遍（`resolve_legacy.sh <KEY> <fallback> .`）、yaml 字段与 rule 引用一致。输出生成清单 + 装配方案回显 + 下一步指引（`/refactor:start <目标>`）。

## 红线

- 不碰代码、不碰既有 rules/pitfalls/AGENTS.md（「重来」只重生成**本插件自己的**三件套）
- 可选决策全经用户确认，不默认全家桶；用户未确认的不装
- 提交产物零绝对路径（老仓 = 仓库名 + KEY 引用 + 回退）；文档占位符不写真实凭据
- 失败不阻塞：扫不到留占位符，不中断
