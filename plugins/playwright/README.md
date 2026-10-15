# playwright 插件

Playwright UI 自动化方法论 skill（纯方法论，无 agent）。

| Skill | 用途 |
| --- | --- |
| `ui-test-method` | 选器优先级（role>label>test-id>css）/ web-first 断言（禁 fixed sleep）/ 自动等待 / 用例隔离 / 稳定性与 flaky 排查 / 失败分类 / strict mode / 本地应用验证（`scripts/with_server.py` 多服务器编排 + 侦察-行动 + networkidle 陷阱） |

## 说明

- **方法论类 skill**：`user-invocable: false`（藏 `/` 菜单），Claude 写 UI 测试场景自动加载。
- **自包含**：不绑 UI 库/样式/构建框架，项目特化（组件库选器偏好、test-id 命名约定）由 agent 运行时 Grep 项目现状。
- **with_server.py**：插件自带本地前后端编排脚本（起服务 → 等端口就绪 → 跑命令 → 统一清理）。插件根 = 本 README 所在目录，脚本在 `scripts/with_server.py`；skill 内有路径解析说明。
- **分工**：本插件管**写测试代码**；「帮我测一下这个页面」的跑起来交互实测归 webapp-testing 插件。

## 推荐提示词

```
帮我给登录页写 Playwright 测试，要覆盖登录成功、密码错误、必填校验三种情况
```

```
这个 flaky 的用例帮我排查一下，本地跑十次有三次超时
```

```
用 with_server.py 把前后端都起起来，帮我写一个下单流程的 E2E 用例
```

## 安装

```text
/plugin install playwright@nexusops-plugins
```
