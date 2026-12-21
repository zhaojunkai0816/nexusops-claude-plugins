# 贡献指南

## 仓库结构

- 市场目录：`.claude-plugin/marketplace.json`。
- 可安装插件：`plugins/<plugin-name>/`。
- 插件清单：`<plugin>/.claude-plugin/plugin.json`。
- 组件目录与清单位于同级：`skills/`、`agents/`、`hooks/`，以及脚本和资源目录。

## 设计要求

- 每项长期维护的方法或事实只能有一个权威归属。
- 不要为了目录对称而创建组件。
- 确定性检查交给脚本，语义审查交给专业 Skill。
- 合并组件时必须保留源知识，并在迁移映射中记录去向。
- 平台行为可能随版本变化，必须对照当前 Claude Code 文档核实。

## 验证 Better Harness

在仓库根目录执行：

```bash
python plugins/better-harness/scripts/inventory.py plugins/better-harness
python plugins/better-harness/scripts/inspect_harness.py plugins/better-harness
python plugins/better-harness/scripts/check_agent.py plugins/better-harness/agents
python plugins/better-harness/scripts/validate.py
python -m unittest discover -s plugins/better-harness/tests -v
```

存在 Hook 配置时，额外执行：

```bash
python plugins/better-harness/scripts/validate_hooks_config.py path/to/hooks.json
```

如果已安装 Claude Code CLI，还应运行当前版本的 CLI 插件校验器，并在干净的测试项目中验证安装与加载。静态脚本通过不等于运行时验证通过。
