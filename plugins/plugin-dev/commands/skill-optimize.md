---
description: 对存量 skill 做优化手术的手动入口：基线机检 → 按手术清单逐项改 → 复验数字 → 下一步命令
argument-hint: <skill 目录、SKILL.md 或插件名，如：plugins/java/skills/junit>
allowed-tools: ["Read", "Write", "Edit", "Grep", "Glob", "Bash", "TodoWrite", "AskUserQuestion", "Skill"]
---

# skill 优化手术

对存量 skill 按手术清单逐项优化：定位与基线 → 范围确认 → 逐项手术 → 三机检复验 → 下一步精确命令。清单在本命令「手术清单」节，写法判据在 `plugin-dev:skill-design`，评分与验收在 `plugin-dev:skill-judge`。

## 开工前

- TodoWrite 建四阶段任务（基线 → 范围 → 手术 → 复验），进入置 in_progress、完成置 completed。
- 向用户预告需要拍板的决策点：手术范围、是否连带相邻文件、删除类改动。
- 对象按 $ARGUMENTS 自由文本理解（skill 目录 / SKILL.md / 插件名皆可）。
- 缺项用 AskUserQuestion 问一句：优化哪个 skill 或插件。
- 收录插件（有 upstream.json）如实报告禁改，只做只读评审。
- 新写 skill 不在本命令 → `/plugin-dev:skill-design`。
- 插件级批量手术开工前报 skill 数与单文件耗时，不搞突然袭击。

## 阶段一 · 定位与基线

- Read 目标 SKILL.md 与 references，记录行数、结构、reference 引用关系与孤儿文件。
- 三机检跑基线（脚本在本插件 `scripts/` 下；本仓开发用全路径，消费项目按插件安装目录解析）：

```bash
python3 <plugin-dir>/scripts/prose-style-check.py <对象>
python3 <plugin-dir>/scripts/skill-dup-check.py <对象>
python3 <plugin-dir>/scripts/skill-vocab-check.py <对象>
```

- 记录每项 ERROR / WARN 数为基线，作为复验对照。

## 阶段二 · 范围确认

- 按「手术清单」把问题逐条列出（内容增删、description、排版、结构、reference 收敛）。
- AskUserQuestion 确认（单次 ≤4 题）：只修目标 skill，还是连带 references 与相邻 skill；删除类改动逐项拍板。
- 能从清单与项目现状定死的直接执行，开工时报一句「我按 X 处理」。
- 需要写法判据时加载 `plugin-dev:skill-design` 对应节。

## 手术清单

### E/A/R 三分类

- E 专家知识（模型真不知道）保留。
- A 激活（知道但想不到）压一行。
- R 冗余（肯定会）删。

### 内容手术

1. description 瘦身：删工作流总结、否定边界、归属路由、内容清单。触发短语 ≤10，关键词 ≤8。
2. 公共库 API 禁列举：删 API 对照表、库收益枚举、方法名罗列。留团队裁定、结构约定、真陷阱。
3. 元内容删除：删文头三键信封、节尾红线速览、复述正文的 Checklist、归属声明、目录复述、编辑方针自述。
4. 解释纪律与死内容：留推不出的踩坑因果。删可推导解释、安装说明、基线版本号、教科书段、论证句、口号。
5. 复述收束：同一规则全文一份。正文已给禁令的红线节删。Checklist 只留产物验证或最易跳的闸门。
6. 必读回正文与级联收敛：判定标准、阈值、模板留 SKILL.md。references 只放条件性细节。禁「必读/先读」预载。
7. 判例瘦身：几十行 Good/Bad 对改对照表加紧凑判例，带判别信息。
8. 机制解释删除：不留 why 段落。一行踩坑标签留 skill，其余归 git/ADR。
9. 结构重组：策略、分类、触发器表格化。单节直属段落块超 20 拆子节。单职责自查。
10. 写作编排：祈使句动词开头。复合句拆行。判据写黑白名单。生成类任务资产化。每步带完成判据。

### 可读性铁律（电报体）

- 括号补注套层、斜杠链、一条列表项塞规则加例外加例证加判据：拆。
- 超长项先查重复，再表格或小节，最后拆子列表。
- 禁按逗号机械拆行凑机检。
- 面向 AI：删口诀与总纲。反模式只写反例。已被 Checklist 覆盖的正面断言删。深层嵌套改扁平。规则理由不进正文。

### 红线

- 内容手术不改语义：判例可换、措辞可压，阈值、裁定、命令、落点、引用路径不可变。
- 拿不准保守处理并在汇报里说明。
- 删前确认信息在归属载体（正文、reference、rules）存活。
- 收录插件整目录禁碰，第三方文档快照不格式化。
- 引用仓库内文件用可跳转相对链接。skill 引用用完整「插件名:skill名」。

## 阶段三 · 逐项手术

- 按上面「手术清单」逐项改，逐文件 Read 后 Edit，禁脚本批量替换。
- 语义、阈值、裁定、落点逐处人工判断，不因「精简」误删。
- 保守处理拿不准的内容：保留并在收尾列为待确认，不静默删除。
- 每完成一项更新 TodoWrite。

## 阶段四 · 机检复验

- 重跑三机检，对照基线报告数字。
- 有 ERROR 当场修到零；WARN 按「大改顺手收」处理。
- md 语法层：`nexusops-plugins md --check <对象>`（CLI ≥ 0.2.0），不可用则跳过并在报告标注。
- 要评分与验收数字：按 `plugin-dev:skill-judge` 单评流程，或交给 `/plugin-dev:skill-judge`。

## 收尾

报告第一句给结论（已优化 / 修后可过 / 还有 ERROR），随后给改动清单、机检前后数字与**下一步精确命令**（可直接粘贴 + 一行理由），如复评或发版命令。
