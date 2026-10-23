# security

安全编码插件：后端安全编码 + 前端反调试反爬防护，方法论 skill + 执行 agent。素材源自 CodeBuddy 官方外部市场 `backend-api-security` 的 backend-security-coder agent 改造——能力清单展开为可对照执行的攻击面防御清单与判例；frontend-anti-tamper 锚定 disable-devtool 类通用方案泛化（不针对任何具体站点）。

## 组件

- `skills/secure-coding-method/`（`user-invocable: false`，写敏感代码时 Claude 自动加载）
  - **SKILL.md**：核心纪律（不信任输入/默认拒绝/最小权限/不泄漏/纵深防御）+ 攻击面索引 + CSRF 五路防御 + 验证清单
  - `references/attack-surface-checklist.md`：注入（参数化唯一解）/ 输出编码 / SSRF allowlist / 文件上传穿越 / 安全头与 Cookie 三属性 / CSRF / 错误与日志防泄漏——每节 Good/Bad 判例
  - `references/auth-patterns.md`：密码哈希（bcrypt/Argon2）/ JWT（算法白名单、短寿命刷新）/ OAuth PKCE / 会话管理 / 授权与 IDOR / 限流
- `skills/frontend-anti-tamper/`（`user-invocable: false`，防爬/反调试任务时 Claude 自动加载）
  - **SKILL.md**：三条铁律（前端不是安全边界/误伤比漏防更贵/渐进惩罚）+ 该不该上的决策树（护什么→防谁→误伤代价）+ 探测器选型表 + P0-P2 分级清单 + 落地流程
  - `references/detectors.md`：8 种 DevTools 探测器（console 序列化劫持三变体/DefineId/窗口尺寸/无限 debugger/Performance/DebugLib）原理 + 实现 + 误报面 + 组合选型基线
  - `references/punishment-design.md`：惩罚渐进阶梯（L1 静默→L4 会话标记）+ 误伤控制（灰度/冷却/白名单/恢复路径）+ 后端联动
  - `references/defense-architecture.md`：六层反爬架构（前端只是第一层，动态 token/混淆/指纹/验证码/通信编码在后端）+ 攻击面认知 + 落地顺序
- `agents/backend-security-coder.md`：写安全代码的执行 agent（`@security:backend-security-coder` 独立可调），敏感能力实现、漏洞修复、安全加固改造

## 分工边界

- 写安全代码 / 修漏洞 → 本插件 secure-coding-method（agent 执行）
- 前端反调试 / 防爬 / 防代码扒取防护设计 → 本插件 frontend-anti-tamper（方法论，不含执行 agent）
- Web 漏洞类（XSS/CSRF/CSP/SSRF）→ secure-coding-method，不归 frontend-anti-tamper
- 成体系安全审计 / 渗透规划 → code-review / security-review 流程（发现的问题可交回本 agent 修）
- 爬虫开发 / 绕过第三方站点防护 → 不支持（前者非安全能力，后者越界）
- 基础设施安全（网络/容器/密钥服务）→ agile-dev:devops-engineer
