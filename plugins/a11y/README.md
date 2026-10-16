# a11y

可访问性（a11y）审查方法论原子插件。原是 agile-dev 插件内 accessibility-specialist 专属的执行清单 skill，2026-10 按「原子能力一插件」分层提取独立——通用方法论不留在交付命令插件里。

## 它是什么

纯方法论 skill `a11y-audit-method`（`user-invocable: false`，从 `/` 菜单隐藏，对照 WCAG 审页面/修 a11y 缺陷时 Claude 自动加载）：

- **审查流程五步**：自动检查打底（主会话代跑 chrome-devtools/lighthouse）→ POUR 逐条人工核 → 键盘走查 → 读屏走查 → 分级出报告
- **WCAG 2.2 A/AA 全量清单**（reference）：按 Perceivable / Operable / Understandable / Robust 四原则组织，每条带 good/bad 对照
- **读屏走查**（reference）：VoiceOver/NVDA 命令 + 关键路径走查脚本 + 常见组件模式（模态焦点陷阱 / live region / 标签页 / 图标按钮）
- **缺陷三级分级**：critical（block）/ serious（request_changes）/ moderate（suggestion）
- **审查纪律**：语义 HTML 优先（no ARIA better than bad ARIA）、自动检查 ≠ 通过、不只走 happy path、改法可执行

## 分工边界

- a11y 审查执行方法论（清单/走查/分级）→ 本插件
- 独立会话深审执行者（对照清单跑完整审查、出报告）→ `agile-dev:uiux-reviewer`（a11y 深审模式，跨插件加载本 skill，已装则必载）
- 浏览器实操工具（a11y 审查/lighthouse/读屏调试）→ chrome-devtools-mcp（本 marketplace 已收录）
- 视觉设计工艺 → uiux-designer / frontend-design / ui-ux-pro-max；代码工程质量 → code-review

## 结构

```
plugins/a11y/
├── .claude-plugin/plugin.json
└── skills/
    └── a11y-audit-method/
        ├── SKILL.md                        # 审查流程 + 分级 + POUR 速查 + 纪律
        └── references/
            ├── wcag-aa-checklist.md        # WCAG 2.2 A/AA 逐条清单（good/bad 对照）
            └── screen-reader-walkthrough.md # 读屏走查脚本 + 常见组件模式
```

## 安装

```
/plugin install a11y@nexusops-plugins
```

改完重启 Claude Code 生效。
