# markdown

Markdown 语法层格式化器与质量门：`md-format.mjs` 单文件 CLI，默认 8 条确定性 safe-fix + 写作质量 lint，代码块内文本全程保护，零外部依赖（Node ≥ 24）。

## 它是什么

| 组件 | 管什么 |
| --- | --- |
| `markdown:md-format` | 语法层排版方法论：何时用、调用方式、规则清单、出参与退出码（Claude 写/改 .md 后自动引用） |
| `scripts/md-format.mjs` | 引擎本体：`--check` 门禁 / `--fix` 修复 / `--lint` 写作质量（标题层级、段落长度）/ `--exclude` 隔离第三方快照 |

分工边界：本插件管语法层（空白、标题、引用、fence）；内容层（结构反模式、排版四律、措辞、跨文件重复）归 `plugin-dev` 插件三机检与 `plugin-dev:skill-judge`，两层互补不重复。

## 规则面

默认 8 条（fence 先保护代码块，段落空行最后收口）：code-fence-style → code-fence-spacing → trailing-spaces → heading-space → heading-blank-lines → blockquote-space → consecutive-blanks → eof-newline。

默认关、`--only` 显式开的两条风格规则：`list-marker-style`（列表符号统一）、`list-indent`（缩进归一）。
纯风格偏好，对第三方快照与合法悬挂缩进会做无主改动，不进默认集。

lint（只报不修不计败）：`heading-depth`（>4 级）、`long-paragraph`（>500 字）。

## 引擎来源（尊重开源）

规则思路（safe-fix 口径、代码块占位保护、fence 先行/空行收口的执行顺序）借鉴 [weihuanChen/markdownpreview.org](https://github.com/weihuanChen/markdownpreview.org) 的 `lib/formatter`（MIT），按本仓口径重写实现：默认规则集只含无风格争议的修复、修复其 blockquote 正则跨行吞空引用行（破坏 GitHub alert 块）的缺陷、剥离 preset 体系/i18n 间接层/学术规则/diff 依赖、占位符还原改 split/join 防 `$` 模式副作用。学术写作 12 条规则与站点 UI 未移植。

## 接线（本仓）

- `scripts/self-lint.sh` 第四步：`md-format --check` 全仓 md 门禁。
- `--exclude docs/references` 隔离第三方快照。
- 新写/大改的 .md 提交前 `--check` 对应文件零退出。

## 安装

```
/plugin install markdown@nexusops-plugins
```

改完重启 Claude Code 生效。脚本可独立于插件使用（`node md-format.mjs -h`）。
