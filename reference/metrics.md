# 统计口径字典（指标定义）

> **本文档与 MCP 的分工**
> 这里的知识是**数据库注释里没有、MCP 工具也拿不到**的部分（实测逆向得出）。
> 表结构、字段类型、索引、主键 → 请用 MCP 的 `describe_table` / `batch_metadata` 实时查询。
> 字段实际取值 → 请用 `sample_data` / `profile_column` 实时查询。

> **这是最容易出错的地方。** 同一句「销售额」，用不同字段算出来的结果可能差 **5 倍**。
> 本文档的每个口径都标注了实测数据和验证状态。

## 1. 零售销售额

### 1.1 ⚠️ 必须先确认用户要哪个口径（三个口径差 9000 万）

| 口径 | 定义 | 2026 全年实测 | 适用场景 |
|---|---|---:|---|
| **毛销售额** | 只取 `AmountTax > 0` | **260,643,414.24** | 商品销售规模（不含任何抵扣） |
| **实收销售额** | 全部行相加 | **171,320,437.26** | 财务实收（含优惠券抵扣） |
| 优惠券抵扣 | `MaterielGuid LIKE 'VIP%'` 的负数行 | **-79,250,075.07** | 优惠成本分析 |
| 真实退货 | 其他负数行 | **-10,070,967.75** | 退货率分析 |

### 1.2 ✅ 推荐：毛销售额（最不容易误解）

```sql
SELECT CAST(SUM(d.AmountTax) AS decimal(20,2)) AS 销售额
FROM       POSSellOutDetail d
INNER JOIN POSSellOut  h ON h.Guid = d.SellOutGuid
WHERE h.BillDate >= @开始日期 AND h.BillDate < @结束日期
  AND d.AmountTax > 0;
```

| 项 | 说明 |
|---|---|
| 数据表 | `POSSellOutDetail`（明细） |
| 字段 | `AmountTax` —— 含税金额 |
| 过滤 | `BillDate` 时间范围 + `AmountTax > 0` |
| 含义 | 顾客购买商品的原价合计（未扣优惠券） |
| ✅ 关联安全性 | `POSSellOut.Guid` 是**主键**，JOIN 不会放大行数 |

### 1.3 实收销售额（含优惠券抵扣）

```sql
SELECT CAST(SUM(d.AmountTax) AS decimal(20,2)) AS 实收销售额
FROM       POSSellOutDetail d
INNER JOIN POSSellOut  h ON h.Guid = d.SellOutGuid
WHERE h.BillDate >= @开始日期 AND h.BillDate < @结束日期;
```

> 这个口径把 VIP 券抵扣（-7925 万）和退货（-1007 万）都扣掉了，最接近顾客实际付款。

### 1.4 ❌ 四个错误算法

| 错误写法 | 实测结果 | 错在哪 |
|---|---:|---|
| `SUM(POSSellOut.Amount)` | 68,374,004 | **丢失 71.7% 的单据**（812 万条 `OMS_` 单主表金额为 0） |
| `SUM(POSSellOut.RetailAmount)` | **0.00** | 全表为 0，纯粹不可用 |
| `SUM(POSSellOut.ProfitAmount)` | **0.00** | 全表为 0 |
| `SUM(POSSellOutDetail.COSTAMOUNT)` | **0.00** | 全表为 0 |

### 1.5 为什么 `SUM(主表.Amount)` 会少算 5 倍？（实测证据）

| 单据类型（按 Guid 前缀） | 行数 | 主表 Amount 为 0 的单 | 主表 Amount 合计 |
|---|---:|---:|---:|
| `OMS_` 线上同步单 | 8,119,303 | **8,119,303（100%）** | **0.00** |
| 其他/普通 POS 单 | 3,204,571 | 27,632 | 68,374,004.33 |

**结论**：占 71.7% 的线上同步单只在明细表有金额，主表金额字段从未回写。
这是本库头号口径陷阱。

### 1.6 若要按机构/门店分组

```sql
SELECT o.Name AS 门店, CAST(SUM(d.AmountTax) AS decimal(20,2)) AS 销售额
FROM       POSSellOutDetail d
INNER JOIN POSSellOut   h ON h.Guid = d.SellOutGuid
INNER JOIN Organization o ON o.Guid = h.BranchGuid
WHERE h.BillDate >= @开始日期 AND h.BillDate < @结束日期
  AND d.AmountTax > 0
GROUP BY o.Name
ORDER BY 销售额 DESC;
```

