# security

后端安全编码插件：方法论 skill（按攻击面组织的防御清单）+ 执行 agent。素材源自 CodeBuddy 官方外部市场 `backend-api-security` 的 backend-security-coder agent 改造——能力清单展开为可对照执行的攻击面防御清单与判例。

## 组件

- `skills/secure-coding-method/`（`user-invocable: false`，写敏感代码时 Claude 自动加载）
  - **SKILL.md**：核心纪律（不信任输入/默认拒绝/最小权限/不泄漏/纵深防御）+ 攻击面索引 + CSRF 五路防御 + 验证清单
  - `references/attack-surface-checklist.md`：注入（参数化唯一解）/ 输出编码 / SSRF allowlist / 文件上传穿越 / 安全头与 Cookie 三属性 / CSRF / 错误与日志防泄漏——每节 Good/Bad 判例
  - `references/auth-patterns.md`：密码哈希（bcrypt/Argon2）/ JWT（算法白名单、短寿命刷新）/ OAuth PKCE / 会话管理 / 授权与 IDOR / 限流
- `agents/backend-security-coder.md`：写安全代码的执行 agent（`@security:backend-security-coder` 独立可调），敏感能力实现、漏洞修复、安全加固改造

## 分工边界

- 写安全代码 / 修漏洞 → 本插件（agent 执行）
- 成体系安全审计 / 渗透规划 → code-review / security-review 流程（发现的问题可交回本 agent 修）
- 基础设施安全（网络/容器/密钥服务）→ agile-dev:devops-engineer
