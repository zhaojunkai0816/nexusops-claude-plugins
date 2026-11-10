# 本地应用验证（服务器编排 + 侦察-行动）

> playwright-ui-autotest SKILL.md 的联调场景 reference：要**起本地服务看真实页面/跑自动化**时用——多服务器生命周期、侦察-行动模式、networkidle 陷阱。素材源自 Apache-2.0 webapp-testing skill 蒸馏。

## 一、服务器生命周期（scripts/with_server.py）

本插件自带编排脚本（`<插件根>/scripts/with_server.py`；**插件根解析**：本 reference 位于 `<插件根>/skills/playwright-ui-autotest/references/`，插件根即其**上三级目录**，Bash 里 `PLUGIN_ROOT="$(cd "$(dirname "<本文件绝对路径>")/../../.." && pwd)"`）：起一个或多个服务 → 等端口就绪 → 跑你的命令 → 结束后统一清理。**先 `--help` 再用**（脚本当黑盒调，不读源码——防上下文污染）。

```bash
# 单服务：前端 dev server（Windows 无 python3 常名时用 python/py）
python3 "$PLUGIN_ROOT/scripts/with_server.py" --server "npm run dev" --port 5173 -- python3 verify.py

# 前后端双服务（后端 3000 + 前端 5173）
python3 "$PLUGIN_ROOT/scripts/with_server.py" \
  --server "mvn spring-boot:run" --port 8080 \
  --server "pnpm dev" --port 5173 \
  -- python3 verify.py
```

要点：

- `--server`/`--port` 成对可重复，顺序对应；每服务默认 30s 就绪超时（`--timeout` 调）。
- 验证脚本里**只写 Playwright 逻辑**——服务器启停由编排脚本管，脚本结束时自动 terminate。
- 服务起不来（端口等待超时）先排查命令本身：单独跑 `--server` 的命令看报错，再回到编排。

## 二、侦察-行动模式（reconnaissance-then-action）

对不熟悉的页面，先侦察后操作，不盲写选器：

```
1. 打开页面 + 等就绪（见三）
2. 侦察：整页截图 + page.content() / locator('button').all() 列交互元素
3. 从侦察结果定选器（对照 SKILL 选器优先级）
4. 用确定的选器执行动作
```

> 先截图看一眼再动手——盲写的选器十有八九对不上真实 DOM（组件库包装、异步渲染都会改变结构）。

## 三、networkidle 陷阱（动态应用必守）

动态应用（React/Vue SPA）JS 渲染是异步的——**没等 networkidle 就查 DOM，查到的是空壳**：

```python
page.goto('http://localhost:5173')
page.wait_for_load_state('networkidle')   # 先等 JS 执行完
# 之后才能截图 / 查 DOM / 定选器
```

静态 HTML（file:// 直开）不需要 networkidle，直接读文件定选器即可。

> networkidle 一直不达（长连接/轮询页面）：改用 `wait_for_selector` 等关键元素出现，或 `wait_for_load_state('domcontentloaded')` + 元素级等待。

## 四、验证脚本骨架

```python
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)   # 自动化用 headless；人要看的验证用 headless=False
    page = browser.new_page()
    page.goto('http://localhost:5173')            # 服务已由 with_server.py 起好
    page.wait_for_load_state('networkidle')
    page.screenshot(path='inspect.png', full_page=True)   # 侦察（相对 cwd，避免 /tmp 在 Windows 下不可用）
    # ... 按 SKILL 选器/断言方法论执行验证
    browser.close()
```

## 五、何时用哪条路（决策树）

```
验证目标页面是静态 HTML？
├─ 是 → 读 HTML 文件定选器，file:// 直开跑 Playwright
└─ 否（动态应用）→ 服务已在跑？
    ├─ 否 → with_server.py 起服务（前端 dev / 前后端双起）
    └─ 是 → 直接侦察-行动
```
