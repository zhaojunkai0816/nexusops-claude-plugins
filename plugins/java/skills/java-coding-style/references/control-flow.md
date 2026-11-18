# 控制流结构与分支密度（三轴预算 + 五手法）

> AI 生成代码最常见的结构病灶：if 嵌套深层叠、for 套 if、else-if 长链、扁平 if 瀑布（深度 1 但十几个 if 顺序堆叠）。
> 本 reference 给**可判定的预算阈值**（不是「要优雅」的空话）与**五个降维手法**（正反例成对）。
> 机械可查项已下沉 lint hook（`java-deep-nesting` 嵌套深度 / `java-else-if-chain` else-if 链，ERROR 拦截）；圈复杂度与重复模式靠本页 + review 对照。

## 一、原则：嵌套不是罪，没有名字的嵌套才是

目标不是消灭 if/else——硬压嵌套只会产出更难读的嵌套三元表达式。目标是：

- **每个分支层级有名字**：提取降维后，嵌套深度变调用深度，读调用点即懂语义
- **每个深度有预算**：超线即重构信号，不靠感觉
- **本质复杂度显式化，偶然复杂度消灭**。两类先分清：
  - **本质复杂度**：CSV 引号转义、帧协议解析、事务重试——业务本身就是状态机。不消灭，显式化（手法五）
  - **偶然复杂度**：防御式堆叠、for-if 累积、else-if 链、复制粘贴分支——生成代码的惯性产物。消灭

生成侧根因（为什么 AI 会长出嵌套树，写码时对照自检）：

1. **AC 直译**：每个验收条件/边界情况 → 一个 if，需求分支树直译成控制流树
2. **防御式堆叠**：把「健壮」理解为到处判空判边界，逐点内联检查而非入口集中卫语句
3. **局部性缺陷**：写 for 时看不到 30 行后要套的 if，没有全局结构预算——所以**嵌套到第 4 层必须停**是硬纪律
4. **补丁式生长**：修 bug 往最深分支塞 if（局部 diff 最小），嵌套只增不减
5. **领域放大器**：解析器/协议/重试本质是状态机，用「布尔标志 + 嵌套 if」最直白地表达——偶然复杂度叠在本质复杂度上

## 二、三轴复杂度预算（可判定的红线）

结构病灶有三个独立维度，只盯嵌套深度会漏报扁平 if 瀑布（每层深度 1 但 10 个 if 顺序堆叠，见第四节）：

| 轴 | 指标 | P0（生成即拦截） | P1（提醒重构） |
| --- | --- | --- | --- |
| 嵌套深度 | if/for/while/switch/try 层数 | ≥5 层 | 4 层 |
| 分支密度 | 圈复杂度（if/for/case/&&/‖ 逐个 +1） | CC >20 | CC >15 或单函数 >80 行 |
| 重复模式 | 同构分支三元组 | —（review 判） | 同一模式 ≥3 处 |

P2（review 建议）：布尔标志隐式状态机（`inQuotes`/`escapedQuote` 类）、「遍历+判断+返回文案」三元组重复、3+ 条件布尔链。

**豁免条款**：解析器/协议/重试代码允许超深度预算，唯一豁免路径是**状态机显式化**（手法五）——豁免的是深度数字，不是结构要求；豁免处加注释注明「状态机显式化豁免」，review 不再报。

**防过度抽象护栏**：≤5 条分支的卫语句瀑布不抽象——硬上规则表比瀑布更难读。6-9 条先提取命名谓词；≥10 条或出现 3+ 条件布尔链才上规则表（第四节）。

## 三、五个手法（生成时按序应用）

### 手法一：卫语句前置

非法输入早退，主路径零缩进。边界检查集中在函数头部，不散进主逻辑。

