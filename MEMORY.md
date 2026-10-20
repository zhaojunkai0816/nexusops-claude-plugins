# MEMORY

> 记忆索引（一行一条）。正文在 `.claude/memory/<name>.md`；**过时/无用的记忆直接删除并同步改本索引**——保鲜规范见 `.claude/rules/memory-and-decisions-hygiene.md`。

- [仓库未决事项](.claude/memory/nexusops-plugins-open-items.md) — cursor 第二维护点待收编 · devops-engineer 教训挖掘待续 · 用户侧副本/env 清理待执行 · db 插件不拆建议待确认
- [java 静态分析升级方向](.claude/memory/java-static-analysis-upgrade.md) — 2026-10-19 三层漏斗（J01-J18 迁 Semgrep+降级链路 / Gate 跑 ArchUnit+SpotBugs / LLM 只审 C 类），nexusops-devops-platform 803 文件实测 96%+ 一致 + 集成踩坑五条，hook 机制保留只换引擎，待用户拍板落地
- [平台产品想法已暂缓](.claude/memory/plugin-platform-deferred.md) — 版本管理交给 marketplace+git，~2027-03 复评；跨工具分发现成候选为 npx skills CLI（vercel-labs/skills.sh，支持 ZCode），优先推荐不自建
- [zvec-grep 文档检索评估](.claude/memory/zvec-grep-doc-retrieval-eval.md) — 阿里 zg（v0.2.1，源码在 Code/open/zvec-grep）评估为文档型知识库检索缺口候选：markdown 全覆盖、与 CRG/yuque 互补；坑=中文需换 multilingual 模型（成败变量待实测）、PDF/Word 不支持、v0.2.1 早期；建议全局基础设施形态接入、好用再插件化，尚未拍板
