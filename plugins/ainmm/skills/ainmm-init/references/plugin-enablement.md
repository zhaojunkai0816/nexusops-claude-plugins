# 机器私有信息与插件启用（落地机制）

> SKILL.md 步骤 4 读本文件：机器私有值如何命名 / 落盘，插件如何写项目 `settings.json`、worktree 基线与安装记录。主流程只保留载体表、按栈裁剪表与完成判据。

## 机器私有信息（`project.local.yaml`）

「每台机器不一样」的私有信息（仓外参考仓 / 基座仓绝对路径、账号 / 密码 / 连接信息）收口到 `project.local.yaml`，生成物一律引用 KEY，禁写实际值。

### KEY 命名

- 语义化大写，不加组织 / 品牌前缀。
- 仓外参考仓 → `REPO_<仓库名大写>`。
- 连接信息用应用实际变量名（`DATABASE_URL`、`APP_TIMEZONE`）或服务限定名（`MYSQL_*`）。
- 按归属加限定词，避开通用名（`HOST` / `PORT` / `USER` / `PATH` / `HOME` / `SHELL` / `TZ`）。
- bash 需要时 `nexusops-plugins env` 输出 `KEY=value` 供 eval。
- 机器私有值只进 `project.local.yaml`（gitignore）；团队共享配置进 `project.yaml`（入库）。

### 落盘

1. 产 `project.example.yaml`（copy 完整分节模板）：机器私有 KEY 集随项目变，追加在 `nexusops.env`，不整文件重写。
2. 骨架按 `ainmm:ainmm-norms` 的 `references/context-template.md`「project.local.yaml 骨架」节。
3. `nexusops.env` 只放 KEY + 空值 / 占位符，禁真实值。
4. 产 `project.local.yaml`，按实情填实，扫不到的 KEY 留空待用户填。
5. 项目 `.gitignore` 补 `project.local.yaml` 行（缺则补）。
6. 已有 `project.local.yaml` → 只补缺失 KEY 不覆盖。

- 收集信号：步骤 2/3 发现 workspace 之外的协作仓 → `REPO_*`。
- 连接信息优先用应用实际读取的变量名。
- 旧 KEY `DOC_AUTHOR` → 删除该 KEY 与生成物引用。
- KEY 清单写入装配方案回显（用户可改，改模板同步）。

### 规则预设声明（使用技术栈规则时）

- 项目内 vendored：
  - 预设解包到项目目录（如 `.nexusops/preset`）。
  - `project.yaml` 顶层写 `nexusops.preset: .nexusops/preset`。
  - 该目录按项目实际决定入库或 gitignore。
- 机器级：
  - 预设解包到 `~/.nexusops/preset/<version>`。
  - `project.local.yaml` 写 `nexusops.preset: <绝对路径>`。
- 校验：
  - `nexusops-plugins list -f json` 能加载预设才算完成。
  - 失败如实告知安装步骤，不静默当未配置。

旧载体（`workspace.local`、`workspace.example`、`settings.local.json`）由 `/ainmm:ainmm-update` 迁移。

## 插件启用（项目级，按栈裁剪，默认不全家桶）

带 hook 的插件一律项目级启用：用户级全局开会让 hook 在所有项目的每次编辑、Bash、Stop 触发。

| 项 | 做法 |
| --- | --- |
| 项目 settings | python3 最小 merge 写 `.claude/settings.json`：补 `extraKnownMarketplaces.nexusops-plugins`（git 源 `ref: dev`）与 `enabledPlugins` 子集；round-trip 失败还原不落盘，已有条目只补不改，`permissions.allow` 不动（CRG 白名单由步骤 11 补） |
| worktree 基线 | git 项目同一 merge 补 `"worktree": { "baseRef": "head" }`；缺则补、已有不覆盖；从当前本地分支最新提交派生 |
| 安装 | 读本机 `~/.claude/plugins/installed_plugins.json`；缺失由主会话 `claude plugin install <id>@nexusops-plugins --scope project` 补装，scope=user 或已装跳过，失败如实提示、重启生效 |
| 全新机器 | committed 声明不触发新机器拉取；队友先手装一次 `ainmm` 才能跑本 skill，安装命令进步骤 5 的「插件补齐」 |
| 其他 | ZCode 在「设置 → 插件」里启用；MCP 仍按需 `.mcp.json` 不强制全队 |

完成判据：四项落盘或如实注明跳过原因（`project.example.yaml` / `project.local.yaml` / `.gitignore` 行 / `settings.json`）。
