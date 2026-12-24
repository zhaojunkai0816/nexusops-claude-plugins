---
name: web-workspace
description: "前端多包 workspace（pnpm workspace / packages/*）编码纪律：形态判定、根级安装、workspace:* 依赖方向、source/built 包选型、Gate 按包圈范围。当用户要「在 workspace 项目装依赖、加或改共享包、判断代码放哪个包、给包配依赖」，或提到 pnpm workspace、monorepo、多包、packages/*、workspace:* 时加载。"
user-invocable: false
---

# web-workspace —— 前端多包 workspace 编码纪律

管 pnpm workspace 多包前端的工程裁定：形态判定、安装、依赖方向、包形态、Gate 圈范围。pnpm 语法查官方文档，本 skill 只写工程裁定。单包项目（根无 `pnpm-workspace.yaml`）不适用本 skill，直接回单包方法论。

## 形态判定（动手前先做）

读 `pnpm-workspace.yaml` 与根 package.json 判形态，后续纪律按形态执行：

| 形态 | 信号 | 结构 |
| --- | --- | --- |
| 根兼应用 | 根 package.json 带 dev / build 应用脚本 | 根 = workspace 根 + 应用，共享包在 `packages/*` |
| 重形态 | 根 package.json 只管 workspace 编排 | 应用在 `apps/*`，共享包在 `packages/*` |

- workspace 根 = `pnpm-workspace.yaml` 所在目录，可能与 git 仓根不同（前后端同仓时前端 workspace 是子目录）。
- 两种形态纪律同一套，差别只在应用代码位置；重形态里应用也是 `--filter` 对象。
- 目录既非根兼应用也非 apps+packages（嵌套 / 变体）→ 按最近形态执行，差异写进任务汇报。

## 安装纪律

- 一切依赖操作在 workspace 根执行：全仓 `pnpm install`；给指定包装 `pnpm --filter <包名> add <依赖>`。
- 禁进包目录内跑 `pnpm install` / `npm install` / `yarn add`：产生包内独立 node_modules 与第二份 lockfile，全仓 lockfile 漂移。
- lockfile 唯一（workspace 根一份）。发现包内出现 `package-lock.json` / `yarn.lock` / 第二份 `pnpm-lock.yaml` → 删掉，回根重装对账。

## 依赖方向

- 共享包依赖声明用 `workspace:*` 协议。
- 方向单向：应用 → 共享包；共享包之间有真实复用才互依，禁为「以后可能复用」预建依赖。
- 出现环 = 拆包信号：把公共部分下沉为新共享包，不在环上补丁。
- 共享包禁反向依赖应用代码；用 `eslint-plugin-boundaries` + `import/no-cycle` 与单包分层同机强制。

## 包边界设计

新代码归属逐级上提、禁跳级：

| 级 | 判据 | 落点 |
| --- | --- | --- |
| 域内 | 只被本业务域用 | 应用内页面域目录（React `pages/<域>/` / Vue `views/<域>/`，含页面私有 api / types / schema / model / query-keys / components / dialogs / hooks 或 composables；跨域共享请求提 `api/<域>.ts`、共享 hook（React）/ composable（Vue）提顶层 `hooks/` / `composables/`、共享 key 工厂提 `api/query-keys.ts`；组织细则回单包方法论） |
| 应用共享 | ≥2 业务域共用、仍单应用 | 应用顶层共享层 |
| 包 | ≥2 应用真实共用 | `packages/*` 已有包或新建包 |

切包轴：按消费者边界与变更节奏切，不按技术类型切。

- 判据问句：两块代码总在同一批改动里出现 → 同包；消费者群不同 → 分包。
- 新项目起步不预建包：共享代码先留应用共享层，第二个消费者出现再下沉。
- 禁大杂烩包（misc / common / shared 万能筐），禁一组件一包的碎片化。

沉包 / 收包信号：

- 应用共享层被第二个应用需要（复制或跨应用引用）→ 下沉为共享包。
- 包只剩一个消费者、或与另一包总同时改 → 合并或收回应用内，不留空壳包。

## 包契约与形态

- `exports` 只暴露消费方实际 import 的面，包内目录结构不进契约；改 `exports` 视同改公共 API，跑依赖方的 Gate。
- 共享包默认 source package：`exports` 直出源码，无 build 脚本、无独立 tsconfig，编译由消费方构建器承担。
- 只有要独立发布 registry 或被 workspace 外项目消费时才升级 built package。

## Gate 按包圈范围

- 内环 Gate（type-check / lint / 单测）按受影响包收敛：`pnpm --filter <改动包>... run <gate>`（`...` 圈改动包加依赖它的包），不全仓跑。
- 受影响包拿不准 → 全量跑一遍，不猜。
- 全量门（交付基线 / CI）保留全仓执行；内环禁跑全仓 build。
