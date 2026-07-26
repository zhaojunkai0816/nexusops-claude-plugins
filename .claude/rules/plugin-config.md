# 插件配置规范

> 插件可配置行为分两种载体：**简单标量凭据用 `.env`（source）**，**复杂结构用 YAML + Python pyyaml 解析**。都不用 frontmatter、不用 bash sed/awk 解析 YAML。
> 解析踩坑见 memory `config-yaml-python-parsing`；凭据隔离见 memory `wechat-notify-key-separation`。

## 一、两种载体选型

| 场景 | 载体 | 解析方式 | 例子 |
| --- | --- | --- | --- |
| 简单标量（凭据/key/token） | `~/.claude/.env` | bash `source` | wechat-notify 的 `WECHAT_WEBHOOK_KEY` |
| 复杂结构（列表/嵌套/多字段） | `.claude/<plugin>.yaml`（项目根） | Python `pyyaml` | crg-auto-update 的 mode/repos/workspace_root |

- **凭据放全局 `~/.claude/.env`**：跨项目复用、不进任何 git。
- **项目特定配置放项目根 `.claude/<plugin>.yaml`**：跟项目走、不进 git（项目 .gitignore 排除）。
- **都不用 frontmatter**（`.local.md` + `---` 包裹）——多一层 sed 取 frontmatter 多余且易错。

## 二、.env（简单标量凭据）

### 文件格式（`~/.claude/.env`，不进 git）

```
WECHAT_WEBHOOK_KEY=<你的企微机器人key>
OTHER_TOKEN=<其他凭据>
```

### 脚本读取

```bash
ENV_FILE="$HOME/.claude/.env"
if [[ -f "$ENV_FILE" ]]; then
  set -a
  . "$ENV_FILE" 2>/dev/null || true
  set +a
fi
webhook_key="${WECHAT_WEBHOOK_KEY:-}"
[[ -z "$webhook_key" ]] && exit 0  # 缺失静默退出
```

- `set -a` 让 .env 变量导出到环境，`set +a` 关闭。
- 缺失/空 → 静默 exit 0，不报错。

## 三、YAML（复杂结构配置）

### 文件格式（`.claude/<plugin>.yaml`，项目根，不进 git）

```yaml
enabled: true
mode: multi
workspace_root: /path/to/workspace
repos:
  - repo-a
  - repo-b
repo_root: /path/to/repo
```

- 纯 YAML，无 `---` 包裹。
- 列表用多行格式（`repos:` 下 `- item`）。

### 脚本读取（Python pyyaml）

```bash
CONFIG_FILE=".claude/<plugin>.yaml"
[[ -f "$CONFIG_FILE" ]] || exit 0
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

- bash 用 `sed -n '1p'/'2p'...` 取标量，`sed -n 'N,$p'` 取列表多行。
- **容错**：Python `try/except` 吞语法错 + `sys.exit(1)` → bash `|| exit 0` 静默退出。

## 四、必备字段

| 字段 | 必备 | 说明 |
| --- | --- | --- |
| `enabled` | ✅（YAML 配置） | `true` 启用，缺省/`false` 脚本静默退出 |

`.env` 凭据类无需 `enabled`（有 key 即用，无 key 静默退出）。

## 五、失败处理（硬约束）

- 配置文件不存在 → 静默 exit 0（未配置，跳过）。
- `enabled: false` / 字段缺失 → 静默 exit 0。
- YAML 语法错 → Python 异常被吞，静默 exit 0。
- 凭据缺失 → 静默 exit 0。
- **不报错、不弹 stderr、不阻塞 Claude**。

## 六、前置依赖

- `.env` 方案：bash 内置 `source`，无外部依赖。
- YAML 方案：`python3` + `pyyaml`（`pip install pyyaml`）。README 注明依赖。

## 红线

- **禁**凭据进插件 git 仓库（放 `~/.claude/.env`，占位符写文档）。
- **禁**复杂配置用 bash sed/awk 解析 YAML（用 Python pyyaml）。
- **禁**配置用 frontmatter（`.local.md` + `---`）——纯 YAML 即可。
- **禁**配置文件进 git（项目 .gitignore 排除 `.claude/*.yaml` / `.env`）。
- **禁**脚本因配置缺失/格式错报错或阻塞 Claude（静默 exit 0）。

## Checklist（写可配置插件时）

- [ ] 凭据类用 `~/.claude/.env` + bash source；复杂配置用 `.claude/<plugin>.yaml` + Python pyyaml。
- [ ] 不用 frontmatter（`.local.md` + `---`）；不用 bash sed/awk 解析 YAML 列表。
- [ ] 项目 `.gitignore` 排除配置文件（`.claude/*.yaml` 等）。
- [ ] YAML 配置含 `enabled`，缺省/`false` 静默退出。
- [ ] Python 解析有 `try/except` 容错，异常静默退出不阻塞。
- [ ] 配置缺失/凭据缺失都静默 exit 0。
- [ ] README 写清配置文件格式 + 各字段语义 + 依赖（pyyaml）。
- [ ] 文档用占位符，不写真实凭据。