> ✅ 两条 JOIN 均已实测：`SellOutGuid`→`Guid` 99.98%，`BranchGuid`→`Organization.Guid` 100%。
> `Organization.Guid` 实测唯一（1641=1641），不会放大行数。

## 2. 销售数量

```sql
SELECT SUM(d.SingleQuantity) AS 销售数量   -- 基本单位数量
FROM POSSellOutDetail d
INNER JOIN POSSellOut h ON h.Guid = d.SellOutGuid;
```

| 字段 | 实测合计 | 说明 |
|---|---:|---|
| `SingleQuantity` | 25,160,128.8 | **基本单位数量（推荐）** |
| `AuxQuantity` | 24,244,277.8 | 辅助单位数量 |
| `FCount` | 26,919,340 | 件数（行数级计数） |

> 三个字段数值接近但不相等，含义不同。问「卖了多少」默认用 `SingleQuantity`。
> 若用户明确说「多少件/多少个包装」，需先确认单位口径。

## 3. 退货处理 —— ⚠️ 重大修正：负数行大部分不是退货

### 3.0 ✅ 实测推翻旧结论

`AmountTax < 0` 的明细行，**91.7% 是优惠抵用券（VIP 券），不是退货**：

| 负数行类型（按 `MaterielGuid` 前缀） | 行数 | 金额 |
|---|---:|---:|
| `VIP%`（VIP 抵用券/赠品） | 4,180,933（91.7%） | -79,250,075.07 |
| 其他商品（真实退货） | 376,897（8.3%） | -10,070,967.75 |
| `%ZK%`（折扣） | 58 | -2,044.02 |

**实测证据**：负数行的 `MaterielGuid` 大量是 `VIPDZYHQ`（VIP 抵用券），
且 435 万张订单（70%）是**正负行混在同一单**——这是优惠抵扣，不是退货。

### 3.1 三种"负数"的本质区别

| 类型 | 识别方式 | 业务含义 | 计入口径 |
|---|---|---|---|
| **优惠抵扣** | `MaterielGuid LIKE 'VIP%'` | VIP 券/赠品折让 | **应计入销售额**（是售价的一部分） |
| **真实退货** | `MaterielGuid NOT LIKE 'VIP%'` 且 `AmountTax < 0` | 顾客退货 | **应冲减销售额** |
| 退货单 | `BillNo LIKE '%_TH%'` | 整单退货 | 冲减 |

### 3.2 ✅ 正确的销售额口径（已实测验证）

```sql
-- 【推荐】毛销售额：只取正数行（最干净，等于顾客实付商品金额）
SELECT CAST(SUM(d.AmountTax) AS decimal(20,2)) AS 毛销售额
FROM       POSSellOutDetail d
INNER JOIN POSSellOut h ON h.Guid = d.SellOutGuid
WHERE h.BillDate >= @开始 AND h.BillDate < @结束
  AND d.AmountTax > 0;
-- 2026 全年实测：260,643,414.24
```

```sql
-- 【净销售额】正数行 + 其他负数行（排除 VIP 券抵扣）
SELECT CAST(SUM(d.AmountTax) AS decimal(20,2)) AS 净销售额
FROM       POSSellOutDetail d
INNER JOIN POSSellOut h ON h.Guid = d.SellOutGuid
WHERE h.BillDate >= @开始 AND h.BillDate < @结束
  AND (d.AmountTax > 0 OR d.MaterielGuid NOT LIKE 'VIP%');
```

```sql
-- 【含优惠的实收销售额】全部行相加（含 VIP 券抵扣）
SELECT CAST(SUM(d.AmountTax) AS decimal(20,2)) AS 实收销售额
FROM       POSSellOutDetail d
INNER JOIN POSSellOut h ON h.Guid = d.SellOutGuid
WHERE h.BillDate >= @开始 AND h.BillDate < @结束;
-- 2026 全年实测：171,320,437.26（= 2.6亿 毛销售 - 0.89亿 优惠/退货）
```

### 3.3 2026 全年实测数据（三个口径对比）

| 口径 | SQL 写法 | 实测金额 |
|---|---|---:|
| 毛销售额 | `AmountTax > 0` | **260,643,414.24** |
| 实收销售额 | 全部行相加 | **171,320,437.26** |
| 其中 VIP 券抵扣 | `MaterielGuid LIKE 'VIP%'` | **-79,250,075.07** |
| 其中真实退货 | 其他负数行 | **-10,070,967.75** |
| 订单数 | `COUNT(DISTINCT h.Guid)` | 6,222,754 |

