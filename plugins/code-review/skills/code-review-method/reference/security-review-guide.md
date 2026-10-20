# 安全审查

OWASP 导向的安全信号与最小反例。**分级口径统一用 SKILL.md 第八节**（critical / important / suggestion）：可直接利用的漏洞 → critical（block）；防御纵深、加固类 → important；最佳实践 → suggestion。

## 认证与授权

- [ ] 密码哈希用 bcrypt / argon2（❌ 见下方密码学节）
- [ ] **每个新端点都过授权检查**——新加的接口最容易漏
- [ ] 最小权限；无权限提升路径（普通角色能摸到管理操作）
- [ ] **IDOR**（水平越权）：改一下 id 参数能看别人的资源吗——最常漏的一类
- [ ] 会话 token 密码学随机、有超时；敏感操作要求 MFA
- [ ] 登录失败锁定 / 防爆破

### JWT

```typescript
// ❌ 弱密钥签名 + 未验证就解码
jwt.sign(payload, 'weak-secret');
const decoded = jwt.decode(token);  // 不验证签名，等于没认证

// ✅ 强密钥/非对称 + 显式算法与 claims 校验
jwt.sign(payload, process.env.JWT_SECRET, {
  algorithm: 'RS256',
  expiresIn: '15m',
  issuer: 'your-app',
  audience: 'your-api'
});
const decoded = jwt.verify(token, publicKey, {
  algorithms: ['RS256'],
  issuer: 'your-app',
  audience: 'your-api'
});
```

- [ ] `alg` 未固定（允许 `none` 或算法混淆攻击）
- [ ] token 长期有效、无过期 / 无刷新机制

## 注入

### SQL 注入

```python
# ❌ 拼接
query = f"SELECT * FROM users WHERE id = {user_id}"

# ✅ 参数化
cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))

# ✅ ORM 正确转义
User.objects.filter(id=user_id)
```

### XSS

```typescript
// ❌ 原始输入进 innerHTML
element.innerHTML = userInput;

// ✅ 纯文本用 textContent；富文本过 DOMPurify
element.textContent = userInput;
element.innerHTML = DOMPurify.sanitize(userInput);

// React 默认转义，但注意：
return <div>{userInput}</div>;                                  // 安全
return <div dangerouslySetInnerHTML={{__html: userInput}} />;   // 危险
```

### 命令注入

```python
# ❌ 字符串拼命令
os.system(f"convert {filename} output.png")

# ✅ 列表参数 + 校验
subprocess.run(['convert', filename, 'output.png'], check=True)
safe_filename = shlex.quote(filename)
```

### 路径穿越

```typescript
// ❌ 直接拼用户输入的文件名
const filePath = `./uploads/${req.params.filename}`;

// ✅ basename 净化 + 双侧绝对路径前缀校验
const safeName = path.basename(req.params.filename);
const uploadsDir = path.resolve('./uploads');
const filePath = path.resolve(uploadsDir, safeName);
if (!filePath.startsWith(uploadsDir + path.sep)) {
  throw new Error('Invalid path');
}
```

## 数据保护

- [ ] 源码 / 配置文件里没有明文密钥
- [ ] 敏感数据静态加密、传输 HTTPS、PII 按合规处理
- [ ] 日志不打敏感字段（密码、token、PII）

```yaml
# ❌ 配置里写死密钥
database:
  password: "super-secret-password"

# ✅ 引用环境变量
database:
  password: ${DATABASE_PASSWORD}
```

```typescript
// ❌ 错误响应泄内部细节
catch (error) {
  return res.status(500).json({ error: error.stack, query: sqlQuery });
}

// ✅ 内部日志留细节，对外只给泛化信息
catch (error) {
  logger.error('Database error', { error, userId });
  return res.status(500).json({ error: 'An unexpected error occurred' });
}
```

```typescript
// ❌ 日志带密码
logger.info(`User login: ${email}, password: ${password}`);

// ✅ 只记非敏感字段
logger.info('User login attempt', { email, success: true });
```

## API 面

- [ ] 公共端点有限流，认证端点更严（防爆破）
- [ ] 列表端点有每用户 / 每 IP 维度限制

```typescript
// ❌ 全开 CORS
app.use(cors({ origin: '*' }));

// ✅ 白名单 + 显式方法
app.use(cors({
  origin: ['https://your-app.com'],
  methods: ['GET', 'POST'],
  credentials: true
}));
```

- [ ] 安全响应头：CSP、HSTS、`X-Frame-Options: DENY`、`X-Content-Type-Options: nosniff`

## 密码学

- [ ] 不自造密码学；密钥有管理与轮换机制

```typescript
// ❌ 弱随机生成 token
const token = Math.random().toString(36);

// ✅ CSPRNG
const token = crypto.randomBytes(32).toString('hex');

// ❌ MD5/SHA1 哈希密码
const hash = crypto.createHash('md5').update(password).digest('hex');

// ✅ bcrypt（带成本因子）
const hash = await bcrypt.hash(password, 12);
```

## 依赖

- [ ] 新引入依赖来自可信源、无已知漏洞（`npm audit` / `pip-audit` / `cargo audit`）
- [ ] 锁文件入库（package-lock.json、Cargo.lock）
- [ ] 升级跳 major 先查 changelog / breaking（联动 SKILL.md 架构兼容维度的「依赖 major 跳级」信号）

## 日志与审计

- [ ] 认证事件、权限变更落审计日志
- [ ] 日志注入：用户输入含换行/控制字符能伪造日志行——入库前转义
