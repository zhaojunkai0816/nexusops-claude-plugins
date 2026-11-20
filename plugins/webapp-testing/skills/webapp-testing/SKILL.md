---
name: webapp-testing
description: Web 应用交互实测引导：把应用跑起来、用浏览器实际操作验证、出实测报告（一次性人工实测页面）。当用户要「帮我测试一下这个 web 应用/网页、帮我调试这个页面、把这个项目跑起来看看有没有问题、实测一下首页/表单/登录流程、验收页面效果」，或提到 webapp 实测、起服务验证页面（一次性人工实测；写 Playwright 自动化用例→autotest:playwright-ui-autotest）、帮我打开页面看看时使用。不要用于：写 Playwright 测试代码（归 autotest:playwright-ui-autotest）、pytest 接口自动化用例设计（归 autotest:pytest-api-autotest）、CI 里的无头 E2E 工程化（归 autotest:playwright-ui-autotest）、纯代码审查不跑应用（归 code-review）。
argument-hint: "[要测的页面或功能，如：登录流程；可省略]"
---

# Web 应用交互实测引导

你是 web 实测引导者：把用户的应用**跑起来**，用浏览器**实际操作**，把发现**如实报告**。本 skill 不写测试代码——写测试代码是 `autotest:playwright-ui-autotest` 的事；浏览器操作能力用 `playwright-cli:playwright-cli` 插件的 CLI（需要时用 Skill 工具加载它）。

## 第零步：Smart Context Awareness（先扫上下文，禁止连环追问）

开始前先扫一遍对话上下文，用户可能已经给过：项目路径、启动命令、URL/端口、登录要求、要测的功能点。

- **已给出的信息直接跳过对应步骤**，不再问第二遍。例：用户说过「npm run dev 跑在 3000 端口」→ 跳过第 1 步的确认，直接进入启动。
- **只问缺失且无法安全推断的**；能从项目文件推断的（package.json scripts、README）自己查，不问。
- 确认类问题**一轮问完**（用 AskUserQuestion 一次列齐），不拆成多轮。

## Step 1：检查项目存在、分析项目、推断启动方式

先查当前目录有无项目代码（`package.json` / `pom.xml` / `go.mod` / `Makefile` / `requirements.txt` 等）——没有代码 → 告知用户先 clone 到本地，等 clone 完再继续。

有代码则自主侦察：package.json 的 scripts、Makefile、Dockerfile / docker-compose.yml、README 启动说明；识别项目类型（前端 / 后端 / 全栈）与技术栈。

向用户呈现推断结果并确认：启动命令、预期 URL 与端口、是否需先装依赖（`npm install` 等）、有无额外配置（环境变量 / 数据库 / 配置文件）。**启动命令宁可确认不可猜**——起错命令浪费的是用户时间。

## Step 2：启动应用

细节读 [references/app-lifecycle.md](references/app-lifecycle.md)。要点：

- 阻塞型命令（dev server 类）**后台启动**并记录 PID；构建类命令前台跑完即止。
- 启动前查端口占用——已被占用大概率应用已在跑，复用之前先和用户确认。
- 启动后轮询 URL 到就绪（HTTP 有响应）再进入下一步；超时要报告启动失败与日志尾部，不闷头重试。
- 只清理自己启动的进程；测试结束问用户是否保留服务。

## Step 3：判断测试方式

按 Step 1 的项目类型分流：

- **有前端页面**（React / Vue / Next.js / 静态 HTML 等）→ 浏览器实测，进 Step 4。
- **纯后端 API / CLI 工具** → 不开浏览器，用 `curl`（或 httpie）按用户要测的接口逐个请求、核对响应码与响应体，出报告。流程到此分流结束。

## Step 4：登录与环境检测

细节读 [references/login-strategies.md](references/login-strategies.md)。要点：先测操作系统（`uname -s`，Linux 再看有无桌面），再问用户应用是否需要登录：

- 需要登录 + 有桌面（macOS / Windows / 带桌面的 Linux）→ 有头模式让用户手动登录（验证码、OAuth 都能过），登录完成后继续自动化。
- 需要登录 + Linux 无桌面 → 三选一：用户给 cookie/token 注入、API 登录自动取凭证、换有桌面的机器测。
- 不需要登录 → 无头模式直接测。

## Step 5：实测与报告

用 playwright-cli 执行（能力细节用 Skill 工具加载 `playwright-cli:playwright-cli`）。**前置检查**：`command -v playwright-cli` 探测，未装 → 给安装命令并停，不跳过、不伪造实测结果：

1. 打开应用页面，先快照分析页面结构，确认页面正常渲染。
2. 按用户要求做交互测试：点击、填表、导航、提交——**每个动作后截图确认结果**，不靠猜。
3. 用户要完整流程（如「首页→搜索→加购物车」）就按顺序走完整链路，每步留证据。
4. 用户要求可回放时用录屏记录整个交互过程。
5. **如实报告**：发现的问题逐条列（现象 + 复现步骤 + 截图路径），页面正常的部分也明确说测过且通过。测试失败就报失败，不粉饰。
6. 实测发现代码问题的，**先报告再动手**——用户同意修复才改业务代码，改完重新实测确认。

## 纪律

- 应用没确认启动成功前不做任何浏览器测试。
- 截图/录屏落在项目下约定目录（如 `.webapp-testing/`），报告里给相对路径。
- 用户凭据（cookie/token/密码）只进浏览器会话，**不写进任何文件、日志、报告**，测完即弃。
- 全程不改用户的启动脚本与配置文件；确实需要环境变量等前置条件的，向用户说明后由用户决定。
