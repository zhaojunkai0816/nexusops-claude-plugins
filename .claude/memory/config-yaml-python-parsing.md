---
name: config-yaml-python-parsing
description: 插件复杂配置用纯 YAML + Python pyyaml 解析（非 frontmatter、非 bash awk）——稳、支持嵌套/列表；awk 解析多行列表有缩进坑是前车之鉴
metadata:
  type: project
---

插件配置（如 crg-auto-update 的单/多仓库）用**纯 YAML 文件 + Python pyyaml 解析**，不用 frontmatter、不用 bash sed/awk 解析 YAML。

**为什么不用 frontmatter + bash 解析：**
- bash sed/awk 解析 YAML 脆——awk 解析多行列表须匹配缩进 `^[[:space:]]+- `，用 `^- ` 会漏缩进行（前车之鉴，见下）。
- frontmatter 多一层 sed 取 `---` 之间内容，多余且易错。
- YAML 不是给 bash 解析设计的，标量还行，列表/嵌套就难。

**正确方案（crg-auto-update 用）：**
- 配置文件 `.claude/code-review-graph.yaml`（纯 YAML，无 `---` 包裹），不进 git。文件名用工具名（code-review-graph）而非插件名，一眼看懂管什么。
- 脚本调 Python 一次性解析输出所需字段，bash 接收：
  ```bash
  PARSED=$(python3 -c "
  import yaml, sys
  try:
      c = yaml.safe_load(open('$CONFIG_FILE'))
  except Exception:
      sys.exit(1)
  if not c or c.get('enabled') is not True:
      sys.exit(1)
  print(c.get('enabled', False))
  print(c.get('mode', ''))
  print(c.get('workspace_root', '') or '')
  print(c.get('repo_root', '') or '')
  for r in (c.get('repos') or []):
      print(r)
  " 2>/dev/null) || exit 0
  ```
- bash 用 `sed -n '1p'/'2p'...` 取标量，`sed -n '5,$p'` 取 repos 多行列表。
- **容错**：Python `try/except` 吞 YAML 语法错 + `sys.exit(1)` → bash `|| exit 0` 静默退出，不报错、不阻塞 Claude。

**前置依赖**：`python3` + `pyyaml`（`pip install pyyaml`）。nexusops 环境已装（pyenv, pyyaml 6.0.3）。Python 启动开销 ~50ms，PostToolUse 每次编辑触发，可接受。

**前车之鉴（awk 解析多行 YAML 列表的坑，已弃用）：**
- ❌ `awk '/^repos:/{f=1;next} f&&/^- /'` 漏缩进行（YAML 列表项是 `  - item`，行首空格+减号，`^-` 只匹配行首减号）。
- 改用 `^[[:space:]]+- ` 匹配缩进可修，但仍不如 Python 稳，故整体换 Python。

**How to apply:**
- 插件配置含列表/嵌套结构 → 用 `.claude/<plugin>.yaml` + Python pyyaml 解析。
- 简单标量凭据 → 用 `.env`（source），见 [[wechat-notify-key-separation]]。
- 解析容错：Python 异常 → 静默退出，不阻塞 hook。
- 参考实现：`plugins/crg-auto-update/hooks/scripts/crg-post-update.sh`。

关联 [[plugin-marketplace-git-source-install]]、[[wechat-notify-key-separation]]。
