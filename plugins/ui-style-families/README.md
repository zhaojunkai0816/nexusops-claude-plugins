# ui-style-families

类别级风格族资源 + 选族灌注 skill：从 [open-design](https://github.com/nexu-io/open-design) 的设计系统库里只收 **7 套风格族**，补上「品牌卡之外的方向锚」。

## 管什么

- **7 套风格族**：`agentic` / `application` / `artistic` / `bento` / `bold` / `brutalism` / `glassmorphism`。
- 每个族包含 `manifest.json`（名称/类别/描述）、`USAGE.md`（读序与 Do/Avoid）、`design-tokens.json`（结构化令牌）、`tokens.css`（实际值）、`components.manifest.json` 与组件预览。上游包不保证含 `DESIGN.md`。
- **选族灌注 skill**：按产品气质推荐 2–3 个族或命中点名族，把颜色/字体/间距/圆角令牌灌进项目根 `design-tokens.json`，`DESIGN.md` 只留族锚。

## 分工

| 关注点                                          | 归谁                                     |
| ----------------------------------------------- | ---------------------------------------- |
| 品牌级风格卡（Linear/Vercel/Stripe 等 84 张）   | [ui-style-presets](../ui-style-presets/) |
| 类别级风格族（brutalism/glassmorphism 等 7 套） | **本插件**                               |
| 审美方向与大胆构图                              | [frontend-design](../frontend-design/)   |
| 设计知识查询                                    | [ui-ux-pro-max](../ui-ux-pro-max/)       |
| 设计规格 / 状态 / 评审                          | `agile-dev` UI 链                        |

## DESIGN.md 辨析

- `presets/<族>/` 是**上游只读资源包**：选族时读取，整包不复制进项目；上游某版本若带 `DESIGN.md`，同样只读。
- 项目根 `DESIGN.md` 归 `impeccable`（`init` / `document` 生成），是项目唯一设计叙述。
- 选族只把令牌写进项目根 `design-tokens.json`，项目 `DESIGN.md` 只加一行 `风格族：<族名>`；**禁整卡/整包拷贝**，否则会与 impeccable 的格式与单一真相冲突。

## 用法

Claude 在需要「按产品气质选风格族」「brutalist 风/玻璃拟态/bento」时自动加载；族目录表在 `skills/style-families/references/family-catalog.md`。

## 收录与同步

- 来源：`nexu-io/open-design` 的 `design-systems/` 目录，`include` 白名单只保留 7 个族目录与 LICENSE，其余品牌/风格目录、`_schema`、README 全部裁掉。
- 同步：`python3 scripts/upstream.py update ui-style-families`（整目录替换 `presets/`，不碰自研 skill 与本 README）。
- 更新后必跑 `python3 plugins/ui-style-families/scripts/gen_catalog.py` 刷新族目录。
- 许可：Apache-2.0，`presets/LICENSE` 随目录保留；风格族是视觉参考，不声称与任何品牌有关联。
