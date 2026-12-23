# frontend-design

前端设计美学 skill，收录自 [anthropics/skills](https://github.com/anthropics/skills)（Apache-2.0，官方出品）。**每个第三方开源 skill 单独一个插件**（本仓库约定），目录里的 `upstream.json` 记录"代码抄自哪个上游仓库、哪次提交"，上游同步由仓库根 `scripts/sync-external-plugins.py` 管理。

## 它是什么

Anthropic 官方的前端设计指导 skill：让 Claude 产出有辨识度、production-grade 的界面，避开千篇一律的"AI 味"审美。核心纪律：

- **先定大胆美学方向再动手**：极简 / 最大化 / 复古未来 / 编辑杂志 / 粗野主义……关键是"有意图"，不是"堆强度"
- **落地五抓手**：有性格的字体组合（禁 Inter/Roboto/系统字体）、主色 + 锐利强调色、CSS-only 动效与加载编排、非对称/重叠/破格构图、背景氛围与视觉细节
- **负面清单**：禁紫渐变白底、禁千篇一律的卡片布局、禁代代收敛到同一个字体

纯指导型 skill，无脚本无数据，SKILL.md 一个文件 + LICENSE.txt。

## 怎么用

原样收录，**未做任何配置适配**（`upstream.json` 的 `replacements` 为空）——frontmatter 可见性等配置不自动套用本仓库约定，由用户明确指定后才加（指定后 update 自动重放）。

Claude 做前端 UI（组件/页面/海报/美化）时会自动引用；也可 `/frontend-design:frontend-design` 手动调。

## 与其他插件的分工

- 本插件管 **"怎么把 UI 做得有设计感"**（美学方向与实现品位）
- 设计知识查询（风格/配色/字体数据库）归 `ui-ux-pro-max`
- 前端编码规范（组件纪律 + lint hook）归 `react`
- 交互设计工艺（线框/状态机/可访问性审查）归 `agile-dev:uiux-designer`

## 上游同步（怎么更新这个插件）

```bash
python3 scripts/sync-external-plugins.py diff              # 核对内容 = 上游 + 已声明改写
python3 scripts/sync-external-plugins.py check             # 查上游有没有新版本
python3 scripts/sync-external-plugins.py update frontend-design  # 拉上游最新，整目录替换
```

上游 anthropics/skills 同仓库还有 docx/pdf/pptx/xlsx 等官方 skill，如需引入各自新建独立插件，`upstream_path` 指过去即可。
