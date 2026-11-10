---
name: nexusops-plugins-open-items
description: nexusops-plugins 未决事项——cursor 第二维护点待收编、devops-engineer 教训挖掘待续、用户侧副本/env 清理待执行、db 不拆建议待确认
metadata:
  node_type: memory
  type: project
  originSessionId: sess_1afa1e84-f143-4601-b592-8dcd84717e5e1
---

2026-10-20 保鲜审计后的存量未决（历史已解决项已删，演进轨迹在 git 历史；设计裁定档案在 docs/decisions/）：

1. **cursor 第二维护点待收编**：../nexusops-plugins-cursor 整仓复制了 skills/agents/commands/hooks 喂 Cursor（install-user.sh 装 ~/.cursor），与「只维护一份」冲突。要么让它从 nexusops-plugins 构建，要么纳入同步脚本。
2. **devops-engineer agent 教训挖掘待续**（2026-08-29 会话「05_2026-08-29_1452_DevOps_部署脚本与数据库搭建」）：用户要把运维代理实践教训落进 plugins/agile-dev/agents/devops-engineer.md。会话定位未果（claude-import 是 2026-06 的、zcode db 无命中、codebuddy 无关）——下次先试 ReadSessionContext 或直接问用户要会话导出/id，别再全盘翻文件系统。
3. **用户侧清理待执行**（都是用户本地文件，需用户确认/动手）：①`.claude/todo/{antd,vercel-*}` 三个源目录内容已 vendor 进插件可删；②用户级四处旧 skill 副本（~/.zcode / ~/.trae-cn / ~/.claude / ~/.agents，ui-ux-pro-max 等）与 nexusops 项目 `.claude/skills` 19 个已收编副本可删（插件装好即得）。**配置已收口**：机器私有值与凭据统一项目根 `project.local`（模板 `project.example`），不再用 `~/.claude/.env`；yuque 插件已删除、mysql 改 CLI skill。
4. **db 插件不拆建议待确认**（2026-10-15 提出、用户未拍板）：db-design-migration 单 skill 不拆——渐进披露已隔离两域/设计迁移方法论耦合/方向与 devops 合并判例相反；拆分阈值 = 第三个独立域（备份恢复/调优）或某域 references 膨胀。可做小优化：description 偏长可精简。

**Why:** 都是「单一维护源」目标下的残留双份/漂移点，不处理会继续产生版本漂移。

**How to apply:** 碰 nexusops-plugins 发版或 cursor 分发相关任务时先检查这些是否已解决（以仓库现状为准，本记忆可能已过时）；未解决就提醒用户。
