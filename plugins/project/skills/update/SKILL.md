---
name: update
description: 存量项目对团队标准的对账与补齐——扫描现状逐项对表（版本漂移/必配缺失/骨架缺口），三分类处置（缺→补 / 漂→问 / 按需→跳），确认后补齐并冒烟复验。当用户要「检查项目配置、对表标准、补齐配置、配置体检、缺依赖/缺配置、版本落后要不要升、技术栈对齐标准」时使用。 不要用于：从零初始化项目（查 project:new）、换栈迁移的实施（antd→element-plus / 换 DB 这类改存量代码的迁移不自动做——本 skill 只识别偏离并问用户，实施按规模走 architect / /agile-dev:director 或先改插件基线）、AI 上下文对账（/ainmm:update）、CRG 图谱对账（/code-review-graph:update）。
---

# update —— 存量项目对表补齐

> 基准与 project:new 同源：插件级 [references/](../../references/) 七份标准（java / python / react / vue / vanilla / autotest / images）——**new 正向对表落盘，本 skill 反向对账补齐**，单一真相源。幂等：已是绿的项跳过，跑多次结果一致。
> 场景：项目初始化时没按标准配齐（缺 allure/DB 驱动/faker 这类）、版本落后于基线、回头补某个部件。

## 对账流程

1. **确认对账范围**：问清这次对哪些部件（后端 / 前端 / autotest / 镜像部署，或全部）；后端先确认栈（Java / Python-FastAPI——项目内 Grep `pom.xml` / `pyproject.toml` 依证据判断，拿不准问用户，不瞎猜），前端先确认栈（React/Vue——项目内 Grep package.json 依证据判断，拿不准问用户，不瞎猜）。
2. **扫现状**：逐部件读项目实际配置——后端 Java 读 pom.xml（properties 版本 + 依赖 + 模块结构）、后端 Python 读 pyproject.toml/uv.lock + alembic.ini + ruff/mypy/pytest 配置 + src/app 目录骨架、前端读 package.json（依赖 + scripts + 配置文件存在性）、autotest 读 pyproject.toml/uv.lock（poetry.lock / requirements.txt / .flake8 / black 配置均为**必须迁移**信号）+ pytest.ini + .pre-commit-config.yaml + ruff 配置 + 目录骨架、镜像读 Dockerfile/docker-compose.yml/.env.example。
3. **逐项对表**：拿对应 reference（[java](../../references/java.md) / [python](../../references/python.md) / [react](../../references/react.md) / [vue](../../references/vue.md) / [vanilla](../../references/vanilla.md) / [autotest](../../references/autotest.md) / [images](../../references/images.md)）的版本表 + 必配清单 + Checklist 逐项 diff，产出对账报告：

   | 分类 | 判定 | 处置 |
   | --- | --- | --- |
   | **缺**（必配项没有：依赖/配置文件/骨架目录） | 标准「必配」清单里的项项目里找不到 | 列出 → 用户确认后按 reference 补齐 |
   | **漂**（版本偏离基线 / 形态偏离：pip vs uv，requirements vs pyproject） | 同一项存在但与基线不同 | **不自动改**——列偏离项问用户：①升回基线（版本小升级：改钉版 + 冒烟）②确认保留偏离（记入项目 README/AGENTS.md，标准要变则先改插件基线）③换栈级偏离（antd vs element-plus、换 DB、Flask 换 FastAPI）指路 architect / /agile-dev:director 单独立项，本 skill 不做实施 |
   | **按需**（标准标注「按需」的项没配） | openpyxl/POI 这类 | 跳过不报，或一行带过 |

   **Python 工具链不设「保留偏离」**：poetry / pip / black / isort / flake8 → **必须迁移到 uv + ruff**（按 `python:python-quality-gates` 的 `references/legacy-black-migration.md` 执行，配置见 `references/pyproject-template.md`）。迁移期可临时保留旧命令，但列为阻塞项，不得作为终态记入「保留偏离」清单。

4. **确认后补齐**：缺项按 reference 落（依赖 + 配置 + 骨架目录），逐项标注「补了什么、怎么验证」；补齐动存量文件前先读原文件，不盲覆盖项目已有内容（已有配置合并着加，不整体替换）。
5. **冒烟复验**：对齐 reference 各自的 Checklist 冒烟项——后端 Java `mvn compile`、后端 Python `uv sync` + `ruff check` + `mypy src` + `/health`、前端 `pnpm dev` / `pnpm test` 空跑、autotest 后端没起时 SKIPPED 全绿、镜像 compose 起 health 200。补齐后必须复验，不只改文件。
6. **质量度量 CLI 检查（条件步，机器级）**：项目要跑测试质量度量 / 补测时，对账 `QUALITY_TOOLS_DIR`（缺省 `~/Code/open`，可经 `~/.claude/.env` 覆盖）下 `crapper/`、`dryer/`、`mutator/` 三库齐备——缺则 `git clone https://github.com/unclebob/<name>` 补齐（**mutator 必须与 crapper 同级**；网络不通记报告不阻塞），并确认项目 `.gitignore` 含 `.metrics/`。布局细节查 `autotest:quality-metrics`；已装齐则跳过（幂等）。
7. **报告**：对账结果（绿/缺/漂/按需四类计数）+ 补齐清单（文件:行 + 内容）+ 保留偏离清单（用户确认的，含理由）+ 冒烟证据 + 每项补齐**附一行「如何回退」**。

## 红线

- **禁**未经用户确认改「漂」项——版本/形态偏离可能是项目有意为之，对账只报告不擅动；**例外**：Python 工具链（poetry/pip/black/isort/flake8 → uv + ruff）不设保留偏离，必须迁移（向用户明确列为必做项，按确认流程实施）。
- **禁**换栈迁移的实施（组件库/DB/包管理形态大迁移）——识别 + 指路，不越界改存量代码；**例外**：Python 工具链迁移按 `python:python-quality-gates` 的 legacy 指引实施（先向用户确认范围，迁移本身是强制项）。
- **禁**盲覆盖项目已有配置——合并式补齐（往 pom 的 properties 加行、往 markers 加枚举），不动项目自有内容。
- **禁**补齐后不冒烟就报完成——每个部件按其 Checklist 复验。

## Checklist（每次对账完）

- [ ] 对账范围与前端栈已确认（未瞎猜）。
- [ ] 报告四分类齐：绿 / 缺（已补）/ 漂（已确认处置）/ 按需（跳过）。
- [ ] 补齐是合并式落盘，未覆盖项目自有内容。
- [ ] 冒烟复验过（各部件 Checklist 项），证据在报告里。
- [ ] 质量度量 CLI 检查已过（跑度量场景：三库齐 + mutator 与 crapper 同级 + `.metrics/` 已 gitignore；未跑度量场景可跳过）。
- [ ] 保留的偏离已记入项目 README/AGENTS.md。
- [ ] 每项补齐附回退一行。
