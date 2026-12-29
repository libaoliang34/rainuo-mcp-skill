# 表关联关系字典

> **本文档与 MCP 的分工**
> 这里的知识是**数据库注释里没有、MCP 工具也拿不到**的部分（实测逆向得出）。
> 表结构、字段类型、索引、主键 → 请用 MCP 的 `describe_table` / `batch_metadata` 实时查询。
> 字段实际取值 → 请用 `sample_data` / `profile_column` 实时查询。

> **这是本 Skill 最重要的文档。** 全库只有 1 个物理外键，所有 JOIN 都必须靠这份字典。

## 0. 使用规则（强制）

1. **只允许**使用本文档列出的关联关系。
2. 需要表里没有的关联时 → 先跑匹配率校验，不能猜。
3. ✅ 列的关系已实测验证；⚠️ 列为命名约定推断。
4. 主从表 JOIN 后，**金额只能在一层聚合**，否则重复计算。

## 1. ✅ 已验证关联（可放心使用）

> **「目标键唯一」列决定 JOIN 会不会放大行数**，务必看这一列。

| 源表 | 源字段 | 目标表 | 目标字段 | 匹配率 | 目标键唯一 | 基数 |
|---|---|---|---|---|---|---|
| `POSSellOut` | `BranchGuid` | `Organization` | `Guid` | **100% (579/579)** | ⚠️ **否**（无唯一约束） | N:1 |
| `SUBFHD` | `SUBBH` | `Organization` | `Guid` | **100% (579/579)** | ⚠️ **否**（无唯一约束） | N:1 |
| `ONLINE_ORDER` | `SUBBH` | `Organization` | `Guid` | **100% (467/467)** | ⚠️ **否**（无唯一约束） | N:1 |
| `JS_ORDER` | `SUBBH` | `Organization` | `Guid` | **100% (202/202)** | ⚠️ **否**（无唯一约束） | N:1 |
| `FHDZK` | `BranchGuid` | `Organization` | `Guid` | **100% (86/86)** | ⚠️ **否**（无唯一约束） | N:1 |
| `POSSellOutDetail` | `SellOutGuid` | `POSSellOut` | `Guid` | **99.98%** | ✅ 是（PK） | N:1 |
| `ONLINE_ORDERDETAIL` | `MAINGUID` | `ONLINE_ORDER` | `GUID` | **100.0000%** | ✅ 是（PK） | N:1 |
| `JS_ORDERDETAIL` | `MAINGUID` | `JS_ORDER` | `GUID` | **99.9998%** | ✅ 是（PK） | N:1 |
| `POSSellOutDetail` | `MaterielGuid` | `ORGANIZATIONMATERIELINFO` | `MATERIELCODE` | **99.98% (14244/14247)** | ⚠️ **否**（仅复合键 MATERIELCODE+BRANCHGUID） | N:1 |
| `POSSellOut` | `OperatorGuid` | `Operators` | `Guid` | **99.6% (749/752)** | ✅ 是（PK） | N:1 |
| `POSSellOut` | `CustomerGuid` | `GL_CUSTOM` | `Guid` | ****0%（不可用）**** | ✅ 是（PK） | — |
| `POSSellOut` | `WarehouseGuid` | `SUBWAREHOUSE` | `GUID` | ****0%（不可用）**** | ✅ 是（PK） | — |

### 1.0 ⚠️ 五条必须当心的关联（本轮实测结论）

| 关联 | 实测结论 | 正确做法 |
|---|---|---|
| `POSSellOutDetail.MaterielGuid` → `ORGANIZATIONMATERIELINFO.MATERIELGUID` | **0% 匹配**（该列存的是商品编码不是GUID） | 必须写 `m.MATERIELCODE = d.MaterielGuid`（**实测 99.98%**） |
| `POSSellOut.CustomerGuid` → `GL_CUSTOM.Guid` | **0% 匹配**，且该列 1128 万个值只出现 1 次 | **不存在可用关联**；本库无法做客户维度分析 |
| `POSSellOut.WarehouseGuid` → `SUBWAREHOUSE.GUID` | **0% 匹配**，该列全表仅一个值 `'1'` | 仓库维度改用 `BranchGuid` |
| `SUBPHK.DH` → `SUBFHD.DH` | **0% 匹配**（`SUBPHK.DH` 存 GUID/单号，`SUBFHD.DH` 是纯数字） | **两表不是主从关系**，禁止 JOIN |
| `POSSellOut.BranchGuid` → `Organization.Guid` | ✅ **100% 匹配**；`Guid` 实测唯一（1641=1641） | 可安全 INNER JOIN（仅 1641 行，无索引影响可忽略） |

**本轮实测推翻了两条旧结论：**

1. 旧版说 `Organization.Guid` "无唯一约束、可能放大行数" → 实测**唯一**，只是没有索引，不会放大。
2. 旧版说 `SUBPHK` 是 `SUBFHD` 的明细表 → 实测**两者无关联**，`DH` 格式完全不同。

