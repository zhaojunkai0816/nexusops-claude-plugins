# webapp-testing

Web 应用交互实测引导——用户说「帮我测一下这个网页/应用」时，把应用跑起来、用浏览器实际操作、出如实报告。**不写测试代码**（那是 autotest 插件的事）。

## 安装

marketplace 启用即可（见根 README）。浏览器实测依赖 `playwright-cli` 插件（agent 运行时按需加载其 skill）；纯 API 实测只用 curl。

## 结构

- [skills/webapp-testing/SKILL.md](skills/webapp-testing/SKILL.md) —— 六步流程骨架 + Smart Context Awareness（先扫上下文跳过已知信息，确认类问题一轮问完）
- [references/app-lifecycle.md](skills/webapp-testing/references/app-lifecycle.md) —— 启动/进程管理：阻塞判定、端口占用检查、后台启动记 PID、就绪轮询、只清自己的进程、纯 API 分流
- [references/login-strategies.md](skills/webapp-testing/references/login-strategies.md) —— 登录三策略：有头手动登录（验证码/SSO 都能过）/ cookie·token 注入 / API 登录；Linux 无桌面降级；凭据不落盘硬约束

## 推荐提示词

```
帮我测试一下这个 Web 应用
```

```
我的项目 npm run dev 起在 3000 端口，帮我测一下首页和表单提交
```

```
帮我测这个后台管理系统，需要登录，账号密码我来输
```

```
帮我完整测一下这个电商网站：首页浏览 → 搜索商品 → 加购物车
```

```
帮我测一下这个后端 API 服务，重点看用户相关接口
```

## 设计来源

流程骨架借鉴 CodeBuddy cb_teams marketplace 的 webapp-testing 插件（六步引导、Smart Context Awareness、登录降级策略，MIT），自研落地为本仓库 skill 形态：浏览器操作调度我们的 playwright-cli 插件、进程管理与 playwright 的 with_server.py 分工（交互实测手动管、写测试代码脚本包）、补凭据不落盘与如实报告纪律。

## 与其他插件分工

| 职责 | 归属 |
| --- | --- |
| 跑起来交互实测、出报告 | 本插件 |
| 写 Playwright 测试代码（选器/断言/隔离/flaky） | autotest 插件（playwright-ui-autotest） |
| agent 操作浏览器的 CLI 能力 | playwright-cli 插件 |
| pytest 接口自动化用例设计 | autotest 插件 |
| 不跑应用的代码审查 | code-review 插件 |