```java
// ❌ 防御堆叠：主逻辑一路右移，第 3 层才干活
public PaymentDetailVo detail(Long id) {
    if (id != null) {
        Payment payment = repository.findById(id).orElse(null);
        if (payment != null) {
            if (payment.getStatus() == SUBMITTED) {
                return assembleDetail(payment);   // 主逻辑在第 3 层
            }
        }
    }
    return null;
}

// ✅ 卫语句：非法态早退，主逻辑 0 层
public PaymentDetailVo detail(Long id) {
    Payment payment = id == null ? null : repository.findById(id).orElse(null);
    if (payment == null || payment.getStatus() != SUBMITTED) {
        throw new BizException(ErrorCode.PAYMENT_NOT_FOUND);
    }
    return assembleDetail(payment);
}
```

### 手法二：提取降维

嵌套到第 4 层必须停：该层起的块提为命名私有方法——嵌套深度变调用深度，每层有名字。

```java
// ❌ for→if→if→if 4 层（真实生成代码形态：CSV 换行处理段）
for (int index = 0; index < length; index++) {
    char current = text.charAt(index);
    if (current == '\r' || current == '\n') {
        boolean crlfPair = current == '\r' && index + 1 < length && text.charAt(index + 1) == '\n';
        if (inQuotes) {
            cell.append(current);
            if (crlfPair) { cell.append('\n'); index++; }   // 第 4 层
            physicalLine++;
        } else { /* 收尾当前行，5 行 */ }
        continue;
    }
    /* 引号/分隔符处理，10 行 */
}

// ✅ 第 3 层起提取：块变方法，主循环降一层且每步有名字
for (int index = 0; index < length; index++) {
    char current = text.charAt(index);
    if (isLineBreak(text, index)) {
        handleLineBreak(crlfAt(text, index));
        continue;
    }
    handleRegularChar(current);
}
```

### 手法三：表驱动替代分支链

else-if 链 → 集合/Map 查表。加状态 = 加一行数据，不是加一个分支；漏改分支的 bug 面消失。

```java
// ❌ 硬编码分支链：哪些码终态哪些码重试，埋在 if 条件里
if (code == 90004 || code == 90006 || code == 90007 || code == 90100) {
    throw neutralSecurityError(code);
}
throw new SecurityRetry(code, "security failure");

// ✅ 查表：语义在数据里
private static final Set<Integer> TERMINAL_SECURITY_CODES = Set.of(90004, 90006, 90007, 90100);

if (TERMINAL_SECURITY_CODES.contains(code)) {
    throw neutralSecurityError(code);
}
throw new SecurityRetry(code, "security failure");
```

映射复杂时（key → 不同处理逻辑）用 `Map<K, Handler>` + `getOrDefault`，禁链式 `instanceof`/equals 分支。

### 手法四：声明式集合操作（有边界）

「遍历+判断+累积」三件套，单值判定用流式谓词；**多值累积不硬 Stream**——提取命名方法优先，不为 Stream 而 Stream。

```java
// ❌ 双循环 + continue + 四变量累积
for (PaymentReceiptLine line : lines) {
    for (var item : line.getItems()) {
        var dbItem = dbItemMap.get(item.getReceiptItemId());
        if (dbItem == null) { continue; }
        inQty = inQty.add(nvl(dbItem.getInQty()));
        inAmount = inAmount.add(nvl(dbItem.getInAmount()));
        /* ×4 */
    }
}

// ✅ 单值判定：流式谓词一行表意
boolean planIncomplete = planRows.stream().anyMatch(PaymentPlanItem::isIncomplete);

// ✅ 多值累积：提取命名方法（行内求和收进一个名字，双层循环各自消失）
for (PaymentReceiptLine line : lines) {
    fixateLineSnapshot(line, dbItemMap);
}
```

### 手法五：状态机显式化（超深豁免的唯一路径）

布尔标志 + 嵌套 if 表达的隐式状态 → 状态进 enum，每状态一个转移方法，主循环零嵌套。解析器/协议/重试类代码用这个形态，深度预算豁免才成立。

