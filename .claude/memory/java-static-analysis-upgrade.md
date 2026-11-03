---
name: java-static-analysis-upgrade
description: java 插件 lint 引擎升级 Semgrep——2026-10-19 已在 nexusops-devops-platform 803 文件实测验证（正则有结构性漏报/误报、AST 96%+ 一致），落地待用户最终拍板
metadata:
  node_type: memory
  type: project
  originSessionId: session_0828e01471cbe0812306b7c19102aeec
---

用户方向（2026-10-19）：java 插件 hook 的判断升级为代码静态分析，先做 Java；用户明确「静态分析比 hook 靠谱」，并纠正我「引擎探测降级」不是重点——重点是调用静态分析的结果更准。已用真实项目完成对比实验。

**实验结论（nexusops-devops-platform，803 Java 文件，12 条手写 Semgrep 规则 vs 现有正则 lint）**：
- 正则漏报实锤：J06 跨行日志拼接（FieldDefSeeder.java:192/211/236，`log.info("..."` 在上行、`+ "..."` 在下行）正则 0 命中、AST 抓到 3 条（注：常量折叠，风格违规非性能问题）。
- 正则口径外误报：J13 独有 6 条中 4 条是方法名 toVoList（规则管变量不管方法名）；另 2 条全限定 `java.util.List` 参数是 AST 规则少写形态（补一行 pattern 可修）。
- 一致性：修掉两条手误后 96%+ 一致（J08/J15 完全相等，J13 169/175）——正则版在能力圈内扎实，升级是换天花板非推翻。
- 工程数据：单文件 Semgrep 扫描 0.97s（15s PostToolUse 超时内）；规则真相源仍在 SKILL.md。

**踩坑记录（集成时必须处理）**：
- Semgrep 默认 `.semgrepignore` 静默跳过 `src/test/java`（92 文件没扫）——需 `--x-ignore-semgrepignore-files`（内部旗标）或自控 ignore 文件。
- `--exclude-dir` 选项不存在，用 `--exclude '*/target/*'`。
- 行号归属：AST 报声明起点（差 1-4 行），对齐 `<行号>` 契约需 `focus-metavariable`。
- 写 AST 规则也会犯错（`$O.f(...)` 带 `;` 漏掉 Mockito 打桩位置、漏参数维度）——规则同样要调试；但 AST 缺口引擎内可修，正则缺口（跨行/注释/嵌套）结构性修不掉。
- 安装：brew 走 ghcr 极慢，pip3 清华镜像秒装（本机 pyenv 3.12.10 + semgrep 1.181.0）。

**Why:** 静态分析以秒级成本消掉正则结构性盲区并排除口径外误报，且表达力上限高得多（J15 缺席检查、J18 循环上下文，正则版自认「宁漏勿扰」启发式）；正则零依赖可作 semgrep 缺席时兜底（守「hook 失败静默」红线）。

**How to apply:** 用户尚未最终拍板（已问「要不要直接开始改插件」）。若拍板：12 条验证过的规则在 `/tmp/j-semgrep-rules.yml`（临时，需正式落盘），落进 `plugins/java` 的 `hooks/scripts/rules/semgrep/`、hook 包装加引擎探测、J13 补全限定形态，版本 0.15.0。后续第二层 Gate 编译级扫描（ArchUnit 分层/SpotBugs/ErrorProne）+ 静态结果喂 code-reviewer 的漏斗（不自研引擎纪律见 [docs/decisions/adr-20261015-vendor-quality-bar.md](../../docs/decisions/adr-20261015-vendor-quality-bar.md)）；16 skill 的 A/B/C 盘底数据见上一版结论仍有效。
