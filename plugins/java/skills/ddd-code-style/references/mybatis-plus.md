---
name: mybatis-plus
description: MyBatis-Plus 在 DDD infra 层的标准落地：repo 四件套（po/mapper/service(IService+Impl)/repository(RepositoryImpl)），RepositoryImpl 注入 IService 用高阶方法查库不直接用 Mapper、Po↔Entity 转换、LambdaQueryWrapper 要点。
---

# MyBatis-Plus 在 DDD infra 层落地

> ddd-code-style skill 的 infra 层实现细节 reference：MyBatis-Plus 持久化在 infra 层怎么组织——repo 四件套 + RepositoryImpl 用 IService 查库。
> 关联：DDD 四层职责边界见 [ddd-code-style 主文](../SKILL.md)（本 reference 是其 infra 层的展开）；枚举 code 边界转换见 java-coding-style 的 references/enum-convention；MapStruct ordinal 陷阱见 `java:mapstruct` skill。

## 一、repo 四件套结构

infra 层每个聚合一个 `repo/` 包，含四件套：

```
<aggregate>/repo/
├── po/XxxPo.java                 持久化对象（@TableName 对应表）
├── mapper/XxxMapper.java         extends BaseMapper<XxxPo>
├── service/
│   ├── XxxService.java           extends IService<XxxPo>（MyBatis-Plus 高阶 CRUD 接口）
│   └── impl/XxxServiceImpl.java  extends ServiceImpl<XxxMapper, XxxPo>
└── repository/XxxRepositoryImpl.java  @Repository，注入 XxxService 查库，对外暴露领域 Entity
```

> **验收看继承链与注入面，不看文件存在**：四个文件都在、但 `XxxMapper` 不继承 `BaseMapper` / `XxxService` 不继承 `IService` / `XxxServiceImpl` 不继承 `ServiceImpl` / RepositoryImpl 注入的是 Mapper——都算**四件套缺失**（空心四件套）。生成后逐个 grep `extends` 与构造器注入类型确认。

> Repository 接口（`XxxRepository`）定义在 domain 层（依赖倒置：domain 定义"要什么数据"，infra 实现"怎么拿"），RepositoryImpl 在 infra 实现它——因此 Maven 多模块下是 **infra 模块依赖 domain 模块**（不是 domain 依赖 infra，那会和 implements 成环编译不过）；两个方向的正误对照见 [`module-dependency.md`](module-dependency.md)。

## 二、核心原则：RepositoryImpl 用 IService 查库，不直接用 Mapper

**RepositoryImpl 注入 `XxxService`（IService），用 service 的高阶方法查库——不是直接注入 `XxxMapper`。**

### IService 在 BaseMapper 之上封装了什么

| 方法 | 用途 | 比 baseMapper 省在哪 |
| --- | --- | --- |
| `save(po)` / `saveBatch(list)` | 单条 / 批量插入 | baseMapper 只有 insert，批量要手写循环 |
| `updateById(po)` | 按 id 更新 | 同 baseMapper |
| `getById(id)` | 按 id 查 | 同 selectById |
| `list(wrapper)` | 条件查列表 | 语义清晰 |
| `getOne(wrapper)` | 条件查单条 | baseMapper 要 selectList 取首个 |
| `exists(wrapper)` | 存在性检查 | baseMapper 要 count>0 或 selectList 非空判断 |
| `count(wrapper)` | 计数 | baseMapper selectCount |
| `removeByIds(list)` | 批量删除 | baseMapper deleteBatchIds |
| `lambdaQuery()` / `lambdaUpdate()` | 链式查询 / 更新 | baseMapper 要手写 wrapper |

### 范例

**Service 接口 + 实现**（薄，几乎空体——只为了让 RepositoryImpl 用上 IService）：

```java
public interface XxxService extends IService<XxxPo> {
}

@Service
public class XxxServiceImpl extends ServiceImpl<XxxMapper, XxxPo> implements XxxService {
}
```

> import 版本差异：MP 3.5.17 起（含 3.5.18）为 `com.baomidou.mybatisplus.spring.service.IService` / `com.baomidou.mybatisplus.spring.service.impl.ServiceImpl`；3.5.16 及更早为 `com.baomidou.mybatisplus.extension.service` 下同名类。升级后旧 import 无兼容类，编译失败，须同步改。

**RepositoryImpl（注入 IService，不是 Mapper）**：

```java
@Repository
@RequiredArgsConstructor
public class XxxRepositoryImpl implements XxxRepository {

    private final XxxService xxxService;           // 注入 IService，不是 XxxMapper
    private final XxxPoEntityConverter converter;  // Po ↔ Entity 转换

    @Override
    public XxxEntity save(XxxEntity entity) {
        XxxPo po = converter.entity2Po(entity);
        xxxService.save(po);                        // IService.save
        return converter.po2Entity(xxxService.getById(po.getId()));
    }

    @Override
    public boolean existsByName(String name, Long scopeId) {
        return xxxService.exists(                   // IService.exists（baseMapper 要 count 判断）
                Wrappers.<XxxPo>lambdaQuery()
                        .eq(XxxPo::getName, name)
                        .eq(XxxPo::getScopeId, scopeId));
    }

    @Override
    public List<XxxEntity> list(String keyword) {
        return xxxService.list(                     // IService.list + lambdaQuery 链式
                        Wrappers.<XxxPo>lambdaQuery()
                                .like(StringUtils.isNotBlank(keyword), XxxPo::getName, keyword)
                                .orderByAsc(XxxPo::getSortOrder))
                .stream().map(converter::po2Entity).collect(Collectors.toList());
    }

    @Override
    public void delete(List<Long> idList) {
        if (CollectionUtils.isEmpty(idList)) {
            throw new BizException("删除失败，参数ID列表不能为空");
        }
        xxxService.removeByIds(idList);             // IService.removeByIds 批量删
    }
}
```

