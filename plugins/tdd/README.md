# tdd

TDD（测试驱动开发）方法论原子 skill。借鉴 Superpowers 的 test-driven-development，落地为 nexusops 约定。

## 它是什么

纯方法论 skill `tdd-method`，与语言/框架无关：

- **红-绿-重构循环**：先写失败测试 → 看它失败 → 最小实现 → 看它通过 → 重构
- **铁律**：没有失败测试在前，不写任何生产代码
- **GREEN 三策略**：Fake It 造假 / 显然实现 / 三角化 + 技术债交接（reference，跨任务消化的登记项目 `docs/debt/` 台账并留 `DEBT-` 标记）
- **量化重构触发器**：圈复杂度>10 / 方法>20 行 / 类>200 行 + 坏味道→手法映射 + 大步重构三模式（扩张-收缩/抽象分支/绞杀者）（reference）
- **写好测试两原则**：命名能抓的 bug / 测真东西（reference）
- **遗留代码补测**：表征测试钉现状 / 黄金主 diff / 接缝解依赖（reference）
- **反合理化清单** + 修 bug 先复现 + 变异检查

`user-invocable: false`：从 `/` 菜单隐藏，Claude 写代码/修 bug 时自动加载。

## 不重复造轮子

本 skill 只管"怎么用测试驱动开发"。具体测试写法由对应插件给：

- Java JUnit（Jupiter）单测 → `java:junit`
- pytest 基础设施单测 → `autotest:pytest-unit-test`
- Playwright UI 测试 → `autotest:playwright-ui-autotest`
- 覆盖率 → `jacoco` / `pytest-cov`

项目特化（测什么/不测什么、分层）由这些插件与 agent 运行时 Grep 项目现状决定，本 skill 不假设。

## 结构

```
plugins/tdd/
├── .claude-plugin/plugin.json
└── skills/
    └── tdd-method/
        ├── SKILL.md                          # 红-绿-重构 + 铁律 + 反合理化
        └── references/
            ├── writing-good-tests.md         # 写好测试两原则 + 变异检查
            ├── green-strategies.md           # GREEN 三策略 + 技术债交接 + RED 失败三分类
            ├── refactoring-triggers.md       # 量化重构触发器 + 坏味道→手法映射 + 大步重构三模式
            └── legacy-code-testing.md        # 遗留代码补测：表征测试 / 黄金主 / 接缝
```

## 安装

```
/plugin install tdd@nexusops-plugins
```

改完重启 Claude Code 生效。
