# security

安全插件：安全方法论 skill + 授权渗透测试执行 agent。secure-coding-method 素材源自 CodeBuddy 官方外部市场 `backend-api-security` 的 backend-security-coder agent 改造——能力清单展开为可对照执行的攻击面防御清单与判例（落码执行角色归 agile-dev:security-developer）；frontend-anti-tamper 锚定 disable-devtool 类通用方案泛化（不针对任何具体站点）；pentest-method 为授权渗透测试方法论（仅限已书面授权目标）。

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
- `skills/pentest-method/`（`user-invocable: false`，渗透测试任务时 Claude 自动加载；**仅限已获书面授权的目标**）
  - **SKILL.md**：授权三要素门槛（授权/scope/ROE，P0 缺一停工）+ 六阶段流程索引 + 最小影响纪律 + 证据纪律 + 报告前验证清单
  - `references/recon-and-enumeration.md`：被动侦察（证书透明度/注册主体反查/dorking/泄漏扫描/指纹）与主动枚举（端口/子域/目录/JS 挖接口/OpenAPI）手法与工具基线
  - `references/web-vuln-testing.md`：七面验证清单（认证会话/注入/XSS/越权/SSRF/文件上传/配置）——每面探针手法、成立判据、误报排除、取证分寸；与 secure-coding-method 的 attack-surface-checklist 攻防对照
  - `references/report-template.md`：报告结构 + 漏洞条目模板 + 定级判据（critical→low）+ 复测纪律（只测原漏洞点+关联面）
- `agents/pentester.md`：授权渗透测试的执行 agent（`@security:pentester` 独立可调），渗透执行、上线前安全验收、修复后复验
- `hooks/`：**Git 门禁**（PreToolUse: Bash，Claude Code / ZCode 共用）——Node 适配器调 **`nexusops-rules` CLI**，按域分两次调用：①凭据 `commit [--push] --only sec-cred-*`（`git commit` 扫暂存区 + `-m` 消息、`git push` 扫待推送提交；G01–G12 确定性高危模式 + 占位符豁免 + 项目级 `commit.credentials.allow_paths` 文件豁免，豁免命中在 stderr 输出审计行）；②推送策略 `push --command "<git push …>"`（G20 受保护分支禁止直接推送，默认 `master`/`main`，项目级 `push.protected_branches` 覆盖）。命中 → `permissionDecision: deny` + 规则 ID 与文件:行。安装见根 [PREREQUISITES.md](../../PREREQUISITES.md)；CLI 缺失按 `SECURITY_GIT_GATE_FAILURE_MODE`（open 静默 / strict deny）。静态扫描只代表已扫范围证据——无命中不等于无泄露，已入库历史需另行轮换；受保护分支权威门仍是远端分支保护与合并请求。
- **SessionStart 健康探测**：会话启动探测 nexusops-rules CLI / Node 是否就绪——缺失时一次性提示「Git 门禁空转」（additionalContext，非阻塞），避免误以为提交/推送有检查。

## 分工边界

- 写安全代码 / 修漏洞 → 方法论在本插件 secure-coding-method（落码执行角色归 agile-dev:security-developer，必载本 skill）
- 前端反调试 / 防爬 / 防代码扒取防护设计 → 本插件 frontend-anti-tamper（方法论，不含执行 agent）
- 授权渗透测试 / 完整渗透验收 / 修复后完整复验 → 本插件 pentest-method（pentester agent 执行；授权+scope+ROE 齐备才开工）；例行安全核验/验收/回归归 agile-dev:security-tester（高频，自家项目）
- Web 漏洞类（XSS/CSRF/CSP/SSRF）→ secure-coding-method（防御视角）+ pentest-method（验证视角），不归 frontend-anti-tamper
- 成体系安全审计（非渗透形态）→ code-review / security-review 流程（发现的问题可交回 agile-dev:security-developer 修）
- 爬虫开发 / 绕过第三方站点防护 / 未授权目标测试 → 不支持（前两者非授权安全能力，后者越界）
- 基础设施安全（网络/容器/密钥服务）→ agile-dev:devops-engineer
