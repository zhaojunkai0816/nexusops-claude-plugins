# CHANGELOG 生成（提交历史 → 用户看得懂的发布说明）

> 记录层方法论。自动化位次：有 release-please 的项目由工具自动生成（见 [versioning.md](versioning.md) 四节）；其余项目 **AI 跑 `nexusops-rules version plan` 取分组原料后翻译**（半自动，禁手写编造）；本文件的方法同样用于周报月报汇总、应用商店文案等变体场景。
> 信号来源与分类矩阵（type → CHANGELOG 归列）在 [commit-convention.md](commit-convention.md)；版本号决策在 [versioning.md](versioning.md)。本文件只管「怎么把提交翻译成用户语言」。

把 git 提交历史变成用户看得懂的发布说明。核心价值不在罗列提交，在**翻译**：`feat(order): 引入乐观锁重试` 对用户是「下单更稳了，偶尔的失败会自动重试」。

## 流程

1. **定范围**：按用户指定取提交区间——`git log <tag>..HEAD` / 日期区间 / 最近 N 条。没指定就问（默认从上一个版本到 HEAD：以上一次发版提交 `chore(release): vX.Y.Z` 为界，有 tag 也可用 tag）。版本模块项目直接跑 `nexusops-rules version plan [--base <ref>]`：它按 type 矩阵算 next version 并输出 CHANGELOG 分组原料，省掉手工分类。

   ```bash
   nexusops-rules version plan                        # 缺省基线：最近 v* tag 与最近发版提交取较新者
   git log --no-merges v1.2.0..HEAD --pretty=format:"%h %s"   # 无 CLI 时手工取（或按日期 --since）
   ```

2. **分类**：按 [commit-convention.md](commit-convention.md) 矩阵的「CHANGELOG 归类」列分组（✨ 新功能 / 🐛 修复 / ⚡ 优化 / 💥 破坏性变更置顶）。非规范提交按语义归类（看 diff 概要，猜不了归「其他改进」或不列）。

3. **翻译成用户语言**——每条过三问：
   - 这个改动**用户感知到什么**？（不是「重构了支付模块」而是「支付加载更快了」）
   - 用户**为什么要关心**？（收益一句话）
   - 有没有**用户不需要懂的词**？（数据库名/类名/设计模式 → 删或换）
   - 同主题多个提交**合并成一条**（5 个 fix 一个功能 → 一条修复说明）。

4. **过滤噪音**：refactor/test/chore/docs/ci/build 不出现——例外：perf 有用户可感收益时作「优化」列出（矩阵已定）。

5. **套格式**（默认 Keep a Changelog 风格；项目根有 `CHANGELOG_STYLE.md` 则按它的语气/格式/分组覆盖默认）：

   ```markdown
   ## [版本] - 日期

   ### 💥 破坏性变更
   - …（置顶 + 迁移提示）

   ### ✨ 新功能
   - **功能名**：一句话说用户能干什么新事

   ### ⚡ 优化
   - …

   ### 🐛 修复
   - 修复了…（描述症状，不是描述代码）
   ```

6. **产出处置**：写入项目 `CHANGELOG.md`（新版本插在最上）或单独输出给用户拷走；**AI 自查验证清单**（范围/破坏性置顶/可回溯 hash）后即可随发版提交；对外 publish 前给人过目一次（发布不可逆）。

## 纪律

- **AI 生成，禁手写**：AI 跑 `nexusops-rules version plan` 取分组提交，再按下列规则翻译成用户语言；禁编造、禁事后补条目。
- **不编造**：每条说明必须能对应到具体 commit（hash 可查）；找不到用户可感收益的改动宁可不列。
- **不泄密**：内部代号、未发布功能、安全细节（如漏洞原理）、内部系统名不进 changelog。
- **破坏性变更永不静默**：有 `BREAKING CHANGE` 一定置顶并写清用户要做什么。
- **语气跟项目**：CHANGELOG_STYLE.md 是唯一语气权威（正式/活泼/极简），没配置默认朴素直白，不堆营销词。
- **生成而非手写**：版本化交付项目的 CHANGELOG 条目从提交历史生成（脚本/工具），禁手写条目、禁事后补——提交规范是唯一上游。

## 变体

- 应用商店/客户端更新文案：只留最重要的 3~5 条，更口语化。
- 周报/月报汇总：按周/月聚合，标题带时间范围（任何 git 项目可用，不要求启用版本模块）。
- 团队内部 release notes：可保留技术细节（噪音过滤放宽，refactor 归「内部改进」一段）——用户说明要，说明内部版。

## 验证清单

- [ ] 范围明确（起止发版提交/tag/日期），无越界提交混入
- [ ] 破坏性变更置顶且有迁移提示
- [ ] 每条是用户语言，无类名/模式名/内部代号
- [ ] refactor/test/chore 已过滤（内部版除外）
- [ ] 同主题提交已合并
- [ ] CHANGELOG_STYLE.md 已读取并遵循（若存在）
- [ ] 每条可回溯到 commit hash
