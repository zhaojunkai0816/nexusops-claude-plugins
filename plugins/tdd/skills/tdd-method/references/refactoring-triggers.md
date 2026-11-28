# 重构触发器与手法映射

> tdd-method SKILL.md 三（REFACTOR——清理）的展开。重构不是「有空再做」——**量化触发器**说了算；改什么不是凭感觉——**坏味道→手法映射**。

## 一、量化触发器（命中任一即触发重构）

| 触发器 | 阈值 | 说明 |
| --- | --- | --- |
| 圈复杂度 | > 10 | 分支/循环路径数——超 10 意味着测试难以全覆盖 |
| 方法长度 | > 20 行 | 长方法 = 多职责，抽方法 |
| 类长度 | > 200 行 | 大类多半违反单一职责 |
| 重复代码块 | > 3 行出现 ≥2 处 | 抽公共方法/父类 |
| 参数个数 | > 4 个 | 收拢成参数对象 |
| 嵌套深度 | > 3 层 | 提前 return（卫语句）拍平 |

> 阈值是「触发检查」不是「自动判死」——命中后先看是否合理（生成的 Builder 类天然长、策略分发天然多分支），不合理才动。**全绿是重构的前置条件**，没全绿别重构。

## 二、坏味道 → 手法映射

| 闻到什么 | 坏味道 | 手法 |
| --- | --- | --- |
| 两段代码长得像 | 重复代码 | Extract Method（提到一处）→ 仍重复再上模板方法/组合 |
| 一个函数读到底要滚动 | 过长方法 | Extract Method（按注释块/空行切分点）；局部变量多则先 Introduce Parameter Object |
| 一个类什么都管 | 过大类（God Class） | Extract Class（按职责切）；先切数据与行为最近的 |
| 传参一长串 | 过长参数列表 | Introduce Parameter Object / 保序封装 |
| 一个类总在访问另一个类的数据 | Feature Envy | Move Method（方法搬到数据所在类） |
| 用 int/String 满天飞表示概念 | Primitive Obsession | Introduce Value Object（金额/状态/ID 建类型） |
| switch/if-else 按类型分发 | Switch 语句滥用 | Replace Conditional with Polymorphism（策略/多态） |
| 到处判 null | Null 滥用 | Introduce Null Object / Optional 链 |
| 魔法数字 | 可读性 | Replace Magic Number with Constant |
| 没人调用的代码/被注释的代码 | 死代码 | **删**（git 记着呢） |

## 三、重构纪律（保绿的走法）

1. **重构前**：全量测试绿 + 有覆盖的代码才动（没测试的先补测试，见 SKILL 一「重构：先补缺失测试再重构」）。
2. **小步走**：一次只做一个手法（只抽方法 / 只搬类 / 只改名），跑测试，绿了再下一个——大爆炸重构挂了不知道哪步坏的。
3. **重构与功能分离**：重构的提交不夹带行为变化，加功能的提交不夹带重构——diff 可审、可回滚。
4. **改名也是重构**：命名让测试意图更清楚（测试名是文档），但要跑全绿确认。
5. **改挂了**：立即 revert 最后一步，缩小步子重来——不在红的状态下「顺手修」。

## 四、手法应用判例

<Good>

```java
// 触发器：方法 38 行 + 圈复杂度 12 → Extract Method
public ProcessResult processOrder(Order order) {
    var validation = validate(order);            // 手法：抽校验
    if (!validation.isValid()) return ProcessResult.fail(validation);
    var total = OrderTotals.of(order);           // 手法：Value Object（抽计算）
    if (!inventory.available(order)) return ProcessResult.fail("NO_STOCK");
    payment.charge(order.payMethod(), total);
    inventory.reserve(order.items());
    notify.confirmation(order, total);
    return ProcessResult.ok(order.id(), total);
}
```

</Good>

<Bad>

```java
// 命中触发器但「重构」成了重写：换了流程、改了返回结构、加了重试
// ——测试全红，行为变了，这不是重构，是新功能（该走 RED 起步）
```

</Bad>

## 五、超出小步走：大范围改动的三个安全模式

三的「小步走」够用就不用这节。要**换接口、换存储、换子系统**时，一次手法搞不定——用这三个模式保持「任何时刻主干全绿」，靠新旧并存而不是长分支：

| 模式 | 什么时候用 | 走法 |
| --- | --- | --- |
| **Parallel Change（扩张-收缩）** | 换接口/数据结构，调用方多 | ①扩张：新旧并存（新接口实现好，旧的不动）②迁移：调用方逐个切到新接口，每切一批跑测试 ③收缩：切完删旧实现。旧测试在收缩前不许删——它们是旧契约的表征 |
| **Branch by Abstraction** | 改动跨很多文件、没法一次做完 | ①先抽一层抽象，所有调用方改走抽象（行为不变，全绿）②在抽象下换新实现（开关放抽象内部）③换完删旧实现。比长分支好：主干每天可发布 |
| **Strangler Fig（绞杀者）** | 换整个子系统/老服务 | 新实现从边缘长出来，逐步接管一块块路由/调用，旧系统缩小到只剩删除。适合「没人敢正面重写」的系统——不硬碰，围着长 |

共同纪律：

- **中间态全部提交、全部绿**——每个扩张/迁移步骤都可发布、可回滚；攒长分支 = 迟到的合并地狱
- 迁移前调用方得有测试（已有则复用；没有按 SKILL 一补，走法见 [legacy-code-testing.md](legacy-code-testing.md)）
- 单手法（二）能解决的别上模式——并存层是成本，用完就拆