> ⚠️ **回答「销售额」时必须说明用的是哪个口径。**
> 毛销售额 2.6 亿 vs 实收 1.7 亿，差 9000 万，用户理解会完全不同。

### 3.4 `ReturnReason` 与金额无关

有 `ReturnReason` 的 7,512 张单据**金额全部为 0**。
该字段记录的是**售后工单原因**（`01补发$`/`02换货$`/`03退款$`/`04其他$`），
不是金额冲减依据。

## 4. 客户数 / 订单数

```sql
-- 订单数（单据数）
SELECT COUNT(DISTINCT h.Guid) FROM POSSellOut h WHERE ...;

-- 客户数（有消费记录的客户）
SELECT COUNT(DISTINCT h.CustomerGuid) FROM POSSellOut h
WHERE h.CustomerGuid <> '' AND ...;
```

| 注意点 | 说明 |
|---|---|
| 必须 `COUNT(DISTINCT Guid)` | 主从 JOIN 后行数会放大 |
| `CustomerGuid` 可能为空 | 散客无客户号，需 `<> ''` 过滤 |
| 会员数据不可用 | 会员主表全空，无法统计会员维度 |

## 5. 库存

| 表 | 字段 | 状态 | 说明 |
|---|---|---|---|
| `STOCKBALANCE` | `SL`（数量）、`HH`（货号）、`BRANCHGUID`、`TRANDATE` | ⚠️ 待验证 | 245 万行库存快照，仅 5 字段 |
| `subphkck` | — | ⚠️ 待验证 | 2679 万行，批号级库存 |
| `ORGANIZATIONMATERIELINFO` | `CURRNETSTOCK`（当前库存） | ⚠️ 待验证 | 商品主表内嵌的库存字段 |

> ❓ 库存口径**尚未验证**。使用前必须先确认：
> 1. `STOCKBALANCE` 是快照还是流水；
> 2. 是否按批号拆分；
> 3. 哪个字段是「可用库存」而非「账面库存」。

## 6. 采购金额

| 表 | 字段 | 状态 |
|---|---|---|
| `StockOrderFormDetail` | `AmountTax`（含税金额）、`Quantity`、`InPrice` | ⚠️ 待验证 |
| `SUBRKD` | `JE`（金额）、`JSHJ`（价税合计）、`SL`（数量） | ⚠️ 待验证 |

> ❓ 采购口径未验证。老系统 `SUBRKD` 用拼音字段（`JE`/`JSHJ`/`SL`），
> 新系统 `StockOrderFormDetail` 用英文（`AmountTax`/`Quantity`）。
> 两者是否重复统计需先确认。

## 7. 状态过滤：是否包含未审核单据

| 事实 | 数值 | 状态 |
|---|---:|---|
| `POSSellOut` 已审核 `IsAuditing=1` | 11,284,318 | ✅ 实测 |
| 未审核 `IsAuditing=0` | 39,431 | ✅ 实测 |
| 未审核单据金额占比 | 约 2%（142 万 / 6837 万，主表口径） | ✅ 实测 |

**建议**：
- 默认**不排除**未审核单据（占比小且可能是当日未日结的正常数据）
- 若用户要求「已确认的销售」，加 `h.IsAuditing = 1`
- 回答中说明是否过滤

> ❓ 业务上未审核单据是否应计入销售额，**需向财务确认**。

## 8. 口径速查表

| 用户问 | 用什么 | 状态 |
|---|---|:---:|
| 销售额 / 营业额 / 营收 | `SUM(POSSellOutDetail.AmountTax)` | ✅ |
| 销售数量 / 卖了多少 | `SUM(POSSellOutDetail.SingleQuantity)` | ✅ |
| 退货金额 | `SUM(AmountTax) WHERE AmountTax < 0` | ✅ |
| 订单数 / 单量 | `COUNT(DISTINCT POSSellOut.Guid)` | ✅ |
| 客户数 | `COUNT(DISTINCT POSSellOut.CustomerGuid)` 非空 | ✅ |
| 毛利 / 利润 | ❌ `ProfitAmount`/`COSTAMOUNT` 全为 0，需用售价-进价另行计算 | ❓ |
| 库存数量 | `STOCKBALANCE.SL` | ⚠️ |
| 采购金额 | `StockOrderFormDetail.AmountTax` | ⚠️ |
| 会员消费 | ❌ 会员主表全空 | ❓ |