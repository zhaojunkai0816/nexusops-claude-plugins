# 质量反模式（语言无关）

横切质量反模式，每节 = 信号 + 最小反例 / 正例 + 审查要点。适合任何语言的 diff 审查。

## 代码复用审查

接受新代码前，先搜代码库里已有的工具函数。

```javascript
// ❌ 手写 debounce——项目已有 lodash 或 utils/debounce.ts
function debounce(fn, ms) {
  let timer;
  return (...args) => {
    clearTimeout(timer);
    timer = setTimeout(() => fn(...args), ms);
  };
}

// ✅ 用已有的
import { debounce } from "@/utils/debounce";
```

**审查要点**：新增函数与已有 utility 重名或功能重叠？inline 逻辑能否换成既有模块调用？查过 `shared/utils` 和相邻文件了吗？

## 参数膨胀

```python
# ❌ 每次新需求加一个参数
def create_user(name, email, role, team, active, avatar_url, timezone):
    ...

# ✅ 配置对象 / dataclass，可选参数带默认值
@dataclass
class CreateUserParams:
    name: str
    email: str
    role: Role = Role.MEMBER
    team: str | None = None
    timezone: str = "UTC"

def create_user(params: CreateUserParams) -> User:
    ...
```

**审查要点**：参数 ≥4 个 → options object / dataclass；布尔标志参数 → 考虑 enum 或 strategy；`enable_x` / `disable_y` 互斥参数对 → 合并。

## 抽象泄漏

```python
# ❌ 返回内部 ORM 对象——调用者被迫了解 SQLAlchemy
def get_users():
    return session.query(User).filter(User.active == True).all()

# ✅ 返回 domain 对象，隐藏持久化层
def get_active_users() -> list[UserDTO]:
    rows = user_repo.find_active()
    return [UserDTO.from_row(r) for r in rows]
```

**审查要点**：返回类型泄露底层实现（ORM、HTTP client、文件格式）？组件 / 函数直接依赖外部系统的数据结构（`apiResponse.data.results[0]` 直传组件）？破坏了已有抽象边界？

## 字符串类型化

```typescript
// ❌ 裸字符串事件名——拼写错误不报错
emitter.emit("userCreated", data);
emitter.on("usercreated", handler); // bug: typo，静默失效

// ✅ 常量对象
const Events = {
  USER_CREATED: "userCreated",
  USER_SUSPENDED: "userSuspended",
} as const;
emitter.emit(Events.USER_CREATED, data);
```

**审查要点**：字符串代替了已有 enum / union type？事件名、action type、status 值散落多个文件？字符串比较的大小写敏感约定验证过吗？

## 嵌套条件表达式

```python
# ❌ if/else 嵌套 3+ 层
def process(order):
    if order is not None:
        if order.items:
            for item in order.items:
                if item.price > 0:
                    ...

# ✅ guard clause 提前返回，主路径不缩进
def process(order):
    if not order or not order.items:
        return
    for item in order.items:
        if item.price <= 0:
            continue
        ...
```

**审查要点**：三元嵌套 ≥2 层？if/else 嵌套 ≥3 层？能换 lookup table、early return 或 `match` 吗？（多分支按键取值 → 查找表；卫语句 → 拍平主路径。）

## 复制粘贴变种

```typescript
// ❌ copy-paste 只改了 URL
async function deletePost(id: string) {
  await fetch(`/api/posts/${id}`, { method: "DELETE" });
  router.push("/posts");
}
async function deleteComment(id: string) {
  await fetch(`/api/comments/${id}`, { method: "DELETE" });
  router.push("/comments");
}

// ✅ 参数化
async function deleteResource(resource: string, id: string) {
  await fetch(`/api/${resource}/${id}`, { method: "DELETE" });
  router.push(`/${resource}`);
}
```

**审查要点**：≥2 段代码只差变量名 / URL / 字符串？能提取参数化的共享函数吗？（注意对照 SKILL.md 第七节「按类报」——变种逐个点名不如报类。）

## 空操作更新

```python
# ❌ 每次 loop 都写 DB——即使值没变
for item in items:
    item.status = compute_status(item)
    session.commit()

# ✅ 变了才写
for item in items:
    new_status = compute_status(item)
    if item.status != new_status:
        item.status = new_status
        session.commit()
```

**审查要点**：polling / interval / event handler 无条件更新状态？DB 写入前检查实际变化了吗？触发下游（webhook、通知、审计）的地方，值没变也触发了吗？

## TOCTOU 竞争条件

Time-of-check 到 time-of-use 之间状态会变——check 和 act 之间不是原子的。

```python
# ❌ 检查余额 → 扣款两步不原子，并发下余额可以透支
if account.balance >= amount:
    account.balance -= amount

# ✅ 原子操作或锁内完成
with account.lock:
    if account.balance < amount:
        raise InsufficientFundsError()
    account.balance -= amount
```

```typescript
// ❌ async 里 check-then-act，await 间隙文件可能已被创建
if (!fileExists(path)) {
  await writeFile(path, content);
}

// ✅ 直接原子操作 + catch
try {
  await writeFile(path, content, { flag: "wx" });
} catch (e) {
  if (e.code === 'EEXIST') { /* handle */ }
  else throw e;
}
```

**审查要点**：`if exists → operate` 能换成 `try operate → catch` 吗？多步状态变更在事务 / 锁内吗？async 里 check 和 act 之间隔着 `await` 吗？

## 过度宽泛操作

```typescript
// ❌ 加载所有 orders 再在应用层过滤
const allItems = await db.query("SELECT * FROM orders");
const pending = allItems.filter(o => o.status === "pending");

// ✅ 过滤下推到数据库
const pending = await db.query(
  "SELECT * FROM orders WHERE status = ?", ["pending"]
);
```

**审查要点**：读了整个集合 / 文件只用一小部分？过滤能推到存储层吗？API 支持 pagination / limit 却没用？（读整个文件取第一行、`User.objects.all()` 再 Python 里找一条，同款。）

## 冗余状态

```python
# ❌ 存了可推导的字段——源数据变了它就过时
class Order:
    total: float
    item_count: int
    items: list[Item]

# ✅ 推导或 property
class Order:
    items: list[Item]

    @property
    def total(self) -> float:
        return sum(item.price for item in self.items)

    @property
    def item_count(self) -> int:
        return len(self.items)
```

**审查要点**：字段能从其他字段推导？缓存值有失效机制吗？多存一份 = 多一个不一致的机会——UI 同时存 `fullName` 和 `firstName + lastName` 同理。