## 三、为什么用 IService 不直接用 Mapper

- **少写模板**：`saveBatch` / `exists` / `count` / `getOne` / `lambdaQuery` 链式，baseMapper 要手组装。
- **全项目一致**：所有 RepositoryImpl 都走 IService，查库风格统一，不用每个 Repository 自己挑 baseMapper 还是 wrapper。
- **批量 / 链式友好**：IService 的 `lambdaQuery().eq().like().list()` 链式，比手写 `new LambdaQueryWrapper<>()` + `selectList` 简洁。
- **不浪费 ServiceImpl 封装**：直接用 baseMapper 等于丢掉 MyBatis-Plus 在 Mapper 之上封装的那一层能力。

> 判定口诀：**RepositoryImpl 持有的是 IService，不是 Mapper。** Mapper 只被 ServiceImpl 持有（`ServiceImpl<XxxMapper, XxxPo>`），对 RepositoryImpl 不可见。

## 四、Po ↔ Entity 转换（Po 不外泄）

- Po（持久化对象，对应表）与 domain Entity 分离——RepositoryImpl 经 Converter（`XxxPoEntityConverter`）转换，对外暴露 Entity。
- 后缀统一 `Po`（`TaskPo`/`TestPlanPo`），不写 `PO`（家族约定，全仓一致）。
- **禁** Po 漏到 domain / biz / web 层（Po 是 infra 实现细节，不外泄；见 ddd-code-style 主文 infra 职责）。
- **Converter 默认 MapStruct**（`@Mapper(componentModel = "spring")`，特殊加工写 default 方法）——不因「字段少」「有 JSON 解析」退回 `@Component` + 手写 setter。手写 Converter 仅在 MapStruct 无法表达时例外，且必须在类 Javadoc 写明原因。枚举字段走 code 边界转换（见 java-coding-style 的 references/enum-convention，MapStruct `enum→Integer` ordinal 陷阱见 `java:mapstruct` skill）。

## 五、LambdaQueryWrapper 要点

- **条件式传参**：`.eq(condition, field, val)`——condition 为 false 时自动跳过，避免手写 if。如 `.like(StringUtils.isNotBlank(kw), XxxPo::getName, kw)`。
- **orderBy 与 count/exists 分离**：count/exists 复用同一 wrapper 时带 orderBy，会在 PostgreSQL 报「column must appear in GROUP BY」。需要排序的调用方自行追加 orderBy，公共的 `buildQueryWrapper` 只拼 WHERE。
- **select 优化**：exists/count 只查 id 列（`.select(XxxPo::getId)`），少传数据。
- **链式优先**：IService 的 `lambdaQuery()` / `Wrappers.<XxxPo>lambdaQuery()` 比手写 `new LambdaQueryWrapper<>()` 简洁。

## 六、反模式

- ❌ RepositoryImpl 直接注入 `XxxMapper`，用 `baseMapper.insert/selectList` → ✅ 注入 IService 用 `save/list`。
- ❌ 不建 IService（觉得"省一层"）或建半套（只建 service 接口没建 impl / 没建 mapper）让 RepositoryImpl 持 Mapper → ✅ po / mapper / service(IService)+impl / repository **一次建齐**（省的是模板代码，不是这一层）。
- ❌ **空心四件套**：四个文件都在，但 Mapper 不继承 `BaseMapper`、Service 不继承 `IService`、ServiceImpl 不继承 `ServiceImpl`——目录形状骗过 review，MP 高阶能力一个没有 → ✅ 继承链齐 + RepositoryImpl 注入 IService。
- ❌ Converter 用 `@Component` + 手写 setter（以「字段少 / 有特殊加工」为由）→ ✅ MapStruct `@Mapper`，加工写 default 方法；确实无法表达才手写并在 Javadoc 写明原因。
- ❌ RepositoryImpl 手写 SQL 字符串 / 拼 JDBC → ✅ 走 wrapper 或 IService 链式。
- ❌ Po 漏到 domain 层（domain import Po）→ ✅ Po 只在 infra，经 Converter 转 Entity。
- ❌ RepositoryImpl 里写业务规则（if 业务判断）→ ✅ 业务规则回 domain，infra 纯持久化（见 ddd-code-style 反模式）。
- ❌ 一个 RepositoryImpl 操作多个聚合的 Po → ✅ 一聚合一 repo 四件套。

## Checklist

- [ ] repo 四件套齐全且**继承链完整**：`XxxMapper extends BaseMapper<XxxPo>`、`XxxService extends IService<XxxPo>`、`XxxServiceImpl extends ServiceImpl<XxxMapper, XxxPo>`（文件存在但继承链缺失 = 空心四件套，不算过）。
- [ ] RepositoryImpl 注入 `XxxService`（IService），**未直接注入 Mapper**。
- [ ] 用 IService 高阶方法（save/list/exists/count/removeByIds/lambdaQuery），未退回 baseMapper。
- [ ] Po ↔ Entity 经 **MapStruct** Converter（`@Mapper`），Po 未外泄到 domain/biz/web；手写 Converter 有 Javadoc 原因。
- [ ] LambdaQueryWrapper 条件式传参；orderBy 与 count/exists 分离；exists 只 select id。
