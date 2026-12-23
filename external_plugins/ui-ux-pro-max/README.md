# ui-ux-pro-max

UI/UX 设计智能 skill，收录自 [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill)（MIT）。**每个第三方开源 skill 单独一个插件**（本仓库约定），目录里的 `upstream.json` 记录"代码抄自哪个上游仓库、哪次提交"，上游同步由仓库根 `scripts/sync-external-plugins.py` 管理。

## 它是什么

本地可搜索的设计知识数据库 + Python 查询工具，给 Claude 做 UI 时提供有依据的视觉决策：

- **数据**：84 风格 / 192 配色 / 74 字体搭配 / 192 产品类型推理规则 / 98 UX 准则 / 104 图标 / 16 GSAP 动效预设 / 25 图表类型，跨 22 个技术栈
- **三个入口**（`search.py`，零外部依赖，纯 Python 3）：
  - `--design-system`：产完整设计系统（风格+配色+字阶+特效+反模式），`--persist` 落盘 `MASTER.md` 跨会话复用，`--variance/--motion/--density` 三档微调
  - `--domain <域>`：按维度深查（style / color / typography / ux / chart / gsap / icons / landing / react …）
  - `--stack <栈>`：出具体技术栈的落地指南

## 怎么用

Claude 在做 UI 设计/实现/审查任务时自动引用，也可 `/ui-ux-pro-max:ui-ux-pro-max` 手动调。脚本由全路径调用（写死在 SKILL.md 里）：

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/ui-ux-pro-max/scripts/search.py" "<query>" --design-system
```

## 与其他插件的分工

- 本插件只管**设计知识查询与视觉决策依据**
- 产品设计流程（PRD/脑暴/优先级）归 `product-design`
- 前端编码规范（React 组件纪律 + lint hook）归 `react`
- 交互设计工艺（线框/状态机/可访问性审查）归 `agile-dev:uiux-designer`

## 上游同步（怎么更新这个插件）

```bash
python3 scripts/sync-external-plugins.py diff                  # 核对内容 = 上游 + 已声明改写（查未登记手改）
python3 scripts/sync-external-plugins.py check                 # 查所有收录插件的上游有没有新版本
python3 scripts/sync-external-plugins.py update ui-ux-pro-max  # 拉上游最新，整目录替换
```

- `upstream.json` 元数据：上游仓库/子目录、收录时的 commit SHA、路径改写规则
- **内容/配置边界**：SKILL.md 正文、references、data、脚本逻辑 = 上游内容，禁改；装载路径、frontmatter 可见性等配置允许适配插件仓库，但必须走 `upstream.json` 的 `replacements` 声明（update 自动重放）或放插件层文件，否则会被 update 冲掉
- 上游同仓库还有 6 个姊妹 skill（design / banner-design / ui-styling / brand / slides / design-system），如需引入各自新建独立插件，`upstream_path` 指过去即可
