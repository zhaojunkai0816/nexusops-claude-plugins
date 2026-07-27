# API 放置规则：就近优先，公共提升

> 适用：所有前端 API 调用与类型的组织。与 [react-tailwind.md](./react-tailwind.md)（样式）、[react-table-layout.md](./react-table-layout.md)（表格）、[react-design-values.md](./react-design-values.md)（设计）并列。
> 核心原则：**API 就近放置，公共提升**（feature-based / colocation）。

## 一、核心原则

**默认就近，公共例外。** 页面/组件专属的 API 放在对应目录下，只有真正跨域复用或全局消费的才提升到 `src/services/`。

- **就近**：API 与它的唯一消费者放一起，改一处只动一处，目录即边界。
- **公共提升**：当第二个消费者出现，再把 API 提到 `src/services/`。复用是事后确认的，不是事前预测的。

## 二、放哪？按消费者数量决定

| 场景 | 位置 | 例子 |
|---|---|---|
| 只 1 个页面用 | `src/pages/<page>/api.ts` + `types.ts` | `pages/system/module-manage/api.ts` |
| 只 1 个组件用 | `src/components/<comp>/api.ts` + `types.ts` | `components/tag/api.ts` |
| ≥2 个页面/组件域复用 | `src/services/<name>.ts` | `services/project.ts`（8+ 处用）|
| 全局消费（app/layouts/hooks） | `src/services/<name>.ts` | `services/auth.ts`、`services/menu.ts` |
| 组件域聚合（多 service 编排） | `src/components/<comp>/services.ts` | `components/roles/services.ts` |

**判断标准看事实**：grep 当前引用数。不要预判「这个域以后可能复用」而提前放公共--第二个消费者出现时再提升，成本很低。

## 三、文件命名与拆分

- **页面/组件专属**：`api.ts`（函数 + 值常量）+ `types.ts`（interface / type）。参照 `pages/system/dict-manage`、`pages/test/functional/case`。
- **公共 service**（`src/services/`）：单文件 `xxx.ts`，类型与函数可同文件（历史约定）。
- `api.ts` 顶部 `import type { ... } from './types'` 引本目录类型。

## 四、类型边界（类型复用 ≠ 函数复用）

类型被外部 `import type` 的频率高于函数复用。处理：

- 类型只页面内用 -> 跟 `api.ts` 同目录的 `types.ts`。
- 类型被外部 `import type` -> 它已经是公共的，留 `src/services/`，或抽到 `src/types/`。**不要**为了就近把被多处引用的类型下沉到某页面。

## 五、提升 / 下沉的时机

- **下沉**：公共 `src/services/xxx.ts` 长期只被 1 个页面/组件用 -> 接触时迁到对应目录。
- **提升**：页面 `api.ts` 出现第 2 个消费者 -> 迁到 `src/services/xxx.ts`，更新两处 import。
- 迁移是机械操作（拆/合文件 + 改 import + tsc），不必畏手畏脚，但**逐个迁、迁完即 tsc**。

## 六、禁止

- 不在 `src/services/` 堆单消费者 service（稀释「公共」信号）。
- 不预创建「未来可能复用」的公共 service。
- 不把全局消费的 service（如 menu / auth / permission）下沉到某个页面。

## 七、自检清单（新增 API 时）

- [ ] 这个 API 当前有几个消费者？grep 确认。
- [ ] 1 个 -> 放对应页面/组件目录的 `api.ts` + `types.ts`。
- [ ] ≥2 个或全局 -> 放 `src/services/xxx.ts`。
- [ ] 类型是否被外部 `import type`？是 -> 留公共。
- [ ] 命名遵循 `api.ts` + `types.ts`（页面/组件）或单文件（公共）。

## 范例

- 就近（页面）：`pages/system/dict-manage/{api,types}.ts`、`pages/test/functional/case/{api,types}.ts`
- 就近（组件）：`components/roles/services.ts`（组件域聚合）
- 公共：`src/services/project.ts`（8+ 消费者）、`src/services/auth.ts`（app.tsx 全局）
