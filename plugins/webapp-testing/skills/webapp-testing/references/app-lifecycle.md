# 应用生命周期管理（启动 / 就绪 / 清理）

交互实测场景的进程管理。与 autotest 插件的 `with_server.py`（写测试代码时包起服务的编排脚本）分工：**写测试代码用 with_server.py；交互实测手动管理**——实测要跨多轮对话保持服务存活，交给一次性包装脚本反而失控。

## 1. 判断命令是否阻塞

- **阻塞型**（长驻进程）：`npm run dev` / `npm start` / `python manage.py runserver` / `go run main.go` / `java -jar app.jar` / `mvn spring-boot:run` → 后台启动。
- **非阻塞型**（跑完即止）：`npm run build` / `mvn package` / 编译类 → 前台执行，等结果。

## 2. 启动前：查端口占用

```bash
lsof -i :<port>          # macOS / Linux 通用
ss -tlnp | grep <port>   # Linux 备选
netstat -ano | findstr :<port>   # Windows（Git Bash / cmd 均可）
```

端口已被占用 ≠ 报错走人：大概率应用**已经在跑**（上次没关、或用户自己起的）。先 `curl` 该端口确认是不是目标应用，是 → 直接复用；不是或不明确 → 报告用户冲突，让用户决定杀不杀，**不擅自杀别人的进程**。

## 3. 后台启动并记录进程

优先用 Bash 工具的 `run_in_background`；或手动：

```bash
(npm run dev > /tmp/webapp-testing-<port>.log 2>&1 & echo $!)
```

记录三样：**PID、完整启动命令、日志文件路径**。后续靠它们做存活检查与清理。

- 防重复启动：起之前若有自己上一轮记录的 PID 且 `kill -0 <PID>` 仍存活，先复用，不再起第二个。
- 全栈项目（前端 + 后端）逐个起、逐个等就绪，**全部就绪**再进浏览器。

## 4. 就绪轮询

```bash
for i in $(seq 1 30); do
  code=$(curl -s -o /dev/null -w "%{http_code}" --max-time 2 http://localhost:<port>) && break
  sleep 2
done; echo "HTTP $code"
```

- 2xx/3xx（甚至 401/404）都算「服务有响应」——404 只说明路由没配首页，服务本身活着。
- 超时（约 60s）无响应 → **报告启动失败**，附日志尾部（`tail -50 日志`），让用户判断（依赖没装？端口配错？数据库没起？），不闷头重试。
- dev server 首次冷启动常要 10-30s（Vite 依赖预构建等），轮询别设太短。

## 5. 依赖未装的处理

`npm install` / `pip install -r requirements.txt` 等装依赖属常规前置，缺 node_modules / venv 时直接装（前台跑，量大时告知用户预计耗时）。装完再走启动流程。

## 6. 结束清理

- 只清理**自己启动**的进程（对照第 3 步记录的 PID），`kill <PID>`；`kill -9` 只在 TERM 无效时用。
- 测试结束先问用户「服务还要留着吗」——用户可能接着手动看页面；要关才关。
- 会话结束前仍有自己起的进程 → 提醒用户并给出清理命令。

## 7. 纯 API 项目的实测

不开浏览器。按用户要测的接口逐个请求：

```bash
curl -s -w "\nHTTP %{http_code} %{time_total}s\n" http://localhost:<port>/api/users | head -50
```

- 先打健康检查端点（`/actuator/health`、`/healthz`、`/api/health`，Grep 项目路由确认）。
- 核对三样：状态码、响应体结构（字段/类型）、耗时；与用户预期或接口文档不符的逐条记录。
- 需要鉴权的接口按 login-strategies 的凭证方式带 token。
