# 工具类选用约定（优先成熟实现，非必要不自造）

> java-coding-style skill 的编码细节 reference：工具类选用优先级 + 反向禁用——**正向设计 + 反向禁用合一**，自包含。
> 通用（去项目特化）：项目具体 util 名单不在本文件，agent 运行时 Grep 项目现状。
> 关联：命名/注释见 [java-code-style.md](java-code-style.md)；其他通用 Java 踩坑见 [java-pitfalls.md](java-pitfalls.md)。

## 工具类选用：优先成熟实现，非必要不自造

新增工具能力前，按优先级查现成的，找到就不自建：

**JDK → Spring → Apache Commons → 项目已有 util**

| 优先级 | 包 | 典型场景 |
| --- | --- | --- |
| 1 | JDK `java.util` / `java.time` / `java.util.stream` | 集合 / 时间 / 流操作 |
| 2 | Spring `org.springframework.util.*` | `CollectionUtils.isEmpty`、`StringUtils` 等 |
| 3 | Apache Commons（`commons-lang3` / `commons-collections4`） | `StringUtils`（更全）、集合工具 |
| 4 | 项目已有（base / util 包） | 项目聚合工具 |

### 为什么（正向）

- 社区库的边界 case、性能、线程安全经长期验证；自造易与社区库 1:1 重复，徒增维护面。
- 核心目的：**减少重复代码**、避免重复造轮子。

### 何时可自建

仅当是**项目特定业务模型 / 格式约定 / facade 聚合**才自建，例如：

- 业务格式约定（traceId 生成规则、标准日期格式常量）
- facade 聚合（封装第三方库如 EasyExcel / yauaa 的统一入口）
- 业务模型工具（项目特有的 JSONB / 扩展属性解析）

纯重复的（与社区库 1:1）迁移删除。

### 反向禁用

- ❌ 引入大而全的工具包（如 hutool）做字符串 / 集合判空——拉入 JWT / 加密 / HTTP 等无关能力，违背工具最小化
- ✅ 字符串判空 / trim 用 `org.apache.commons.lang3.StringUtils`（`isBlank` / `isNotBlank` / `trim`，null-safe）；集合判空用 `org.springframework.util.CollectionUtils.isEmpty`（零新增依赖——commons-lang3 只有数组版 `ArrayUtils`、无集合版）
- ❌ 跨服务 / 跨模块抄一份逐字相同的通用工具（签名一字不差的两份代码，维护面翻倍，公共包改了下游不跟）
- ✅ 通用工具先 Grep 公共包 / base 有无同名，有就用、别自建
- **为什么**：大而全工具包引入无关依赖；跨服务抄通用工具是重复造轮子，公共包演进时抄的版本不跟。

## Checklist

- [ ] 工具类按 JDK → Spring → Commons → 项目顺序查过，未引大而全工具包做基础判空。
- [ ] 跨服务 / 跨模块未抄同名通用工具（先 Grep 公共包 / base 有无同名，有就用）。
- [ ] 仅项目特定业务模型 / 格式约定 / facade 聚合才自建，纯重复的迁移删除。