### 1.1 最关键的一条：机构维度

```sql
-- 所有业务表都能这样挂上机构名
INNER JOIN Organization o ON o.Guid = <业务表>.BranchGuid   -- 新系统表
INNER JOIN Organization o ON o.Guid = <业务表>.SUBBH        -- 老系统表(SUBFHD/SUBPHK/SUBRKD)
```

**已验证 100% 匹配的表**：`POSSellOut`(579) / `SUBFHD`(579) / `ONLINE_ORDER`(467) / `JS_ORDER`(202) / `FHDZK`(86)

原因：`Organization.Guid` 存的是 4 位机构编码（`0001`/`0345`/`浙1002`），
而业务表 `BranchGuid`/`SUBBH` 存的是同一套编码。**不是标准 GUID 对 GUID**。

### 1.2 零售销售主从表

```sql
FROM POSSellOutDetail d
INNER JOIN POSSellOut h ON h.Guid = d.SellOutGuid
```

| 指标 | 值 |
|---|---|
| 明细行数 | 26,919,375 |
| 能匹配主表 | 26,913,988（**99.98%**） |
| 孤儿明细 | 5,210 行（2093 个主表已不存在的引用） |
| 无明细的主表 | 319 张 |

> 99.98% 足够高可以直接 INNER JOIN；若需绝对完整（如审计场景）用 LEFT JOIN。

## 2. ⚠️ 命名约定推断（使用前建议校验）

| 源表 | 源字段 | 目标表 | 目标字段 | 依据 | 备注 |
|---|---|---|---|---|---|
| `SUBPHK` | `SUBBH` | `Organization` | `Guid` | 命名约定 | 注意：SUBPHK 与 SUBFHD 无主从关系 |

### 2.1 校验这些关联的 SQL 模板

```sql
-- 通用匹配率校验：把待验证关系跑一遍，matched/distinct_vals 应接近 1
SELECT
    (SELECT COUNT(DISTINCT <源字段>) FROM <源表> WHERE <源字段> <> '') AS distinct_vals,
    (SELECT COUNT(*) FROM (
        SELECT DISTINCT <源字段> AS v FROM <源表> WHERE <源字段> <> ''
     ) x WHERE EXISTS (SELECT 1 FROM <目标表> t WHERE t.<目标字段> = x.v)) AS matched;
```

> 参考：前次实测中，`Organization` 相关的 5 组关联全部 100% 匹配，
> 说明这套系统的命名约定**相当可靠**。但仍需逐条验证后再用于生产统计。

## 3. 主从表全清单（命名模式）

本库主从表采用三种命名模式，识别方法：

| 模式 | 明细表外键列名 | 占比 | 示例 |
|---|---|---:|---|
| A. `<主表名>Guid` | 与主表名一致 + Guid | 最多 | `StockOrderFormDetail.StockOrderFormGuid` |
| B. `<实体名>Guid` | 去掉前缀的实体名 | 次之 | `POSSellOutDetail.SellOutGuid`、`SubStockTakingDetail.STOCKTAKINGGUID` |
| C. `MAINGUID` | 通用名 | 较少 | `ONLINE_ORDERDETAIL.MAINGUID`、`JS_ORDERDETAIL.MAINGUID` |
| D. 业务单号 | `DH` / `LSH` | 仅老系统 | `CBTZDZKMX.LSH` → `CBTZDZK.LSH` |

**判定规则**：拿到一张 `*Detail`/`*MX`/`*D` 表，先看它有没有上面 4 种外键列，
有就能定位到主表；都没有说明它是独立表或结构不规范。

> 完整的 304 组主从表配对见项目根目录 `_master_detail_pairs.csv`。

## 4. 流程图：核心业务链路

```mermaid
graph TD
    ORG[Organization<br/>机构编码] --> POS[POSSellOut<br/>零售销售单]
    POS --> POSD[POSSellOutDetail<br/>销售明细]
    ORG --> SFHD[SUBFHD<br/>门店发货头]
    SFHD --> SPHK[SUBPHK<br/>配货明细]
    SRKD[SUBRKD<br/>门店入库] --> SFHD
    POSD --> MAT[ORGANIZATIONMATERIELINFO<br/>机构-商品]
    ORG --> MAT
    OO[ONLINE_ORDER<br/>线上订单] --> OOD[ONLINE_ORDERDETAIL]
    OO --> JS[JS_ORDER<br/>三方订单]
    JS --> JSD[JS_ORDERDETAIL]
    POS --> OP[Operators<br/>操作员]
    POS --> CUS[GL_CUSTOM<br/>客户]
    style POS fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    style POSD fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
```

> ✅ 实线关系为已验证；线上订单/三方订单链路为 ⚠️ 命名约定推断。