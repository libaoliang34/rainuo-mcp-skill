# SQL 生成规范（T-SQL / SQL Server 2016）

> **本文档与 MCP 的分工**
> 这里的知识是**数据库注释里没有、MCP 工具也拿不到**的部分（实测逆向得出）。
> 表结构、字段类型、索引、主键 → 请用 MCP 的 `describe_table` / `batch_metadata` 实时查询。
> 字段实际取值 → 请用 `sample_data` / `profile_column` 实时查询。

## 1. 生成前的四问

| # | 问题 | 答不上来就去查 |
|---|------|----------------|
| 1 | 指标字段是什么？ | `reference/metrics.md` |
| 2 | 表之间怎么 JOIN？ | `reference/relationships.md` |
| 3 | 状态怎么过滤？ | `reference/codes.md` |
| 4 | 有没有踩到坑？ | `reference/pitfalls.md` |

## 2. 标准模板：零售销售分析

```sql
SELECT
    o.Name                              AS 门店,
    CONVERT(char(7), h.BillDate, 120)   AS 月份,
    COUNT(DISTINCT h.Guid)              AS 订单数,
    CAST(SUM(d.AmountTax)      AS decimal(20,2)) AS 销售额,
    CAST(SUM(d.SingleQuantity) AS decimal(20,3)) AS 销售数量
FROM       POSSellOutDetail d
INNER JOIN POSSellOut  h ON h.Guid = d.SellOutGuid
INNER JOIN Organization o ON o.Guid = h.BranchGuid
WHERE h.BillDate >= '2026-01-01'
  AND h.BillDate <  '2027-01-01'
GROUP BY o.Name, CONVERT(char(7), h.BillDate, 120)
ORDER BY 月份 DESC, 销售额 DESC;
```

**这个模板的每一处都经过验证**：

| 环节 | 依据 |
|---|---|
| `d.SellOutGuid = h.Guid` | ✅ 99.98% 匹配 |
| `h.BranchGuid = o.Guid` | ✅ 100% 匹配 |
| `d.AmountTax` | ✅ 明细级权威金额 |
| `d.SingleQuantity` | ✅ 基本单位数量 |
| `COUNT(DISTINCT h.Guid)` | 避免明细行放大 |

## 3. 聚合防重复：三种正确写法

### 3.0 先验证 JOIN 目标是否唯一（本库必做）

```sql
-- 通用模板：把 <目标表>.<键列> 替换掉，重复行数必须为 0 才能安全 JOIN
SELECT COUNT(*) AS 总行数,
       COUNT(DISTINCT <键列>) AS 唯一值数,
       COUNT(*) - COUNT(DISTINCT <键列>) AS 重复行数
FROM   <目标表>;
```

本库实测结论：

| 目标键 | 单列唯一？ | 能否直接 JOIN |
|---|---|---|
| `POSSellOut.Guid` | ✅ PK | 可以 |
| `Operators.Guid` / `GL_CUSTOM.Guid` / `SUBWAREHOUSE.GUID` | ✅ PK | 可以 |
| `Organization.Guid` | ❌ **无唯一约束** | **先验证** |
| `ORGANIZATIONMATERIELINFO.MATERIELGUID` | ❌ **必然重复** | **禁止**，用 OUTER APPLY |
| `SUBFHD.DH` | ❌ 复合键 `DH+SUBBH` | 必须带 `SUBBH` |

### 3.1 场景：既要单量又要金额

```sql
-- ✅ 推荐：从明细出发，单量用 DISTINCT
SELECT COUNT(DISTINCT h.Guid) AS 单量, SUM(d.AmountTax) AS 金额
FROM POSSellOutDetail d JOIN POSSellOut h ON h.Guid = d.SellOutGuid;
```

```sql
-- ✅ 也可以：先子查询聚合，再关联（适合主表有独立指标时）
SELECT h_stat.单量, d_stat.金额
FROM (SELECT COUNT(*) AS 单量 FROM POSSellOut WHERE ...) h_stat
CROSS JOIN (SELECT SUM(AmountTax) AS 金额 FROM POSSellOutDetail d
            JOIN POSSellOut h ON h.Guid = d.SellOutGuid WHERE ...) d_stat;
```

