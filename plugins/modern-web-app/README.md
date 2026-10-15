# modern-web-app

Vite + React + TypeScript + Tailwind CSS + shadcn/ui 脚手架 skill——新 web 项目/落地页一条命令初始化全配置模板，不用手搭。

## 安装

marketplace 启用即可（见根 README）。依赖 Node 20+（脚本自动检测并 pin Vite 版本，npm 需在 PATH）。

## 用法

在目标工作目录执行（默认产出到 `./app`，第二个参数可指定输出目录）：

```bash
bash "${CLAUDE_PLUGIN_ROOT}/skills/modern-web-app/scripts/init-webapp.sh" "My Website" [output-dir]
cd ./app && npm install && npm run dev
```

模板内容：React+TS（Vite）/ Tailwind 3.4.19 带 shadcn 主题 / 40+ shadcn 组件预装 / Radix UI 全依赖 / 路径别名 `@/` / 带 package-lock 可复现。详见 [skills/modern-web-app/SKILL.md](skills/modern-web-app/SKILL.md)。

## 推荐提示词

```
帮我新建一个 shadcn 栈的 React 项目，标题叫「运营后台」，建完把 dev server 跑起来给我看看首页
```

```
用 modern-web-app 脚手架初始化项目到 ./landing，然后按 ui-ux-pro-max 生成的设计系统改首页配色和字体
```

## 来源与同步

- 复制自 CodeBuddy cb_teams marketplace 的 modern-webapp 插件（modern-web-app skill），已适配：SKILL.md frontmatter 补触发描述与 allowed-tools、脚本调用改 `${CLAUDE_PLUGIN_ROOT}` 绝对路径（原 `scripts/init-webapp.sh` 相对路径在插件缓存目录下不可靠）。脚本与模板内容未改动。
- 上游无公开 git 仓库，**不参与 `scripts/upstream.py` 同步**（无 upstream.json）；如需更新，人工比对 cb_teams 新版后复制 + 重放上述适配。
- 上游插件整体标 Proprietary；模板内 shadcn/ui 组件体系为 MIT。仅作团队内部使用收录，勿对外二次分发。

## 与其他插件分工

| 职责 | 归属 |
| --- | --- |
| shadcn 栈新项目脚手架 | 本插件 |
| React 编码方法论与 lint 红线 | react 插件 |
| 设计系统/配色/字体知识查询 | ui-ux-pro-max 插件（其 ui-styling skill 同为 shadcn+Tailwind） |
| antd 栈项目的组件知识 | antd 插件 |
| 写 UI 测试 / 实测引导 | playwright / webapp-testing 插件 |
