# plugin.json 逐字段参考

> 何时读：写或改 plugin.json 需要确认某字段的确切语义、格式与校验口径时。骨架级决策（目录、发现机制、组件组织）读 SKILL.md 本体。

## 核心字段

| 字段 | 类型 | 必填 | 语义 |
| --- | --- | --- | --- |
| `name` | string | 是 | 插件唯一标识，kebab-case |
| `version` | string | 否 | SemVer `MAJOR.MINOR.PATCH`，缺省 `0.1.0` |
| `description` | string | 建议 | 一句话：是什么 → 管什么 → 分工边界 |

- name：小写字母开头，只含小写字母、数字、连字符；口径 `^[a-z][a-z0-9]*(-[a-z0-9]+)*$`。跨 marketplace 同名合法，同 marketplace 内唯一。
- version：发版必 bump（消费方 marketplace update 只认 version 变化）；预发布可带 `-alpha.1` / `-rc.1` 后缀。
- description：marketplace 列表与 `/plugin` 面展示用；写能力与正向边界，不写工作流总结。

## 元数据字段

| 字段 | 格式 | 用途 |
| --- | --- | --- |
| `author` | 对象 `{name, email?, url?}` 或字符串 | 署名；收录插件署上游作者（禁署自己） |
| `homepage` | URL | 文档站/落地页；源码地址归 repository |
| `repository` | URL 或对象 `{type, url, directory}` | 源码位置 |
| `license` | SPDX 标识 | `MIT` / `Apache-2.0` 等；表达式写法 `(MIT OR Apache-2.0)` |
| `keywords` | 字符串数组 | 检索分类；5-10 个，覆盖功能与技术栈词 |

## 组件路径字段

| 字段 | 默认 | 接受形态 |
| --- | --- | --- |
| `commands` | `./commands` | 字符串或数组（目录或单个文件路径） |
| `agents` | `./agents` | 同上 |
| `hooks` | `./hooks/hooks.json` | JSON 文件路径或内联配置对象 |
| `mcpServers` | `./.mcp.json` | JSON 文件路径或内联配置对象 |

三条关键语义：

1. **追加不替换**：自定义路径与默认目录同时生效，两边组件都注册；同名冲突报错。
2. **路径形态**：相对插件根、`./` 开头、正斜杠；禁绝对路径、禁 `../` 上跳、禁反斜杠。
3. **内联 vs 外置**：hooks/MCP 配置小（几十行内）可内联；大或多组配置外置 JSON 文件。

## 校验常见错型（正例 / 反例）

```json
// 反例：含空格与大写
{ "name": "My Plugin" }
// 正例
{ "name": "my-plugin" }
```

```json
// 反例：绝对路径
{ "commands": "/Users/name/plugin/commands" }
// 反例：缺 ./
{ "hooks": "hooks/hooks.json" }
// 正例
{ "commands": "./custom-commands", "hooks": "./hooks/hooks.json" }
```

```json
// 反例：非三段版本
{ "version": "1.0" }
// 正例
{ "version": "1.0.0" }
```

装载期校验：JSON 合法、字段类型正确、name 格式、版本三段、路径 `./` 前缀、引用目标存在；不通过整包不装。手动校验用 `claude plugin validate <plugin-dir>`。

## 三个基准示例

最小可用（纯默认发现）：

```json
{
  "name": "hello-world"
}
```

分发推荐（元数据齐装）：

```json
{
  "name": "code-review-assistant",
  "version": "1.0.0",
  "description": "自动化代码审查：风格检查与分级反馈。管审查执行；审查方法论归各栈插件",
  "author": { "name": "Team Name" },
  "repository": "https://example.com/team/code-review-assistant",
  "license": "MIT",
  "keywords": ["code-review", "automation", "quality"]
}
```

全组件型（自定义路径 + 外置配置）：

```json
{
  "name": "enterprise-devops",
  "version": "2.3.1",
  "description": "DevOps 自动化：构建、部署、巡检",
  "author": { "name": "DevOps Team", "url": "https://example.com/devops" },
  "license": "Apache-2.0",
  "keywords": ["devops", "ci-cd", "docker", "kubernetes"],
  "commands": ["./commands", "./admin-commands"],
  "agents": "./specialized-agents",
  "hooks": "./config/hooks.json"
}
```
