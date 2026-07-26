# frontmatter 配置文件规范

> 插件可配置行为用 `.claude/<plugin-name>.local.md` 的 YAML frontmatter。本规则是「必须/禁止」硬约束。
> 配置机制见 `plugin-dev` skill 的 `plugin-settings`；解析踩坑见 memory `frontmatter-yaml-list-parsing`。

## 一、配置文件约定

| 项 | 约定 |
| --- | --- |
| 文件位置 | `.claude/<plugin-name>.local.md`（项目根） |
| 格式 | YAML frontmatter（`---` 之间）+ 可选 markdown body |
| 进 git | **不进**（.local.md 约定，用户本地配置） |
| 生命周期 | 用户管理，插件只读不写 |

- **文件名用 `<plugin-name>.local.md`**：与 marketplace.json 的插件 name 一致。如 `crg-auto-update.local.md`。
- **不进 git**：项目 `.gitignore` 加 `.claude/*.local.md`（nexusops 工作区已加）。

## 二、字段写法

### 标量字段

```markdown
---
enabled: true
mode: multi
workspace_root: /Users/zhaojunkai/Code/nexusops
repo_root: /path/to/repo
---
```

- 键值对，`key: value`，值带特殊字符可加引号。
- 布尔 `true`/`false`，字符串直接写。

### 列表字段（多行 YAML，禁内联数组）

```markdown
---
repos:
  - nexusops-base
  - nexusops-devops-platform
  - nexusops-pytest
---
```

- **必须多行格式**（`key:` 下一行 `  - item`，缩进两个空格 + 减号 + 空格）。
- **禁内联数组** `repos: ["a","b"]`——bash sed/awk 解析脆。

## 三、必备字段

| 字段 | 必备 | 说明 |
| --- | --- | --- |
| `enabled` | ✅ | `true` 启用，缺省/`false` 脚本静默退出 |

其余字段按插件语义自定义（如 crg-auto-update 的 `mode`/`workspace_root`/`repos`/`repo_root`）。

## 四、脚本解析（硬约束）

### 取 frontmatter

```bash
FRONTMATTER=$(sed -n '/^---$/,/^---$/{ /^---$/d; p; }' "$SETTINGS_FILE")
```

### 标量字段

```bash
MODE=$(echo "$FRONTMATTER" | grep '^mode:' | sed 's/mode: *//' | sed 's/^"\(.*\)"$/\1/')
```

### 列表字段（多行，须匹配缩进）

```bash
echo "$FRONTMATTER" | awk '/^repos:[[:space:]]*$/{f=1;next} f&&/^[[:space:]]+- /{gsub(/^[[:space:]]+- /,"");gsub(/[[:space:]]*$/,"");print;next} f&&/^[^[:space:]]/{f=0}'
```

- **必须用 `^[[:space:]]+- `** 匹配缩进列表项（行首空格 + 减号），**禁**用 `^- `（漏缩进行）。
- 边界：`repos:` 行进入列表模式 → 缩进项提取 → 遇非缩进行（`^[^[:space:]]`，新顶级字段）退出。

## 五、失败处理

- 配置文件不存在 → 静默 exit 0（未配置，跳过）。
- `enabled: false` → 静默 exit 0。
- 字段缺失 → 容错（`grep` 取不到为空，脚本判空跳过对应分支）。
- **不报错、不弹 stderr、不阻塞 Claude**。

## 红线

- **禁**配置文件进 git（.gitignore 排除 `.claude/*.local.md`）。
- **禁**列表字段用内联数组（多行 YAML 格式）。
- **禁**awk 用 `^- ` 匹配列表项（须 `^[[:space:]]+- ` 匹配缩进）。
- **禁**脚本因配置缺失/格式错报错或阻塞 Claude（静默 exit 0）。

## Checklist（写可配置插件时）

- [ ] 配置文件名 `<plugin-name>.local.md`，在项目根 `.claude/`。
- [ ] 项目 `.gitignore` 排除 `.claude/*.local.md`。
- [ ] 含 `enabled` 字段，缺省/`false` 静默退出。
- [ ] 列表字段用多行 YAML 格式（`- item`），非内联数组。
- [ ] 脚本标量用 sed/grep，列表用 awk 三段式（`^[[:space:]]+- `）。
- [ ] 配置缺失/disabled/字段缺失都静默 exit 0。
- [ ] README 写清配置文件格式 + 各字段语义。