```java
// ❌ 隐式状态机：inQuotes/escapedQuote 两标志 × 3 层嵌套，隐含 3 个状态
if (inQuotes) {
    if (current == CSV_QUOTE) {
        if (escapedQuote) { cell.append(CSV_QUOTE); index++; }
        else { inQuotes = false; }
    } else { cell.append(current); }
}

// ✅ 显式状态机：状态数 = enum 常量数，加状态不加嵌套，主循环恒 1 层
CsvState state = CsvState.NORMAL;
for (int index = 0; index < text.length(); index++) {
    state = state.onChar(text.charAt(index), parseCtx);   // NORMAL/QUOTED/QUOTE_PENDING 各管各的转移
}
```

## 四、分支密度：扁平 if 瀑布（嵌套预算管不到的病灶）

深度全 ≤2 不代表结构健康。典型形态：校验函数几十行、九个 if 顺序堆叠、「谓词 → 返回文案」三元组重复六七次、一条 7 条件布尔链藏进某行——嵌套轴满分，分支密度轴爆表（圈复杂度 ≈18）。

判据（对照第二节预算 + 护栏）：单函数 if ≥10、或 CC >15、或同构三元组 ≥3 处、或任一布尔链 ≥3 条件 → 先提取命名谓词，达规则表阈值则表化：

```java
// ❌ 扁平瀑布：顺序敏感却无显式结构，插规则 = 66 行中间找位置，7 条件链读成布尔代数题
public String validate(PaymentFormSnapshot s) {
    for (var field : requiredFields) {
        if (field.isBlank()) { return message.required(field); }
    }
    if (!s.hasContract()) { return message.required("contract"); }
    if (s.inStock() && s.warehouseBlank()) { return message.warehouseRequired(); }
    if (planIncomplete(s)) { return message.incomplete(); }
    if (ratioOutOfRange(s)) { return message.ratioRange(); }
    /* ... ×9 */
    return null;
}

// ✅ 规则表：列表顺序即校验顺序（有序短路语义天然成立），每条校验器独立命名、独立可测
private static final List<Checker<PaymentFormSnapshot>> CHECKS = List.of(
    PaymentFormChecks::requireFields,
    PaymentFormChecks::requireContract,
    PaymentFormChecks::requireWarehouseIfInStock,
    PaymentFormChecks::requirePlanRow,
    PaymentFormChecks::planRowsComplete,
    /* ... */
);

public String validate(PaymentFormSnapshot s) {
    for (Checker<PaymentFormSnapshot> check : CHECKS) {
        String error = check.apply(s);
        if (error != null) { return error; }
    }
    return null;
}
```

每条校验器 3-8 行、命名谓词消灭长布尔链；加规则 = 列表加一行。前端同款病灶同解法（校验器数组 + 单一执行引擎）。

## 五、机械自查与 review 对照

- **hook 自动拦（ERROR 拦截，命中即按本页手法重构）**：`java-deep-nesting` 控制关键字缩进 ≥20 列（≥5 层）、`java-else-if-chain` 同链 `} else if` 累计 ≥4 个（≥5 分支）
- **review 对照（hook 查不了的）**：圈复杂度、重复三元组、布尔链长度、隐式状态机——按第二节预算逐轴核对
- **豁免标注**：状态机显式化后转移逻辑仍深的，方法注释注明豁免，review 不再报

## Checklist（编码时对照）

- [ ] 边界检查集中在函数头卫语句，主路径零缩进（手法一）
- [ ] 嵌套到第 4 层即停，该层块提取为命名方法（手法二）——不做第 5 层
- [ ] else-if 到第 3 个分支就想表驱动（手法三）；解析器/协议/重试直接手法五
- [ ] 遍历+判断+累积先想流式谓词；多值累积用提取不用硬 Stream（手法四）
- [ ] 校验/分流规则 ≥10 条或出现 3+ 条件布尔链 → 规则表化（第四节）；≤5 条不抽象
- [ ] 超深豁免必须已状态机显式化 + 注释标注，不留隐式布尔标志（手法五）
- [ ] lint `java-deep-nesting` / `java-else-if-chain` 命中 → 按对应手法重构，不静默绕过
