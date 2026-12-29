---
name: rainuo-erp
description: >-
  雨诺 ERP（Toppop 隐形眼镜连锁）SQL Server 数据库的业务知识与查询编排。
  当用户询问雨诺系统的销售、门店、商品、库存、渠道数据，或需要生成查询该库的 SQL 时使用。
  本 Skill 与 rainuo-mcp 配套：MCP 提供工具能力与安全边界，Skill 提供业务语义与查询流程。
  包含：业务术语到表的映射规则、销售额三口径、九个实测陷阱、
  七步查询工作流、工具编排顺序、返回结果解读与汇报规范。
---

# 雨诺 ERP 数据分析 Skill

> **本 Skill 的定位**：MCP（`rainuo-mcp`）能做什么、不能做什么由服务端强制；
> 本 Skill 只管「该怎么做」。两者配合才能产出正确结果。

## 0. 先建立心智模型

```
用户问题
   ↓
[本 Skill] 业务词 → 表/字段/口径     ← 你知道「销售额」有三种算法
   ↓
[MCP 工具] search_schema / describe_table / sample_data   ← 拿到真实 schema
   ↓
[本 Skill] 组装 SQL，标注口径         ← 你知道 9 个陷阱
   ↓
[MCP 工具] inspect_sql                ← 机器复核（可能推翻你）
   ↓
[MCP 工具] run_readonly_query         ← 执行
   ↓
[本 Skill] 解读结果 + 声明口径 + 声明不确定性
```

**关键约束**：MCP 的 `inspect_sql` 会返回 `error` / `warning`。
`error` 级必须改掉才能执行；`warning` 级必须在最终回答中说明。

---

## 文档索引：什么时候读哪份

本 Skill 分两层：**SKILL.md（本文，先读）** + **reference/（按需深读）**。

| 你的处境 | 读这份 |
|---|---|
| 第一次接触本库 | 本文 §1 §2 §2.5 |
| 要写 SQL 但不知道查哪张表 | 本文 §2 → `search_schema` |
| **不知道某个字段是什么意思** | **[`reference/field-meanings.md`](reference/field-meanings.md)** ← 990 条字段含义 |
| **不知道两张表怎么 JOIN** | **[`reference/relationships.md`](reference/relationships.md)** ← 最重要 |
| 不确定「销售额」用哪个算法 | 本文 §3 → [`reference/metrics.md`](reference/metrics.md) |
| 想知道状态码/枚举值含义 | [`reference/codes.md`](reference/codes.md) |
| 想用视图但不知道它是干什么的 | [`reference/views.md`](reference/views.md) |
| 不确定某字段在各表的叫法 | [`reference/fields.md`](reference/fields.md) |
| 想确认业务实体（客户/商品/仓库） | [`reference/entities.md`](reference/entities.md) |
| 要写复杂的 T-SQL | [`reference/sql-generation.md`](reference/sql-generation.md) |
| 想了解库的整体形态 | [`reference/overview.md`](reference/overview.md) |

