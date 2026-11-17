# react-lint-baseline —— React 项目 ESLint 分层边界 + 参数基线

> Gate1 `pnpm lint` 的机器基线（项目已有配置以项目为准，缺配置的按此追加）。三件事机械强制：
> **分层方向**（`eslint-plugin-boundaries`：pages/ 页面域 + 顶层共享，SKILL §一口诀的机器投影）、
> **参数上限**（核心规则 `max-params`：>4 收拢参数对象——AI 补丁式加参是膨胀主因，口径同
> `tdd:tdd-method` refactoring-triggers）、**循环依赖**（`import/no-cycle`）。样式 / 组件库 / 构建框架
> 等项目特化选型不在本文件（SKILL §一：agent Grep 项目现状，不假设）。

## eslint.config.mjs 追加（flat config）

```js
import boundaries from 'eslint-plugin-boundaries'

// 在既有配置数组后追加一个配置块（目录与页面框架按项目实际改——Umi src/pages/、Next app/ 等
// 文件路由框架沿用其路由目录，把 pattern 对齐真实目录即可，方向语义不变）
{
  files: ['src/**/*.{ts,tsx}'],
  plugins: { boundaries },
  settings: {
    'boundaries/include': ['src/**/*.{ts,tsx}'],
    'boundaries/elements': [
      // 顶层共享层（按项目实际目录增删）
      {
        type: 'shared',
        pattern: ['src/{api,components,hooks,layouts,stores,styles,types,utils}/**'],
        mode: 'full',
      },
      // 路由单列一类：它是唯一合法引页面的地方（懒加载注册）
      { type: 'router', pattern: ['src/router/**'], mode: 'full' },
      // 页面域：(*):domain 捕获域名，供「同域才可互引」判定
      { type: 'domain', pattern: ['src/pages/(*):domain/**'], mode: 'full' },
    ],
  },
  rules: {
    // 分层方向：页面域只引「本域 + 共享层」，共享层禁引页面域，域间互引即报（default disallow 兜底）
    'boundaries/element-types': [
      'error',
      {
        default: 'disallow',
        message:
          '${file.type}(${file.domain}) 禁止依赖 ${dependency.type}(${dependency.domain})——跨域共享先提顶层（SKILL §一判定口诀）',
        rules: [
          { from: 'domain', allow: ['shared', 'same'] },
          { from: 'shared', allow: ['shared'] },
          { from: 'router', allow: ['shared', 'domain'] },
        ],
      },
    ],
    // 参数上限：>4 即报（改收拢成参数对象/props 聚合，不给方法继续加参）
    'max-params': ['error', 4],
    // 循环依赖：出现即报（把被两边共用的部分下沉到共享层解）
    'import/no-cycle': ['error', { maxDepth: 1 }],
  },
}
```

- `eslint-plugin-boundaries` 需显式安装（`pnpm add -D eslint-plugin-boundaries`）；`import/no-cycle`
  来自 `eslint-plugin-import`（多数脚手架已带，没有则 `pnpm add -D eslint-plugin-import`）；
- `allow: ['same']` 指捕获域相同的实例（页面域只可引自己域）；文件路由框架（Next `app/` 等）把
  `domain` pattern 对齐路由目录、`router` 类型对应路由清单文件；
- 违规修复方向：跨域互引 → 提顶层共享；共享层引页面 → 被引部分下沉共享层；参数 >4 → 收拢
  参数对象；环 → 拆下沉公共依赖。

## Gate 接线

- 配置落好后无新增命令——Gate1 `pnpm lint` 一并跑，零错才算过；Gate2「组织自检」的依赖方向
  项由本基线机器兜底（见 [`react-gates.md`](react-gates.md) Gate2 表）；
- 项目 `.claude/rules/verification-gates.md` 存在则以其为准（`ainmm:initialize` 填实），缺失则
  按本文件通用配置执行，不凭记忆臆造。
