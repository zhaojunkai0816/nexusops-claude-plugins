# 配置载体改造：wechat-notify 用 .env，crg-auto-update 用 YAML+Python

## 背景

用户反思：md frontmatter 维护配置不是官方强制（是 plugin-dev skill 的模式之一），且 bash 解析 YAML 脆（已踩 awk 多行列表坑）。改成：
- wechat-notify：key 放 `~/.claude/.env`（`WECHAT_WEBHOOK_KEY=<占位符>`），脚本 source。比双路 fallback 简单。
- crg-auto-update：配置用 `.claude/crg-auto-update.yaml`（项目根，纯 YAML），Python pyyaml 解析。比 awk 解析稳。

## 目标 + 成功标准

**目标**：两个插件的配置载体换成更稳更简的方案，更新配套文档（README/memory/rule）。

**成功标准（可验证）**：
1. wechat-notify：脚本 source `~/.claude/.env` 读 `WECHAT_WEBHOOK_KEY`，发消息成功。
2. crg-auto-update：Python 解析 `.claude/crg-auto-update.yaml`，单/多仓库路由正确。
3. 旧配置文件（`wechat-webhook-key.txt`、`crg-auto-update.local.md`）的方案从 README/memory/rule 移除，换成新方案。
4. 改造后独立测试通过，脚本静默兜底不变。
5. commit + push master + dev。

## 已确认

- Python3 + pyyaml 6.0.3 可用（pyenv）。
- nexusops 工作区已有 .env 惯例（platform/test/gateway 各自 .env）。
- `~/.claude/.env` 不存在，需新建（key 值用户自行填，文档/计划用占位符）。
- 现有脚本改造点已确认（key 读取段 / frontmatter 解析段）。

## 改动清单

### 1. wechat-notify 改 `~/.claude/.env`

**新建 `~/.claude/.env`**（不进 git，用户填真实 key）：
```
WECHAT_WEBHOOK_KEY=<你的企微机器人 key>
```

**改 `plugins/wechat-notify/hooks/scripts/wechat-notify.sh`**：
- 删掉 `KEY_FILE` + 双路 fallback 逻辑。
- 改成：`[ -f "$HOME/.claude/.env" ] && set -a && . "$HOME/.claude/.env" && set +a`（source .env，`set -a` 让变量进环境）。
- 读 `webhook_key="${WECHAT_WEBHOOK_KEY:-}"`，空则静默退出。
- 保留 payload dump + 静默兜底不变。

**删旧 key 文件** `~/.claude/hooks/wechat-webhook-key.txt`（被 .env 取代）。

### 2. crg-auto-update 改 YAML + Python

**新建 nexusops 工作区 `.claude/crg-auto-update.yaml`**（不进 git）：
```yaml
enabled: true
mode: multi
workspace_root: /Users/zhaojunkai/Code/nexusops
repos:
  - nexusops-base
  - nexusops-devops-common
  - nexusops-devops-gateway
  - nexusops-devops-platform
  - nexusops-devops-test
  - nexusops-devops-react
  - nexusops-devops-pytest
  - nexusops-pytest
```

**改 `plugins/crg-auto-update/hooks/scripts/crg-post-update.sh`**：
- 删掉 sed 取 frontmatter + grep/sed 逐字段解析 + awk 多行列表那段。
- 改用 Python 一次性解析 YAML 输出所需字段，bash 接收：
  ```bash
  CONFIG_FILE=".claude/crg-auto-update.yaml"
  [ -f "$CONFIG_FILE" ] || exit 0
  read -r ENABLED MODE WORKSPACE_ROOT REPO_ROOT <<< "$(python3 -c "
  import yaml,sys
  try:
      c=yaml.safe_load(open('$CONFIG_FILE'))
  except: sys.exit(0)
  if not c or c.get('enabled') is not True: sys.exit(0)
  print(c.get('enabled',False), c.get('mode',''), c.get('workspace_root','') or '', c.get('repo_root','') or '')
  " 2>/dev/null)" || exit 0
  ```
- repos 列表也用 Python 输出（多行），bash `while read` 遍历匹配。
- 路由逻辑（single/multi 前缀匹配）保持不变，只是数据来源换成 Python 解析结果。

### 3. 更新 README

- `plugins/wechat-notify/README.md`：key 配置改成 `~/.claude/.env` 写法（占位符）。
- `plugins/crg-auto-update/README.md`：配置示例改成 `.claude/crg-auto-update.yaml`（纯 YAML，无 frontmatter `---` 包裹）。

### 4. 更新 memory + rule

- **memory `wechat-notify-key-separation.md`**：key 位置从 `~/.claude/hooks/wechat-webhook-key.txt` 改为 `~/.claude/.env`（`WECHAT_WEBHOOK_KEY`），脚本 source .env。
- **memory `frontmatter-yaml-list-parsing.md`**：改造为 `config-yaml-python-parsing.md`，讲 YAML + pyyaml 解析（不再用 frontmatter）。awk 坑作为"为何改用 Python"的历史教训保留一句。
- **rule `frontmatter-config.md`**：改造为 `plugin-config.md`，讲两种载体——简单标量用 `.env`（source），复杂结构用 YAML（pyyaml）；都不用 frontmatter。
- **rule `plugin-development.md`**：第五节"可配置行为"更新为引用新 rule。
- **MEMORY.md 索引**：同步更新文件名/描述。

### 5. nexusops 工作区 .gitignore

- 加 `.claude/crg-auto-update.yaml` 排除（配置不进 git）。
- `.claude/*.local.md` 规则可保留（无害）。

### 6. 不动

- 插件结构（plugin.json / hooks.json / marketplace.json）不变。
- SessionStart 脚本不变（无配置依赖）。
- 静默兜底/失败处理不变。

## 验证（Gate）

1. wechat-notify：写 `~/.claude/.env` → 模拟 Notification → 企微收到消息；删 .env → 静默退出。
2. crg-auto-update：写 `.claude/crg-auto-update.yaml` → 模拟 PostToolUse → 路由正确子仓库 update；multi/single/disabled/配置缺失都正确。
3. Python 解析容错：YAML 语法错/字段缺失 → 静默退出不报错。
4. JSON 合法性（plugin.json/hooks.json/marketplace.json 未变）。
5. 扫凭据残留。

## 置信度

- `.env` source 方案：高（标准做法，nexusops 各服务都这么用）。
- Python pyyaml 解析：高（pyyaml 是 YAML 母语，比 awk 稳得多）。
- Python 启动开销：~50ms/次，PostToolUse 每次编辑触发，可接受。
- ⚠ 待测：Python `yaml.safe_load` 在 hook 环境（cwd 是项目根）能正确读到相对路径 `.claude/crg-auto-update.yaml`。

## 提交

仓库内文件改完 → commit（中文 conventional-commits，无 AI 署名）→ 合 master → push master + dev。
nexusops 工作区 `.gitignore` 改动单独 commit 到 nexusops 根 repo（如需）。
