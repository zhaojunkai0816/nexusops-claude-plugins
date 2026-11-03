---
name: plugin-platform-deferred
description: 用户想做的「skill/提示词版本管理平台」产品已明确暂缓——先以 nexusops-plugins 仓库为单一数据源跑，约 2027 年春再评估
metadata:
  node_type: memory
  type: project
  originSessionId: sess_1afa1e84-f143-4601-b592-8dcd84717eef
---

用户（2026-09-07）提出想做一个产品：搭平台维护 skill/插件，管版本号，并顺带存提示词。给的评估结论（用户未反对）：版本管理与装好即得，marketplace + git 已经全给（version 字段 / update 分发 / diff 可溯），先不造平台；平台真正值得做的差异点是跨工具分发（zcode/claude/trae/cursor 四个技能目录各一套，nexusops-plugins-cursor 整仓复制就是手工搬运的证据）、提示词库与团队权限。建议路径：nexusops-plugins 仓库当唯一数据源先跑约半年（到 ~2027-03），若跨工具分发仍是手工痛点，再写薄平台直接读该仓库（repo as backend），不先建平台再搬数据。提示词先收进新建的 prompts 插件（一个提示词一个 commands/<name>.md，/prompts:<name> 调用，约定在该插件 README）。

**Why:** 避免重复造官方 marketplace/skills.sh 已有的轮子；先让数据模型（仓库）沉淀，平台后置成本最低。

2026-10-14 补充：跨工具分发的现成候选已确认为 vercel-labs 的 `npx skills` CLI（skills.sh 生态）——任意含 SKILL.md 的 GitHub 仓库都是源，自动检测各 agent（含 ZCode `.zcode/skills/`），symlink 安装，`add/find/list/update/rm` 子命令，无版本管理。评估结论：它基本覆盖了原平台想法的跨工具分发差异点，~2027-03 复评时可直接拿它当候选，不必自建平台。

**How to apply:** 用户再提平台/skill 市场想法时，回到这个结论与差异点清单，别当新需求从零讨论；提示词类诉求一律引导进 prompts 插件。跨工具分发痛点仍痛时优先推荐 `npx skills` 而非写平台。相关收录裁定档案：[docs/decisions/adr-20261014-vendor-collection-single-plugin-upstream.md](../../docs/decisions/adr-20261014-vendor-collection-single-plugin-upstream.md)。