```sql
-- ❌ 错误：主表金额被明细行数放大
SELECT SUM(h.Amount), SUM(d.AmountTax)
FROM POSSellOut h JOIN POSSellOutDetail d ON d.SellOutGuid = h.Guid;
```

## 4. 日期过滤

```sql
-- 推荐：半开区间，能走索引
WHERE h.BillDate >= '2026-01-01' AND h.BillDate < '2027-01-01'

-- ❌ 避免：对列做函数运算，索引失效
WHERE YEAR(h.BillDate) = 2026
WHERE CONVERT(varchar(7), h.BillDate, 120) = '2026-01'
```

常用时间口径：

| 需求 | 写法 |
|---|---|
| 本月 | `BillDate >= DATEADD(month, DATEDIFF(month, 0, GETDATE()), 0)` |
| 上月 | 本月起点再 `DATEADD(month,-1,...)`，区间到本月起点 |
| 近 30 天 | `BillDate >= DATEADD(day, -30, CAST(GETDATE() AS date))` |
| 按月份分组 | `CONVERT(char(7), BillDate, 120)` |
| 按日分组 | `CAST(BillDate AS date)` |

> 本库数据范围：`2024-07-15` ~ 当前。用户问「去年」时若早于 2024-07 会无数据。

## 5. 机构过滤

```sql
-- 限定某门店（注意 Organization.Guid 是编码字符串）
INNER JOIN Organization o ON o.Guid = h.BranchGuid AND o.Guid = '0001'

-- 限定某门店名称
INNER JOIN Organization o ON o.Guid = h.BranchGuid AND o.Name LIKE '%XX店%'

-- 排除禁用机构
INNER JOIN Organization o ON o.Guid = h.BranchGuid AND o.IsForbidden = 0
```

## 6. 关联验证 SQL（对未验证关系先跑这个）

```sql
-- 通用模板：替换 <源表>/<源字段>/<目标表>/<目标字段>
SELECT
    (SELECT COUNT(DISTINCT <源字段>) FROM <源表> WHERE <源字段> <> '') AS 源去重值数,
    (SELECT COUNT(*) FROM (
        SELECT DISTINCT <源字段> AS v FROM <源表> WHERE <源字段> <> ''
     ) x WHERE EXISTS (SELECT 1 FROM <目标表> t WHERE t.<目标字段> = x.v)) AS 能匹配数,
    (SELECT TOP 1 <源字段> FROM <源表> WHERE <源字段> <> '') AS 样例值;
```

**判定标准**：

| 匹配率 | 结论 |
|---|---|
| = 100% | 可放心 INNER JOIN |
| 95%~99% | 可用，但需说明存在少量孤儿数据 |
| 50%~95% | 谨慎，先弄清未匹配部分是什么 |
| < 50% | 大概率不是同一套编码，重新找关联字段 |
| = 0% | 关联判断错误 |

## 7. 结果为空时的排查顺序

```
1. 表是否为空？        SELECT TOP 1 * FROM <表>;
2. 时间范围内有数据吗？  SELECT MIN(BillDate), MAX(BillDate) FROM <表>;
3. 过滤条件是否过严？    逐个去掉 WHERE 条件再试
4. 关联字段是否匹配？    跑第 6 节验证 SQL
5. 是否误用了全 0 字段？  SELECT SUM(<字段>) FROM <表>;
6. 编码格式对不对？      看 reference/codes.md
```

> **绝对不要**在没排查的情况下回答「没有数据」。本库 71% 表是空的，
> 且字段全 0、编码格式特殊的情况很常见。

## 8. 性能约束

| 规则 | 原因 |
|---|---|
| 禁止 `SELECT *` | 有 218/226/254 字段的超宽表 |
| 必须带时间范围 | `POSSellOutDetail` 2692 万行 |
| 避免 `VW_RM_SUBPHKBF` | 9434 万行且 **0 索引**，必然全表扫描 |
| 先用 `TOP` 探查 | 写复杂查询前先 `SELECT TOP 10` 看数据形状 |
| 大结果集加 `TOP n` | 防止误查拖库 |
| 避免 `NOT IN (子查询)` | 改用 `NOT EXISTS` |