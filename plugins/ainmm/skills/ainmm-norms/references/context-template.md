# AGENTS.md / docs/ / MEMORY.md 上下文模板

> initialize skill 生成 ML1 起点骨架时参照。占位符 `<...>` 标注"按项目实际填"，不臆造；扫到真实信息则替换占位符。
> 载体分层：AGENTS.md 只写地图与「AI 不知道就会写错」的事实。机制约束在 `.claude/rules/`，完整陷阱在 `.claude/pitfalls/`，why 与长尾在 `docs/`，同一事实只留一处，其他载体写指针、不复述值。完整判据见 `ainmm:ainmm-norms` 的 `references/context-layering.md`。

## AGENTS.md 骨架（~100-200 行，地图而非手册）

> 可复制模板：`ainmm:ainmm-init` 的 `references/templates/AGENTS.md.tmpl`（按项目填实占位符）。

> 工作树隔离段：git 项目保留；非 git 项目整段删除。`<发起时所在分支>` 按 `git branch --show-current` 填实（如 dev/main），不臆造。

> 目录段形态说明：上面 `docs/` 一行是最小兜底成品（通用形态默认自省写法）。

> ainmm-init 步骤 3 用户确认知识目录后，按确认目录的片段拼接替换该行（既有布局先迁移到规范结构，外部 wiki 写入口指针），片段见 `knowledge:knowledge-layout`「先例词表」（四组）。

> 需求流见 `knowledge:knowledge-layout` 组二「AGENTS.md 目录段片段」。

> 仓库布局段（multi 工作区 / monorepo 多模块形态）：根 git + sibling 独立 git 子仓（multi）或单 git 仓多模块（monorepo）的项目，AGENTS.md 在「目录结构」段后增设「仓库布局」表（模块 ↔ 技术栈 ↔ 职责 + 分流说明，multi 行对象=子仓、monorepo 行对象=模块目录），模板见 `knowledge:knowledge-layout`「落位」节。

> monorepo 另有模块级 `<module>/AGENTS.md` 薄版（~30-60 行，经用户确认为确有独有复杂度的模块才生成，Claude 在该子树工作才按需加载，模板同 `knowledge:knowledge-layout`「落位」节）。单仓项目不增设。

## docs/ 与目录 README 骨架

知识目录装配、`docs/README.md` 根入口与目录 README 两段式骨架不在本模板维护：结构与骨架见 `knowledge:knowledge-layout` 的 SKILL.md「docs/README.md 骨架」节（ainmm-init 步骤 3 用户确认知识目录后按确认目录拼接）。

## MEMORY.md 骨架（根，空索引，本地记忆）

cp 本文件同目录 `memory-template.md` 到项目根为 `MEMORY.md`（骨架唯一真相源，全是注释占位）。

## `project.local.yaml` 骨架（项目根，机器私有信息收口）

`project.local.yaml` 是每台机器不一样的私有信息（仓外参考仓/基座仓绝对路径、连接信息/凭据）的唯一配置文件：

- 纯 YAML，顶层 `nexusops.env` 分节（`KEY: value`），由 `nexusops-rules` CLI 读取并深合并覆盖 `project.yaml`。
- shell 取值用 `nexusops-rules env` 输出 `KEY=value` 供 `eval`（bash hook 不解析 YAML）。
- 本体 gitignore 不进仓，入库模板 `project.example.yaml` 跟 repo 走。

生成物（AGENTS.md / docs / rules / pitfalls）涉及本机绝对路径或个人信息时一律引用 KEY，禁写实际值：

- KEY 用语义化大写名，不加组织/品牌前缀（`project.local.yaml` 是项目级单文件，不存在跨项目键名冲突）。
- 按服务/组件归属加限定词（`MYSQL_HOST`），避免与通用环境变量（`HOST` / `PORT` / `USER` / `PATH` / `HOME` / `SHELL` / `TZ`）同名。

`project.example.yaml`（入库模板）：

> 可复制模板：`ainmm:ainmm-init` 的 `references/templates/project.example.yaml.tmpl`（只放占位符）。

> `project.local.yaml` 本体按实情填实，不进 git（项目 `.gitignore` 补 `project.local.yaml`）。已存在则只补缺失 KEY，不覆盖；不依赖 Claude Code/ZCode 的 settings 注入。

## PREREQUISITES.md 骨架（项目根，环境预装清单）

项目自己的外部依赖真相源：CLI 型 skill / 脚本运行前先 `command -v <tool>`，缺失按本文件安装，不静默跳过、不伪造结果。团队共享、入库；不写机器私有值（路径/账号/凭据 → `project.local.yaml`）。

> 可复制模板：`ainmm:ainmm-init` 的 `references/templates/PREREQUISITES.md.tmpl`。

> 生成判定（哪些节留、每行填什么）在命令正文，不在本骨架重复。纯文档仓：第 0/10/11 节保留，第 1-9 节写「无」；无某类依赖的节写「无」不删节（保持节号稳定，update 好对账，插件 skill 引用的 `§1/§6/§9` 也才指得准）。

> 本文件是纯模板骨架，不含生成判定。判定与方法（docs 结构选型 / 陷阱分层 / 装配流程）在本 skill 其余 reference 与命令正文。