> **为什么需要 reference/**：这个库建库时几乎没写字段注释
> （`POSSellOut` 91 列 **0 条注释**），且只有 1 个物理外键。
> 所以「字段含义」与「表的关联方式」在数据库里查不到，只能靠实测逆向积累。
> 这部分知识 MCP 工具**无法提供**，必须读文档。
>
> **典型用法**：`describe_table` 拿结构 → 查 `field-meanings.md` 理解含义
> → 查 `relationships.md` 确定 JOIN → `inspect_sql` 校验 → 执行。

---

## 1. 这个库的三条硬事实

在写任何 SQL 之前必须知道：

| # | 事实 | 后果 |
|---|---|---|
| 1 | **2,119 张表里 1,511 张（71%）是空的** | 随手挑表大概率查到空结果 |
| 2 | **总行数 5.78 亿，约 275 GB** | 不带 `WHERE` 的聚合会跑到超时 |
| 3 | **账号只有 `db_datareader`，且无 `VIEW DEFINITION`** | 写不了；也读不到视图/函数源码，只能靠列名和结果推断 |

**动作要求**：每次查询前先用 `search_schema` 或 `find_objects` 确认表有数据。
不要凭表名猜。

---

## 2. 业务术语 → 表（优先用 search_schema 查，不要背）

MCP 的 `search_schema` 内置 26 条业务概念，返回带 `source` 标注的结果：

- `source: "verified"` —— 已用真实 SQL 实测确认，可直接用
- `source: "inferred"` —— 按命名推断，**必须先用 `sample_data` 验证**

### 最常用的几个（速查）

| 业务词 | 表.字段 | 备注 |
|---|---|---|
| 销售额 | `POSSellOutDetail.AmountTax` | **不是** `POSSellOut.Amount`（见陷阱 A-1） |
| 销量 | `POSSellOutDetail.SingleQuantity` | 唯一验证过的数量字段 |
| 订单数 | `COUNT(DISTINCT POSSellOut.Guid)` | 明细表一行是一个商品，不能 `COUNT(*)` |
| 门店 | `Organization.Guid` ↔ `POSSellOut.BranchGuid` | 100% 匹配 |
| 商品 | `ORGANIZATIONMATERIELINFO.MATERIELCODE` ↔ `POSSellOutDetail.MaterielGuid` | 99.98% 匹配 |
| 营业员 | `Operators.Guid` ↔ `POSSellOut.OperatorGuid` | 99.6% 匹配 |
| 线上订单 | `ONLINE_ORDERDETAIL.MAINGUID` ↔ `ONLINE_ORDER.GUID` | 100.0000% |
| 极速达/京东 | `JS_ORDERDETAIL.MAINGUID` ↔ `JS_ORDER.GUID` | 99.9998% |

---

## 2.5 表关系、主外键、视图 —— 先读参考文档

**本库只有 1 个物理外键（自引用）**，所有业务 JOIN 都靠约定。
所以「怎么关联」必须查文档，不能靠猜，也不能靠 `describe_table`（它只报结构不报语义）。

| 想知道什么 | 读哪份文档 | MCP 能替代吗 |
|---|---|---|
| **表和表怎么 JOIN** | [`reference/relationships.md`](reference/relationships.md) | ❌ 不能（无物理外键） |
| 主键/唯一键规则、编码取值 | [`reference/codes.md`](reference/codes.md) | ⚠️ 部分（结构能查，取值含义不能） |
| 视图是什么、有没有数据 | [`reference/views.md`](reference/views.md) | ❌ 不能（读不到视图源码） |
| 各实体的主表与编码字段 | [`reference/entities.md`](reference/entities.md) | ⚠️ 部分 |
| 同一含义在不同表的字段名 | [`reference/fields.md`](reference/fields.md) | ❌ 不能 |
| 统计口径的明确定义 | [`reference/metrics.md`](reference/metrics.md) | ❌ 不能 |
| 库整体形态与历史 | [`reference/overview.md`](reference/overview.md) | ⚠️ 部分 |
| T-SQL 写法规范 | [`reference/sql-generation.md`](reference/sql-generation.md) | ❌ 不能 |

### 关联关系三条铁律

1. **只允许用 `relationships.md` 里列出的关联**。要新的关联，先跑匹配率校验。
2. **注意「目标键唯一」列**：唯一 → JOIN 不放大；不唯一 → 必须先确认会不会重复计数。
3. **主从表 JOIN 后金额只能在一层聚合**，否则重复计算。

> 例：`POSSellOutDetail.MaterielGuid → ORGANIZATIONMATERIELINFO.MATERIELCODE`
> 目标键是复合键 `MATERIELCODE + BRANCHGUID`，**单列不唯一**。
> 所以同一商品在不同门店有多行，直接 JOIN 会让金额翻倍——要么加 `BRANCHGUID` 条件，要么先聚合。

### 视图使用的现实情况

- 本库有 **83 个视图**、39 个内联表值函数、**0 个存储过程**
- 账号无 `VIEW DEFINITION`，**读不到视图源码**，只能靠列名 + 抽样推断
- 视图行数元数据不可靠，要 `SELECT COUNT_BIG(*)` 实测
- 图表见 [`reference/views.md`](reference/views.md)

**结论**：需要精确口径时**直接查表**；视图只适合「先看看有没有现成汇总」。

---

## 3. 销售额的三个口径（最容易出错的地方）

回答任何涉及金额的问题前，**必须先确定用哪个口径**。

| 口径 | SQL | 2026 全年实测值 |
|---|---|---|
| **毛销售额** | `SUM(AmountTax) WHERE AmountTax > 0` | 260,643,414.24 |
| **实收销售额** | `SUM(AmountTax)` | 171,320,437.26 |
| 优惠券抵扣 | `SUM(AmountTax) WHERE MaterielGuid LIKE 'VIP%'` | -79,250,075.07 |
| 真实退货 | `SUM(AmountTax) WHERE AmountTax < 0 AND MaterielGuid NOT LIKE 'VIP%'` | -10,070,967.75 |

**三者相差约 9,000 万。** 用户说「上个月卖了多少」，默认用**实收销售额**，
并在回答里注明「按实收口径（含优惠券抵扣）」。

不确定时先调 `get_business_rules` 拿口径定义，不要自己猜。

---

## 4. 九个实测陷阱

MCP 的 `inspect_sql` 会检测大部分，但你需要**理解为什么**才能改对。

### 一级：必定返回 0 行

| # | 错误写法 | 正确写法 | 证据 |
|---|---|---|---|
| A-1 | `m.MATERIELGUID = d.MaterielGuid` | `m.MATERIELCODE = d.MaterielGuid` | 实测 14,247 个值：匹配 CODE 14,244（99.98%），匹配 GUID **0** |
| A-2 | `JOIN GL_CUSTOM ON ... CustomerGuid` | **做不了** | `CustomerGuid` 与 GL_CUSTOM/CustomerAddress/CUSTOMEMPLOYEES/cwysyeCustomer/Organization **全部 0 匹配** |
| A-3 | `SUBPHK JOIN SUBFHD ON DH` | **不要 JOIN** | 两表 DH 格式不同（GUID/KHDH vs 纯数字），0 匹配。是两份独立台账 |

### 二级：会静默算错数

| # | 错误写法 | 后果 | 正确写法 |
|---|---|---|---|
| B-1 | `SUM(POSSellOut.Amount)` | 对 `OMS_` 前缀单（812 万行，71.7%）恒为 0，**累计少算 5 倍** | 一律用 `POSSellOutDetail.AmountTax` |
| B-2 | `WHERE AmountTax < 0` 当退货 | 91.7% 是 VIP 抵用券，退货率会算成 52%（真实 3.9%） | 加 `AND MaterielGuid NOT LIKE 'VIP%'` |
| B-3 | `GROUP BY WarehouseGuid` | 全表只有值 `'1'`，分组无意义 | 用 `BranchGuid` |
| B-4 | 用 `VIPCODE` / `MemberGuid` | 两列全表为空 | 本库无会员维度 |

### 三级：结构与性能

| # | 事实 | 动作 |
|---|---|---|
| C-1 | `Organization.Guid` 唯一（1641=1641）但**无索引** | 大结果集 JOIN 它会走扫描。
| C-2 | `SUBFHD` 2,681 万行、`SUBPHK` 754 万行，**DH 去重数等于行数** | 是明细级台账，不是单据头。别当表头用 |

---

## 5. 七步查询工作流

严格按顺序。

### 第 1 步：解析业务意图
把用户问题拆成：**度量**（金额/数量/单数）+ **维度**（门店/商品/时间/渠道）+ **过滤**（时间段/门店/商品）。

若「时间段」不明确，**必须反问**。不要默认「本月」。

### 第 2 步：定位表
```
search_schema(keyword="销售额")
```
拿到候选表后，检查返回里的 `rowCount` 与 `warning`：
- `warning: "该表 0 行"` → 换表
- `warning: "该表在库中不存在"` → 换词重搜

### 第 3 步：确认字段
```
describe_table(name="POSSellOutDetail", columns="SellOutGuid,AmountTax,SingleQuantity,MaterielGuid")
```
只取需要的列，不要 `SELECT *`（`POSSellOut` 有 91 列）。

### 第 4 步：抽样验证（不确定时必须做）
```
sample_data(table="Organization", limit=3)
```
看真实值长什么样。特别是：
- 日期字段是 `datetime` 还是 `varchar`
- 门店名是「直营-Toppop隐形眼镜（西安店）」这种长格式还是简称
- 金额是 `decimal` 还是 `float`（本库是 decimal）

### 第 5 步：写 SQL，然后**必须**审查
```
inspect_sql(sql="...")
```
- `ok: false` → 有 `error` 级问题，**改掉再重查**
- `ok: true` 但有 `warning` → 可以执行，但最终回答要说明

### 第 6 步：执行
```
run_readonly_query(sql="...", maxRows=100, timeoutSeconds=180)
```

> **超时设置**：本库 5.78 亿行，跨 `POSSellOut` + 明细 + `Organization`
> 的三表聚合冷缓存实测 20 秒。**不要用默认值**，显式传 `timeoutSeconds=180`。

### 第 7 步：解读并汇报
见第 7 节。

---

## 6. SQL 模板

### 门店销售额排名（最常用）
```sql
SELECT TOP 10
    o.Name                      AS 门店,
    SUM(d.AmountTax)            AS 实收销售额,
    COUNT(DISTINCT h.Guid)      AS 订单数,
    SUM(d.SingleQuantity)       AS 销量
FROM POSSellOut h
JOIN POSSellOutDetail d ON d.SellOutGuid = h.Guid
JOIN Organization     o ON o.Guid = h.BranchGuid
WHERE h.BillDate >= '2026-01-01'
  AND h.BillDate <  '2027-01-01'
GROUP BY o.Name
ORDER BY SUM(d.AmountTax) DESC;
```

### 商品销售额排名
```sql
SELECT TOP 10
    d.MaterielGuid              AS 商品编码,
    m.MATERIELCODE              AS 档案编码,
    SUM(d.AmountTax)            AS 实收销售额,
    SUM(d.SingleQuantity)       AS 销量
FROM POSSellOut h
JOIN POSSellOutDetail         d ON d.SellOutGuid = h.Guid
LEFT JOIN ORGANIZATIONMATERIELINFO m ON m.MATERIELCODE = d.MaterielGuid   -- 注意：CODE 不是 GUID
WHERE h.BillDate >= '2026-01-01'
  AND h.BillDate <  '2027-01-01'
GROUP BY d.MaterielGuid, m.MATERIELCODE
ORDER BY SUM(d.AmountTax) DESC;
```

### 月度趋势
```sql
SELECT
    CONVERT(char(7), h.BillDate, 120)  AS 月份,      -- SQL Server 用 CONVERT，不是 DATE_FORMAT
    SUM(d.AmountTax)                   AS 实收销售额,
    COUNT(DISTINCT h.Guid)             AS 订单数
FROM POSSellOut h
JOIN POSSellOutDetail d ON d.SellOutGuid = h.Guid
WHERE h.BillDate >= '2026-01-01'
  AND h.BillDate <  '2027-01-01'
GROUP BY CONVERT(char(7), h.BillDate, 120)
ORDER BY 月份;
```

### 真实退货率
```sql
SELECT
    SUM(CASE WHEN d.AmountTax > 0 THEN d.AmountTax ELSE 0 END)                    AS 毛销售额,
    SUM(CASE WHEN d.AmountTax < 0
              AND d.MaterielGuid NOT LIKE 'VIP%' THEN d.AmountTax ELSE 0 END)     AS 真实退货额,
    CAST(-SUM(CASE WHEN d.AmountTax < 0
                    AND d.MaterielGuid NOT LIKE 'VIP%' THEN d.AmountTax ELSE 0 END)
         / NULLIF(SUM(CASE WHEN d.AmountTax > 0 THEN d.AmountTax ELSE 0 END), 0)
         AS decimal(10,4))                                                        AS 退货率
FROM POSSellOut h
JOIN POSSellOutDetail d ON d.SellOutGuid = h.Guid
WHERE h.BillDate >= '2026-01-01'
  AND h.BillDate <  '2027-01-01';
```

### 渠道拆分
```sql
-- 线上 OMS
SELECT '线上OMS' AS 渠道, SUM(AmountTax_positive) FROM (
    SELECT SUM(d.AmountTax) AS AmountTax_positive
    FROM ONLINE_ORDER o JOIN ONLINE_ORDERDETAIL d ON d.MAINGUID = o.GUID
    WHERE o.CreateDate >= '2026-01-01' AND o.CreateDate < '2027-01-01'
) x
UNION ALL
-- 极速达/京东
SELECT '线上JS', SUM(d.AmountTax)
FROM JS_ORDER o JOIN JS_ORDERDETAIL d ON d.MAINGUID = o.GUID
WHERE o.CreateDate >= '2026-01-01' AND o.CreateDate < '2027-01-01'
UNION ALL
-- 线下 POS
SELECT '线下POS', SUM(d.AmountTax)
FROM POSSellOut h JOIN POSSellOutDetail d ON d.SellOutGuid = h.Guid
WHERE h.BillDate >= '2026-01-01' AND h.BillDate < '2027-01-01';
```
> 注意 `ONLINE_ORDER` / `JS_ORDER` 的时间字段名与 `POSSellOut` 不同，
> 用前先 `describe_table` 确认。

---

## 7. 汇报规范

回答必须包含三部分：

### ① 结论（数字 + 单位 + 口径）
```
2026 年门店销售排名第一是西安店，实收销售额 275.72 万元，共 99,142 单。
```

### ② 口径声明（缺一不可）
```
口径说明：
- 金额：实收销售额（含优惠券抵扣），非毛销售额
- 时间：2026-01-01 至 2026-12-31（按 BillDate）
- 门店：Organization 主数据 Name 字段
```

### ③ 不确定性声明（如有）
```
注意：
- 本库 CustomerGuid 与任何客户表均不匹配，无法按客户维度下钻
- 会员数据（VIPCODE/MemberId）全表为空，无法分析会员消费
```

### 禁止事项
- ❌ 不加口径说明直接报数字（用户会误判 9000 万）
- ❌ 把 0 行结果当成「没有数据」（可能是表空或 JOIN 写错）
- ❌ 对 `inferred` 来源的表直接下业务结论（先抽样验证）

---

## 8. 工具编排顺序速查

| 场景 | 工具调用顺序 |
|---|---|
| **首次接触某个业务问题** | `search_schema` → `describe_table` → `sample_data` → `inspect_sql` → `run_readonly_query` |
| **已知表名，只是想确认字段** | `describe_table` → `inspect_sql` → `run_readonly_query` |
| **不确定某字段有哪些值** | `profile_column` → 再写 SQL |
| **要批量查多个表结构** | `batch_metadata`（一次往返搞定，比多次 `describe_table` 省） |
| **SQL 被 inspect_sql 判 error** | 按 `suggestion` 改 → 重新 `inspect_sql`，**不要跳过** |
| **查询超时** | 缩小时间范围 → 加 `TOP` → 提高 `timeoutSeconds` |
| **怀疑结果不对** | `sample_data` 看原始值 → `profile_column` 看分布 |

### 不要这样用
- ❌ `run_readonly_query` 直接跑没审查的 SQL（等于放弃机器复核）
- ❌ 为了「一次搞定」写 200 行 SQL（拆成几步，每步验证）
- ❌ 反复猜表名（用 `search_schema`，词典有 26 条业务概念）

---

## 9. 常见问题的正确答法

| 用户问 | 你会想查 | 实际该怎么做 |
|---|---|---|
| 「上个月销售额」 | `POSSellOut.Amount` | 用 `POSSellOutDetail.AmountTax`，问清月份，声明实收口径 |
| 「按客户统计」 | `GL_CUSTOM` JOIN | **告知做不到**：CustomerGuid 0 匹配，会员表全空 |
| 「某商品卖了多少」 | `MATERIELGUID` 关联 | 用 `MATERIELCODE` 关联（99.98%），先用 `search_schema("商品")` |
| 「退货多少」 | `AmountTax < 0` | 加 `NOT LIKE 'VIP%'`，否则 91.7% 是优惠券 |
| 「哪些门店在营业」 | 猜表 | `Organization WHERE IsForbidden = 0`（先用 `describe_table` 确认字段名） |
| 「库存多少」 | `STOCKBALANCE` | 该表只有 5 字段、口径未验证，**先 `sample_data`** 并声明不确定性 |
| 「会员消费分析」 | 找会员表 | **告知做不到**：VIPCODE/MemberGuid 全空 |

---

## 10. 什么时候该说「不知道」

诚实比编造更重要。以下情况必须明确告知局限：

1. **客户/会员维度** —— 本库无可用标识
2. **库存口径** —— `STOCKBALANCE` 是快照还是流水未验证
3. **采购口径** —— `StockOrderForm` / `SUBRKD` 未验证
4. **财务毛利率** —— 成本类字段实测全为 0
5. **`BillType` 枚举含义** —— 无字典表，`DataItem` 中未找到

标准话术：
```
这个问题超出当前已验证的数据范围。
<具体原因>，需要向业务方确认数据来源后才能回答。
```

---

## 附：基线数字（2026 全年，用于自查）

跑完查询后，用这些数字快速判断结果是否离谱：

| 指标 | 值 |
|---|---|
| 总行数 | 578,015,967 |
| 表 / 列 | 2,119 / 61,343 |
| 有数据的表 | 608（28.7%） |
| 2026 实收销售额 | 171,320,437.26 |
| 2026 毛销售额 | 260,643,414.24 |
| 2026 订单数 | 6,222,754 |
| 2026 销量 | 14,667,191 |
| 线上 OMS | 118,125,165.79 / 3,720,803 单 |
| 线上 JS | 52,172,662.07 / 2,489,131 单 |
| 线下 POS | 1,022,923.23 / 12,833 单 |
| 门店 TOP1 | 西安店 2,755,693 ~ 2,757,219（随数据增长） |
| 商品 TOP1 | `ad120` 约 4,059,318 |

> 差距超过 10% 就要怀疑：时间范围、口径、JOIN 放大、表选错。
