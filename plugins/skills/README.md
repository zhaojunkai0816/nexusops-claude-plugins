# skills

Agent Skill 设计与评测双 skill：**怎么设计**（skill-design）+ **造出来好不好**（skill-judge）。同一质量模型、同一受众（skill 作者），设计与评审闭环。

## 它是什么

| skill | 管什么 | 形态与可见性 |
| --- | --- | --- |
| `skills:skill-design` | 设计方法论：两层规范对照（agentskills.io 基线 × Claude Code 扩展）/ 三层渐进加载 / description 触发词与边界纪律（不写否定边界/归属路由） / TDD 式构建（RED 基线→最小 skill→堵合理化借口）/ 评测驱动迭代 / 五种设计模式选型 | 方法论，`user-invocable: false`，Claude 写/改 skill 时自动加载 |
| `skills:skill-judge` | 静态质量评审：触发元数据硬门（不过门=可能永远不会被触发，等级封顶）+ 8 维加权锚点评分（领域知识密度 20% / 执行引导 15% / 反模式 10% / 工作流 15% / 渐进披露 10% / 自由度 10% / 范围聚焦 10% / 写作质量 10%）；deep 多视角与 compare 两两对比 opt-in | 评审工具，`/skills:skill-judge` 可显式调，质检场景 Claude 也自动加载 |

## 三层评估体系中的位置

「skill 好不好」是三个不同的问题，各归各的工具，本插件只答第一层：

1. **静态设计质量**（写得对不对：知识增量/结构/纪律）→ 本插件 `skill-judge`（写时/改时/收录前）
2. **受控效果差分**（挂载是否真优于裸跑）→ `claude plugin eval` 两臂消融（发版时 + 模型代际升级时）
3. **现场真实使用**（用没用/死没死/贵不贵）→ `ainmm:ainmm-observation` 观测台账（持续）

静态分不替代 Δ：Δ 与静态判断冲突时以 eval 为准——裸跑基线随模型代际上移，静态知识差分会缩水。

## 不重复造轮子

- **跑批执行**（A/B 用例编排、打包、触发率自动优化）→ 官方 `skill-creator` / `skill-upper` 工具；本插件给判据与读结果方法，不做执行器
- **插件工程结构**（plugin.json / marketplace 注册 / hooks）→ `plugin-dev`（仓库工程约定，非 skill 方法论）
- **skill 怎么验证**（压力场景/借口反驳/评测六阶段）→ 设计半边 `skill-design` 内置判据；评审执行 → `skill-judge`

## 结构

```
plugins/skills/
├── .claude-plugin/plugin.json
├── README.md
├── scripts/                         # SKILL.md 质量机检（随插件分发，消费项目可用）
│   ├── prose-style-check.py         # 排版四律（破折号/粗体密度/列表项长度/表格单格）
│   ├── skill-dup-check.py           # SKILL.md ↔ references 跨文件大段重复
│   └── skill-vocab-check.py         # description 硬门（长度/否定边界/归属路由）+ 讨论语汇
└── skills/
    ├── skill-design/          # 设计方法论
    │   ├── SKILL.md
    │   └── references/               # 两层规范/官方文档快照/TDD/评测驱动/设计模式 × 4
    └── skill-judge/                  # 静态评审
        ├── SKILL.md                  # 硬门 + 8 维锚点 + 五步流程 + 失败模式 + 报告模板
        └── references/
            ├── multi-perspective.md  # deep 多视角评审协议（独立评审→证据互审→仲裁→共识度）
            └── compare.md            # 两两对比协议（pairwise + 双序防位置偏差）
```

## 机检脚本（三个入口）

Python 3 标准库实现，零依赖；判据与阈值以 `.claude/rules/known-bad-patterns.md` 为真相源（本仓路径），消费项目以各自规则为准。退出码统一 0（无 ERROR）/ 1（有 ERROR），WARN 只报不计败。

| 脚本 | 管什么 | 调用 |
| --- | --- | --- |
| `prose-style-check.py` | md 排版四律：破折号焊接 = 0、粗体 ≤10/百正文行、列表项 ≤90 字、表格单格 ≤40 字（WARN） | `python3 prose-style-check.py [SKILL.md ...]` |
| `skill-dup-check.py` | SKILL.md ↔ references 连续 ≥3 行逐字重复（ERROR）、散点重复 ≥8 行（WARN） | `python3 skill-dup-check.py [SKILL.md 或目录 ...]` |
| `skill-vocab-check.py` | description 硬门（>1024 字符 / 否定边界词 / 归属路由 → ERROR；步骤字样 → WARN）+ 正文讨论语汇扫描（词表见脚本头注释；引号内豁免） | `python3 skill-vocab-check.py [SKILL.md 或目录 ...]` |

不传参数时在本仓（存在 `plugins/` 目录）全量扫自研插件、收录插件跳过；消费项目传 SKILL.md 路径或 skill 目录（可传父目录递归）。存量按「新写/大改顺手收」口径执行，不要求一次清零。

## 来源（尊重开源）

**评测框架（skill-judge）**借鉴并改造自：

- 百度 Geek说《你写的 Skill，及格了吗？》（2026-11，作者大博）——8 维量化评估框架、维度「作用」注解列、按「能不能被找到→用起来顺不顺→值不值得存在」生命周期三阶段组织、多模型交叉验证（独立评估→互审→仲裁）与共识度标注思路。原文：https://mp.weixin.qq.com/s/kPW5lgHmhn4vUihRcNo7uQ
- sunxingboo/skill-evaluator（上文附录给出的框架实现仓库）：https://github.com/sunxingboo/skill-evaluator

我们的融合制改造（非逐字搬运）：

- 触发元数据从 15% 权重项升格为**一票否决硬门 + 等级封顶**（「不被触发=不存在」不该被八维平均掉）
- 每维 0-10 分增加**锚点分档**（无锚点打分实测跨模型可差 1.3 分、跨一个等级）
- 并入自研维度（反模式质量/自由度校准）
- 多视角交叉简化为**主会话 subagent 编排**（deep 协议拆 references、默认单评控成本）
- 另增 **compare 两两对比**（选型场景下 pairwise 比绝对分可靠）

**设计方法论（skill-design）**来源沿袭：

- 原文：《Agent Skill规范、构建与设计模式》（阿里云开发者公众号，淘天集团-淘宝平台事业部实践总结，2026-10）
- 原文引用上游：agentskills.io 开放规范、anthropics/skills（skill-creator）、obra/superpowers（writing-skills）、Google Cloud Tech（ADK Skill 设计模式）
- Claude Code 侧规范：官方文档《使用 skills 扩展 Claude》快照随 skill 分发（`references/claude-code-skills-official.md`）

## 安装

```
/plugin install skills@nexusops-plugins
```

改完重启 Claude Code 生效。
