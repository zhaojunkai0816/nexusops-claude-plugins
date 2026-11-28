---
name: md-format
description: "Markdown 语法层格式化：md-format.mjs 对 .md 做确定性 safe-fix（行尾空格/EOF 换行/连续空行/标题空格与前后空行/引用空格/fence 统一与间距，代码块内容保护），--check 当门禁、--fix 一键修复，--lint 查标题层级与段落长度。当用户要「格式化 markdown、md 排版检查、修 md 格式、文档格式门禁」，或写完/改完 .md 要过格式时使用。管语法层排版；内容层（结构/四律/措辞/重复）归 skills 插件机检。"
user-invocable: false
---

# md-format —— Markdown 语法层格式化

本 skill 管 .md 的语法层排版：默认 8 条确定性规则修空白、标题、引用、fence；代码块内文本全程不动；幂等（重跑无变化）。内容层问题（结构、四律、措辞、重复）不归本 skill。

## 何时用

| 场景 | 动作 |
| --- | --- |
| 写完/改完 .md 要过格式 | 先 `--check` 看违规，再 `--fix` 修复 |
| 文档入库前门禁 | `--check`（退出码 1 = 有待修复，接 CI / pre-commit） |
| 只查写作质量不修 | `--lint`（标题层级/段落长度，WARN 不计败） |

## 调用

```bash
node "${CLAUDE_PLUGIN_ROOT}/scripts/md-format.mjs" --check plugins docs --exclude docs/references
node "${CLAUDE_PLUGIN_ROOT}/scripts/md-format.mjs" --fix path/to/file.md
node "${CLAUDE_PLUGIN_ROOT}/scripts/md-format.mjs" --lint docs --exclude docs/references
```

`${CLAUDE_PLUGIN_ROOT}` 不可用时 Glob 定位 `**/markdown/scripts/md-format.mjs`。参数：`--fix`（默认 `--check` 只查不改）、`--lint`、`--exclude <路径前缀,..>`、`--only <规则,..>`、`--skip <规则,..>`。目录递归收集 .md；node_modules、点开头目录、收录插件（upstream.json）自动跳过。

**第三方快照不格式化**：vendored 参考文档（本仓 `docs/references/` 等）内容原样收录，全仓跑时必须 `--exclude` 隔离。

## 默认 8 条 fix 规则

执行顺序即数组顺序（fence 先保护代码块，段落空行最后收口）：

| 规则 | 修什么 |
| --- | --- |
| code-fence-style | `~~~` fence 统一为三个反引号 |
| code-fence-spacing | fence 前后补空行 |
| trailing-spaces | 行尾空格（代码块内不动） |
| heading-space | `#` 后补空格 |
| heading-blank-lines | 标题前后各留一个空行 |
| blockquote-space | `>` 后补空格、同行连续 `>` 压紧（限同行，不吞空引用行） |
| consecutive-blanks | 段落间连续空行压到上限（1） |
| eof-newline | 文件末尾补一个换行 |

默认关、按需 `--only` 开的两条风格规则：`list-marker-style`（列表符号统一）、`list-indent`（缩进按层归一）——对第三方快照与合法悬挂缩进都会做无主改动。

## 出参与退出码

- 逐文件一行：`✅ 达标` / `🔧 已修复`（--fix，附命中规则）/ `❌ 待修复`（--check，附规则）；lint 命中逐条 `WARN 规则 第 N 行：说明`。末尾汇总一行。
- 退出码：`0` 全部达标；`1` check 模式存在待修复文件；`2` 用法错误。
