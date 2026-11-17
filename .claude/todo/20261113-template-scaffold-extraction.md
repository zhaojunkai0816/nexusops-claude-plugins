# 模板脚手架抽离（剩余项）

> 2026-11-13 记录；2026-11-16 第一批落地（A/B/C-Java/E/F 核心 + Boot 4.1 基线）。本文件只保留未完成事项。
> 已落地形态与用法见 `plugins/project/README.md`、`nexusops-project-scaffold/README.md`、`nexusops-template-library/README.md`。

## 已完成（不再展开）

- 两仓落地：`nexusops-project-scaffold`（`common/` + `java/`）与 `nexusops-template-library`（`dockerignore` / `docker-java` / `nginx-web` / `compose` / `deploy` / `autotest`）。
- `plugins/project/scripts/scaffold.py`：`list` / `info` / `render` / `verify` / `diff` / `update`；变量完整性 / 标识符 / 残留占位符三道校验；原子落盘；`.scaffold.json`；已有项目续渲与同路径冲突检查；单元测试 14 例。
- `project:new` 改为「渲染骨架 + 拉选中部件 + 冒烟」，`project:update` 接入 `.scaffold.json` 的 diff/update；插件 reference 从全文模板改为索引。
- Java 基线切 Spring Boot 4.1.2 + springdoc 3.2（见 `docs/decisions/adr-20261116-spring-boot41-baseline.md`）。
- 冒烟链路：Java `mvn validate` / `compile`、Dockerfile `buildx --check`、`docker compose config`、`bash -n`、`python3 -m compileall`。

## 一、标准组合 preset（优先）

### 背景

第一批已落 Java 项目模板 + 收录库（autotest / docker / compose / deploy / nginx）。"标准新项目"= Java 后端 + React 前端 + autotest + 部署脚本，当前**只缺 React 部件与 preset 机制**。

### 建议

- 项目模板库补 `react/`（约 10 个配置文件：package.json / tsconfig / eslint flat + jsdoc 门 / vite / tailwind / vitest / index.html / main.tsx），定位是"配置清单"不是代码库。
- 新增 `presets/standard.yaml`：只声明选中哪些部件（backend / frontend / autotest / deploy），**不是模板副本**；`scaffold.py render --preset standard` 按清单依次渲染。
- `project:new` 流程简化为：先问「标准组合？」→ 是则展示 standard 基线并确认后一条命令渲染；否则走现有「问部件与栈 → 组装」。

### 维护承诺分级

| 范围 | 承诺 |
| --- | --- |
| standard preset 涉及部件（java / react / autotest / deploy） | CI 绿 + 基线随升级更新 |
| Python / Vue / vanilla | **不建模板**，继续走 reference 对表生成 |
| 其他非标准 | 自己准备，parts 目录给参考 |

### 判定标准

是否为一个栈建模板：① 进 standard preset → 必须建且 CI 绿；② 不进但有人实际要用 → 按需建，同时补冒烟；两条都不满足 → 不建。

## 二、其余栈项目模板（按需，非承诺）

### 背景

Python/FastAPI、Vue、vanilla 暂不建模板，`project:new` 继续走「按 reference 对表落骨架」。不预先铺没人用的模板——维护成本（CI + 基线更新）会随栈数线性增长。

### 触发条件

出现真实项目要按该栈初始化时再补，同构形态：`<stack>/baseline.yaml` + `<stack>/files/` + `template.yaml`；补的同时补整栈冒烟（`uv run ruff check` / `pnpm build`），再改 `project:new` 的渲染分支。

### 证据

`plugins/project/references/python.md` / `vue.md` / `vanilla.md`。

## 三、`lint/` 收录条目

### 背景

todo 早期结构草图列了 `lint/`，但插件仓没有可抽的独立 lint 条目（Checkstyle 两件已在 Java 项目模板内；前端 eslint 配置在 reference 里）。

### 建议

先盘点可独立拿走的 lint 条目（前端 `eslint.config.js`、Python `ruff` 配置）；确认有真实来源再收录，不为目录对称造空条目。

## 四、CI 冒烟

### 背景

两仓均无 CI 配置；当前冒烟靠本地脚本（`nexusops-project-scaffold/scripts/render-smoke.sh`、`scaffold.py verify`）。

### 建议

接 Codeup 流水线后，每仓一个 job：模板仓渲染 + 栈构建；收录库逐条目冒烟（`dockerfile-check.sh` / `compose config` / `bash -n` / `compileall`）。未接 CI 前不宣称「CI 冒烟已覆盖」。

## 五、模板源托管与 sha256 pin

### 背景

Codeup 归档 URL 实测返回 302（需鉴权），`plugins/project/references/scaffold-sources.yaml` 的 `url` 仍为空；当前开发机走 `project.local` 的 `REPO_*` 路径。

### 建议

确认 Codeup 归档的鉴权形态（token/内网直连）后，把两仓 `dev` ref 的归档 URL + sha256 写入 sources；`scaffold.py` 已支持 URL 下载、缓存与 sha256 校验，不需要改渲染逻辑。

## 六、`--layout multi`

### 背景

当前只支持 monorepo（多部件渲染到同一项目根）；todo 规划的 `--layout multi` 未实现。

### 建议

`multi` 只多一步：按部件 target 子目录各自 `git init`，不改渲染/校验逻辑；出现真实拆仓需求再做。

## 七、nginx 镜像内构建（多阶段）变体

### 背景

`nginx-web` 条目当前只有「宿主构建 dist 只 COPY」变体；多阶段（镜像内 pnpm build + alpine musl 原生绑定补装）仍在 `devops:docker` 的 `nginx/deploy.md` 规则里。

### 建议

出现「构建机无 Node/pnpm」的项目时，把多阶段变体作为第二个条目（`nginx-web-builder`）落地，变量与冒烟同现有条目；不强行合并成一个带条件分支的模板。

## 八、`project:update` 读 `baseline.yaml`

### 背景

`project:update` 的版本矩阵仍读 `plugins/project/references/*.md`；模板库 `baseline.yaml` 是机器可读基线，但 update 未直接消费。

### 建议

先保持双份（reference 给人读、baseline 给渲染器），用一致性检查防漂移（baseline 版本项 ↔ reference 版本表）；确认稳定后再让 update 只读 baseline。

## 九、规则按需化（D，第二期）

### 背景

`.claude/rules/` 目前全量自动加载；todo 规划的 `applies_when` 按栈/文件信号实例化未做，且不属于本批模板抽离的阻塞项。

### 建议

保持现状；预防性规则常驻的价值高于按需裁剪，只对补救性规则（迁移/拆解类）加信号判定。