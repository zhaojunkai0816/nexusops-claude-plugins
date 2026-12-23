# impeccable

前端设计迭代与检测 skill，收录自 [pbakaus/impeccable](https://github.com/pbakaus/impeccable)（Apache-2.0）。**每个第三方开源 skill 单独一个插件**（本仓库约定），`upstream.json` 记录代码来源与同步基线，上游同步由仓库根 `scripts/sync-external-plugins.py` 管理。

## 管什么

把「设计要大胆」从原则变成可执行动作，并给界面做机械化体检：

- **24 个命令**：`bolder` / `quieter` / `distill` / `colorize` / `typeset` / `layout` / `animate` / `delight` / `overdrive`（推进与增强）、`critique` / `audit`（评审）、`polish` / `harden` / `clarify` / `adapt` / `optimize` / `onboard`（收尾）、`shape` / `init` / `document` / `extract`（规划与沉淀）、`live` / `generate`（浏览器内变体迭代）。
- **62 条 anti-slop 规则**：确定性检测（无需 LLM/API key），覆盖破图、溢出、对比度、渐变文字、发光阴影、设计系统漂移、拥挤间距、跳级标题等。
- **项目上下文**：`init` 产 `PRODUCT.md`，`document` 产 `DESIGN.md`，后续命令据此保持品牌一致。

## 分工边界

| 关注点 | 归谁 |
| --- | --- |
| 界面怎么改大胆、怎么打磨、怎么机械检测 | **impeccable**（本插件） |
| 审美方向与「不做模板默认」的原则 | `frontend-design` |
| 风格/配色/字体/UX 准则的检索与设计系统 | `ui-ux-pro-max` |
| 设计规格产出、独立视觉评审与 a11y 深审门 | `agile-dev:uiux-designer` / `agile-dev:uiux-reviewer` |

`impeccable` 的 SKILL 明确 **The brief wins**：项目已定的品牌方向、字体、配色优先，不会被 anti-slop 规则强改。

## 用法

Claude 在 UI 设计/改造/评审任务中按 description 自动加载；也可手动调：

```text
/impeccable:impeccable bolder 定价卡片
/impeccable:impeccable critique 结算页
/impeccable:impeccable audit 设置页
/impeccable:impeccable polish 订单列表
```

上游文档把入口写作 `/impeccable <子命令>`；本 marketplace 用插件命名空间形式 `/impeccable:impeccable`。

## 引擎与自动检测

skill 自带的启动器 `skills/impeccable/scripts/impeccable` 首次运行会下载自包含引擎二进制（约 19MB，无需 Node），并用 `scripts/engine-checksums.txt` 校验。受限网络可让它走镜像：

```bash
export IMPECCABLE_DOWNLOAD_BASE="https://gh-proxy.com/https://github.com/pbakaus/impeccable/releases/download"
```

也可用 `IMPECCABLE_BIN` 指向已有二进制。引擎不可用时 skill 会按自带降级路径直接读 `PRODUCT.md` / `DESIGN.md` 继续，不阻塞设计工作。

**先预热一次**（跑任意 `/impeccable:impeccable` 命令或 `init` 即可），引擎会落到 `~/.impeccable/bin/<VERSION>/`；缓存后自动检测 hook 才生效。

## 自动检测 hook

`hooks/hooks.json` 是**插件层适配版**，不是上游原样：

- `SessionStart` / `PostToolUse`（`Edit|Write`）/ `Stop` 三事件；`shell: bash` + `onFailure: continue`。
- `hooks/scripts/impeccable-hook.sh` 先检查引擎是否已缓存（`IMPECCABLE_BIN` → 插件内 `scripts/bin/<os>-<arch>` → `~/.impeccable/bin/<VERSION>`），未缓存直接静默 `exit 0`——**绝不在 hook 内下载**；执行失败也 `exit 0`，不阻塞 Claude。
- 关闭：项目 `.impeccable/config.json` 设 `hook.enabled: false`，或环境变量 `IMPECCABLE_HOOK_DISABLED=1`。
- 上游 4 个 helper agents 未收录，相关重流程走 skill 自带的 degraded inline 路径。

## 收录范围

- **已收录**：`skills/impeccable/` 整目录（SKILL.md + references + scripts + data + LICENSE + NOTICE.md），内容未改写。
- **未收录**：上游 `plugin/agents/` 的 4 个 helper agents（asset producer / documenter / finish reviewer / manual edit applier）；缺失时 skill 走自带的 degraded inline 路径。
- **hooks 为插件层适配**：上游 `plugin/hooks/hooks.json` 未原样收录；本插件的适配版见上节，满足仓库「hook 静默、不阻塞」红线。

## 上游同步

```bash
python3 scripts/sync-external-plugins.py check impeccable    # 查上游是否有更新
python3 scripts/sync-external-plugins.py diff impeccable     # 核对内容 = 上游 + 已声明改写
python3 scripts/sync-external-plugins.py update impeccable   # 整目录替换并刷新 vendored_sha
```

上游内容禁改；本地适配只走 `upstream.json` 的 `replacements` 或插件层文件。
