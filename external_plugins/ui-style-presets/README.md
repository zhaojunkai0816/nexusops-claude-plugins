# ui-style-presets —— 品牌/营销视觉预设卡库

把「Linear 风 / Vercel 风 / Stripe 风」这种**品牌审美预设**变成 agent 可用的具体数值：84 张品牌官网 DESIGN.md 风格卡 + 一个自研选卡灌注 skill。选卡后把卡的令牌（语义色 hex / 字体层级 / 间距 / 圆角 / 组件状态规格）灌进**项目根 DESIGN.md**，作为设计 / 编码 / 评审三方共用的视觉值真相源。

**适用面**：卡全部来自品牌官网/营销面，只供颜色、字族、圆角、组件形态。企业产品内 UI 的版式、密度、表格/表单/状态规格不在本库，走 `ui-ux-pro-max`（dense dashboard）与 `impeccable`（Operate）。

## 结构

```
external_plugins/ui-style-presets/
├── presets/                            # 上游收录数据（update 只整目录替换这里，禁手改）
│   ├── <预设名>.md                     # 84 张风格卡，文件名即预设名（linear.app.md / vercel.md …）
│   │                                   #   frontmatter 令牌 + 固定章节（同 DESIGN.md 官方规范）
│   └── LICENSE                         # 上游 MIT
├── skills/style-presets/
│   ├── SKILL.md                        # 选卡与灌注方法论（consumer：agile-dev:uiux-designer / react·vue-developer / agile-dev:uiux-reviewer / /agile-dev:ui）
│   └── references/preset-catalog.md    # 选卡目录表（脚本生成，含每卡在线预览链接）
└── scripts/gen_catalog.py              # 目录表生成脚本
```

## 分工边界

- **本插件管**：品牌视觉锚定与令牌灌注（选卡 → 灌 DESIGN.md → preset 锚定标记）。
- **产品内 UI 核心**：设计系统与 dense 密度（`ui-ux-pro-max`）+ 界面改造与机械检测（`impeccable`）；本库不给产品版式。
- **不归本插件**：审美方向方法论与大胆构图（`frontend-design`）；UI 设计规格产出与评审（`ui` 插件的 uiux-designer / uiux-reviewer）；shadcn/ui 官方样式（`ui-ux-pro-max:ui-styling`）。
- 灌注后的项目 DESIGN.md 是唯一运行时真相源——未装本插件的机器/项目照常用 DESIGN.md，不依赖 presets/。

## 数据来源与许可

- 风格卡数据收录自 [VoltAgent/awesome-design-md](https://github.com/VoltAgent/awesome-design-md)（`design-md/` 目录，MIT，LICENSE 随 `presets/` 保留）。每卡是从对应网站公开 CSS 提取的衍生设计分析；各品牌视觉归原品牌方所有，卡仅供内部风格参照，产出物不对外宣称与该品牌关联。
- 收录登记见 `upstream.json`（数据收录形态：`target: "presets"` 落点 + `exclude` 剔除上游外链占位桩 README + `flatten_files` 把 `<品牌>/DESIGN.md` 上提为 `<预设名>.md`，均为声明的机械变换，update/diff 两侧对称应用）。卡的在线预览链接（getdesign.md）由 gen_catalog.py 确定性生成进目录表，不改动收录内容。

## 维护

```bash
python3 scripts/sync-external-plugins.py update ui-style-presets      # 拉上游替换 presets/ + 回填 sha
python3 external_plugins/ui-style-presets/scripts/gen_catalog.py  # update 后必跑，刷新选卡目录表
python3 scripts/sync-external-plugins.py diff ui-style-presets        # 核对零手改
```

上游卡 frontmatter 存在拼写瑕疵（如 Stripi/Supabaze）——原样收录禁修；发现内容有误到[上游仓库](https://github.com/VoltAgent/awesome-design-md)修，再走同步。上游新增品牌自动进 presets/，但 SKILL.md 的别名表需人工补常用项。

依赖：`python3`（gen_catalog.py 仅标准库，无第三方依赖）。
