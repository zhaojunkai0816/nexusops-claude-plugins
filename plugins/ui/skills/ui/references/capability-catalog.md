# UI 能力目录

`ui` 入口的路由依据。只登记已收录能力；外部组织或运行要求变化时同步本表，不复制外部 skill 正文。

## 内部专业能力

| skill | 解决什么 | 何时用 |
| --- | --- | --- |
| `ui-design` | 视觉方向、版式骨架、交互设计、规格与设计交接 | 要出 UI 设计规格、线框、浮层规格、重设计 |
| `design-system` | 设计令牌唯一真相、生成物漂移门、设计红线 eslint、设计资产现状识别与迁移 | 初始化或维护设计系统、调令牌、接设计 lint |
| `ui-states` | 页面状态与流转契约、13 项 coverage、schema 与校验 | 要列页面状态清单、建或校验 `ui-states.json` |
| `ui-review` | 独立视觉/交互评审、还原度对账、状态覆盖审计与判定 | 评审设计稿或实现后渲染、做视觉验收 |
| `a11y` | WCAG 2.2 A/AA 审查、键盘与读屏走查、缺陷分级 | 无障碍专项审查与整改 |

## 外部收录能力（按需调用，不复制正文）

| 能力 | 定位 | 调用条件 |
| --- | --- | --- |
| `frontend-design:frontend-design` | 视觉设计方法增强：视觉方向、反模板设计 | 新视觉方向或差异化设计要求 |
| `impeccable:impeccable` | 设计操作：shape / critique / audit / polish / layout / typeset / harden / optimize | 用户点名或需要设计改造、批判、审计、打磨 |
| `ui-ux-pro-max`（多子 skill） | 可检索设计知识库：风格、产品类型、UX 规则、技术栈指导 | 需要查询设计决策依据时。不作本地设计系统权威，不默认加载；`design-system` 子 skill 不与项目令牌真相冲突；`brand` / `design` / `slides` / `banner-design` 只用于对应专项任务 |
| `ui-style-presets:style-presets` | 品牌风格预设卡（视觉值来源） | 用户点名风格或需要视觉锚；只作值来源，选定值经 `design-system` 落 `design-tokens.json`，不把令牌值写进 `DESIGN.md` |
| `shadcn` / `antd` | 对应组件库 API、安装、迁移与使用规范 | 项目使用对应组件库时 |
| `chrome-devtools-mcp` / `playwright-cli` | 浏览器取证与交互执行 | 渲染截图、性能/网络/a11y 调试、交互验证 |

## 判据归属

- P0 anti-slop、操作面专项、版式拓扑硬检、P1/P2 清单归 `ui-review` 能力。
- 设计令牌结构与设计红线：`design-system` 的 references。
- 状态契约字段与 coverage 定义：`ui-states` 的 schema 与 references。
