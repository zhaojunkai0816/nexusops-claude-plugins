# 分页：PageResult + PageUtil

> `java:mybatis` skill 的分页 reference：项目自建分页基础设施（PageResult/PageUtil）标准形态 + 分层分页流 + orderBy/count 分离。

## 一、PageResult（项目自建通用分页响应类）

返回上层的统一分页结构，五元组 + `pages` 自动计算：

```java
@Data
@AllArgsConstructor
@NoArgsConstructor
public class PageResult<T> implements Serializable {

    /** 当前页码 */
    private Long pageNum;
    /** 每页大小 */
    private Long pageSize;
    /** 总记录数 */
    private Long total;
    /** 总页数（构造时自动算） */
    private Long pages;
    /** 数据列表 */
    private List<T> records;

    /** 构造时自动算总页数 */
    public PageResult(Long pageNum, Long pageSize, Long total, List<T> records) {
        this.pageNum = pageNum;
        this.pageSize = pageSize;
        this.total = total;
        this.pages = calculatePages(total, pageSize);
        this.records = records;
    }

    /** 空分页兜底（pageNum=1/pageSize=10/total=0/空列表） */
    public static <T> PageResult<T> empty() {
        return new PageResult<>(1L, 10L, 0L, List.of());
    }

    public static <T> PageResult<T> build(Long pageNum, Long pageSize, Long total, List<T> records) {
        return new PageResult<>(pageNum, pageSize, total, records);
    }

    /** 映射数据列表（保留分页元信息） */
    public <R> PageResult<R> mapRecords(Function<List<T>, List<R>> mapper) {
        return PageResult.build(pageNum, pageSize, total, mapper.apply(records));
    }

    private static Long calculatePages(Long total, Long pageSize) {
        if (pageSize == 0) {
            return 0L;
        }
        return total % pageSize == 0 ? total / pageSize : total / pageSize + 1;
    }
}
```

- `pages` 由构造器自动算，不手填、不手算。
- `empty()` 用于无数据兜底。
- `mapRecords` / `build` 供转换用。

## 二、PageUtil（项目自建分页工具）

```java
public class PageUtil {
    private PageUtil() {}

    /** 参数归一化：null/<=0 → 1；pageSize 默认 10、上限 100 */
    public static <T> Page<T> createPage(Integer pageNum, Integer pageSize) {
        long current = (pageNum == null || pageNum < 1) ? 1 : pageNum;
        long size = (pageSize == null || pageSize < 1) ? 10 : Math.min(pageSize, 100);
        return new Page<>(current, size);
    }

    /** 可自定义默认页大小 / 上限版本 */
    public static <T> Page<T> createPage(Integer pageNum, Integer pageSize, int defaultPageSize, int maxPageSize) {
        long current = (pageNum == null || pageNum < 1) ? 1 : pageNum;
        long size = (pageSize == null || pageSize < 1) ? defaultPageSize : Math.min(pageSize, maxPageSize);
        return new Page<>(current, size);
    }

    /** IPage → PageResult 透传 */
    public static <T> PageResult<T> createPageResult(IPage<T> page) {
        return PageResult.build(page.getCurrent(), page.getSize(), page.getTotal(), page.getRecords());
    }

    /** IPage → PageResult 带数据转换（Po→Entity） */
    public static <T, R> PageResult<R> createPageResult(IPage<T> page, Function<T, R> mapper) {
        List<R> records = page.getRecords().stream().map(mapper).toList();
        return PageResult.build(page.getCurrent(), page.getSize(), page.getTotal(), records);
    }
}
```

- **参数归一化收口在 PageUtil**：Controller 传入的 pageNum/pageSize 一律经它兜底（null/非法→默认、超限→钳制），Repository 不再各自判断。
- **带 mapper 版**直接完成 `Page<Po> → PageResult<Entity>`，Repository 一行搞定。

## 三、分层分页流

```
web   Controller：读 pageNum/pageSize（Integer 入参）→ QueryDto
biz   BizService：可追加过滤条件（如组织范围）→ domain
infra RepositoryImpl：
      Page<XxxPo> page = PageUtil.createPage(query.getPageNum(), query.getPageSize());
      Page<XxxPo> result = xxxService.page(page, buildWrapper(query).orderByDesc(XxxPo::getCreatedAt));
      return PageUtil.createPageResult(result, converter::po2Entity);
```

- `IService.page(Page, Wrapper)` 由分页插件自动改写为 LIMIT + COUNT，返回的 IPage 带 total。
- 排序只作用于「返回行」查询（page/list）；count 不需要。
- Repository 返回 `PageResult<Entity>`（Po 已转换），上层不碰 Po。

## 四、orderBy 与 count/exists 分离（PostgreSQL 硬约束）

- `buildWrapper`（公共条件构造）**只拼 WHERE**，排序不在里面。
- 需要在返回行的 page/list 调用处按需 `.orderByDesc(...)`。
- **为什么**：count/exists 复用带 ORDER BY 的 wrapper → `SELECT COUNT(*) ... ORDER BY created_at DESC`，PostgreSQL 严格模式要求 ORDER BY 列进 GROUP BY → 报错；MySQL 宽容接受 → **只在 PG 上炸**。

## 五、导出 / 大数据分批

复用同一个 page 方法分批累积，不新增全量查询方法：

```java
int pageNum = 1;
while (all.size() < total) {
    query.setPageNum(pageNum);
    query.setPageSize(PAGE_SIZE);
    PageResult<T> page = service.page(query);
    if (page.getRecords() == null || page.getRecords().isEmpty()) break;
    all.addAll(page.getRecords());
    pageNum++;
}
```

- 分批页大小用常量（如 500），不要与查询页共用。
- 导出处限制总量（超限抛业务异常），防全量拉取打爆内存。

## 反模式

- ❌ Repository 手写 pageNum/pageSize 兜底判断 → ✅ PageUtil 归一化。
- ❌ 手写 total/pages 计算 → ✅ PageResult 构造自动算。
- ❌ buildWrapper 里带 orderBy → ✅ orderBy 只在 page/list 调用处追加。
- ❌ 返回 `Page<Po>` 给 biz/web → ✅ 经 PageUtil + Converter 转 `PageResult<Entity>`。

## Checklist

- [ ] 项目自建 PageResult / PageUtil（或等价），分页统一走它们。
- [ ] pageNum/pageSize 归一化收口在 PageUtil（null/非法→默认、超限→钳制）。
- [ ] orderBy 只加在返回行查询，buildWrapper 只拼 WHERE。
- [ ] Repository 返回 `PageResult<Entity>`，上层不碰 Po。
- [ ] 导出分批复用 page 方法 + 总量上限。
