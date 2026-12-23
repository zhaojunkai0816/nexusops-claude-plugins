# migrate-radix-to-base

shadcn/ui 官方迁移 skill——vendor 收录自**官方** [shadcn-ui/ui](https://github.com/shadcn-ui/ui)（MIT），原样收录零适配，`scripts/sync-external-plugins.py` 管上游同步。

## 是什么

把 Radix UI 底座的 shadcn 项目（含手搓 radix 组合）整体迁到 `@base-ui/react`，全程保构建可过：

- **golden-pair 优先**：先用 CLI 取 radix/base 两份官方原版组件，`git merge-file` 三方合并把项目定制重放到 base 变体上——定制必须存活，禁 bulk `--all --overwrite`。
- **双模式**：整项目迁移（直接翻 `components.json` style）与渐进迁移（base 变体落 `<component>-base.tsx`，最后一个迁完再翻）。
- **对照表**：`class-mapping` / `consumer-props` / `overlays` / `menus` / `form-controls` 等参考文件逐组件给 API 与 class 映射，查表执行不凭记忆。
- **铁律**：干净 git 树开工、一组件一提交、迁前跑基线 typecheck、每个合并文件做 radix 残留扫描（干净合并不等于干净文件）。

完整指令见 [skills/migrate-radix-to-base/SKILL.md](skills/migrate-radix-to-base/SKILL.md)（官方原文）。

## 与 shadcn 插件分工

本插件管 radix 底座到 Base UI 的**迁移执行**；shadcn 插件管组件日常操作（查装组迁、主题预设）。三样易混淆物各管一段：CLI `shadcn migrate radix` 只做 `@radix-ui/react-*` 包统一（shadcn 插件的 cli.md）；两底座写码判据在 shadcn 插件 `rules/base-vs-radix.md`；真正的项目级底座迁移归本插件。存量 radix 项目迁移时才启用，新项目直上 base 的不开。

## 运行形态：CLI 型，不注册 MCP

| 项 | 值 |
| --- | --- |
| 仓库 | <https://github.com/shadcn-ui/ui>（skills/migrate-radix-to-base） |
| 收录 pin | f3e7de11（2026-12-07） |
| 运行依赖 | shadcn CLI（项目包管理器直调，Node ≥ 20.18.1）+ git merge-file |
| 启用策略 | 存量 radix 项目迁移期间项目级启用，迁完可关 |

## 上游同步

```bash
python3 scripts/sync-external-plugins.py check migrate-radix-to-base
python3 scripts/sync-external-plugins.py diff migrate-radix-to-base
python3 scripts/sync-external-plugins.py update migrate-radix-to-base
```

skill 目录内容禁改（LICENSE.md 随 `copy_extra` 落在 `skills/migrate-radix-to-base/`）；插件层文件不参与上游替换。收录插件版本跟上游走，不手工发版。
