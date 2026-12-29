# 编码与状态取值规则

> **本文档与 MCP 的分工**
> 这里的知识是**数据库注释里没有、MCP 工具也拿不到**的部分（实测逆向得出）。
> 表结构、字段类型、索引、主键 → 请用 MCP 的 `describe_table` / `batch_metadata` 实时查询。
> 字段实际取值 → 请用 `sample_data` / `profile_column` 实时查询。

> 只收录**实测确认**的编码。未确认的标 ❓。

## 0. 主键与唯一键规则（写 SQL 前必读）

### 0.1 本库主键情况特殊：1438 张表有 PK 约束，681 张没有

| 情况 | 表数 | 说明 |
|---|---:|---|
| 有 PRIMARY KEY 约束 | 1438 | 可放心用于 `COUNT(DISTINCT 主键)` 去重 |
| 无 PK 约束但有唯一索引 | 24 | 唯一索引可当主键用（但 `is_primary_key=0`） |
| 完全无唯一约束 | 657 | 去重无保证 |

### 0.2 核心表主键实况（**易错，已核实**）

| 表 | PK 约束 | 唯一键 | 去重应用哪列 |
|---|---|---|---|
| `POSSellOut` | ✅ `Guid` | PK(Guid) | `Guid` |
| `POSSellOutDetail` | ✅ `Guid` | PK(Guid) | `Guid` |
| `ONLINE_ORDER` | ✅ `GUID` | PK(GUID) | `GUID` |
| `JS_ORDER` | ✅ `GUID` | PK(GUID) | `GUID` |
| `Operators` | ✅ `Guid` | PK(Guid) + UQ(Code) | `Guid` |
| `GL_CUSTOM` | ✅ `Guid` | PK(Guid) + UQ(TJBH) | `Guid` |
| `SUBWAREHOUSE` | ✅ `GUID` | PK(GUID) + UQ(CODE+SUBBH) | `GUID` |
| **`Organization`** | ❌ **无 PK** | 仅 UQ(**Code**) | **`Code`**（不是 Guid！） |
| **`SUBFHD`** | ❌ **无 PK** | UQ(**DH+SUBBH**) | **`DH`+`SUBBH`**（`FID` 是自增列但非主键） |
| **`SUBPHK`** | ❌ **无 PK** | UQ(GUID) + UQ(SUBBH+DH+HH+PH+STOCKID) | `GUID`（有唯一索引，可用） |
| **`SUBRKD`** | ❌ **无 PK** | UQ(**SUBBH+RKDH**) | **`SUBBH`+`RKDH`**（`ID` 非主键非自增） |
| `FHDZK` | ✅ `DH` | PK(DH) | `DH` |
| `STOCKBALANCE` | ✅ `HH+BRANCHGUID` | PK | 复合键两列都用 |
| `SUBDFKFS` | ✅ `SUBBH+XHLSH+FKFSID` | PK | 复合键三列都用 |

### 0.3 ⚠️ 两条最关键的结论

**① `Organization` 没有主键，`Guid` 甚至没有索引**

```sql
-- 正确：用 Code 去重（Code 有唯一索引）
SELECT COUNT(DISTINCT Code) FROM Organization;

-- ❌ 风险：Guid 无唯一约束，去重结果不确定
SELECT COUNT(DISTINCT Guid) FROM Organization;
```

**② 老系统表（SUBFHD/SUBPHK/SUBRKD）没有主键**

| 表 | 直觉上以为的 PK | 实际情况 |
|---|---|---|
| `SUBFHD` | `FID`（自增） | 自增但**不是主键**；唯一键是 `DH+SUBBH` |
| `SUBRKD` | `ID` | **非主键、非自增**；唯一键是 `SUBBH+RKDH` |
| `SUBPHK` | `GUID` | 有唯一索引（`IX_SUBPHK`），无 PK 约束 |

**→ 这才是该几表「按单号关联必须带门店」的根本原因。**

## 1. 机构编码（`Organization.Guid`）

### 1.1 ✅ 编码格式（实测）

| 项 | 值 |
|---|---|
| 字段名 | `Organization.Guid`（名字误导，**不是 GUID**） |
| 类型 | `varchar(50)` |
| 实际长度 | ≤ 8 字符（1640/1641 行） |
| 取值样例 | `00`、`0001`、`0345`、`0068`、`2075`、`浙1002` |
| 机构总数 | 1641 |

```sql
-- 查看全部机构
SELECT Guid AS 机构编码, Code, Name, ParentGuid, IsLeaf, IsForbidden
FROM Organization
ORDER BY Guid;
```

### 1.2 结构化编码

| 字段 | 说明 |
|---|---|
| `Guid` | 机构编码（被全库 426 张表的 `BRANCHGUID` 引用） |
| `Code` | 机构编码（与 Guid 同一套体系） |
| `Name` | 机构名称 |
| `ParentGuid` | 上级机构编码（构成机构树） |
| `IsLeaf` | 是否末级（末级通常是具体门店） |
| `IsForbidden` | 是否禁用（**统计时应过滤 `IsForbidden = 0`**） |

> ⚠️ 机构树深度、`IsLeaf=1` 是否为门店等结构细节**待验证**。

## 2. 单据类型与编号规则

### 2.1 ✅ `POSSellOut.Guid` 前缀含义（实测）

| Guid 前缀 | 含义 | 行数 | 特征 |
|---|---:|---|
| `OMS_` | 线上订单管理系统同步单 | 8,119,303 | **主表 `Amount` 恒为 0** |
| UUID 格式（如 `00066c96-…`） | 普通 POS/门店单 | 3,204,571 | 主表 `Amount` 有值 |

> 判定 SQL：`GuiD LIKE 'OMS[_]%'`

### 2.2 ✅ `BillNo` 编号规则（实测）

| 前缀/后缀 | 含义 | 示例 |
|---|---|---|
| `JS` | 单号前缀 | `JS484564605` |
| `_TH` 后缀 | **退货单** | `JS484528443_TH` |
| 纯数字 | 线上平台订单号 | `302425630656416434` |

| 统计 | 数量 |
|---|---:|
| `BillNo LIKE '%_TH%'` 的行 | 383,275 |

### 2.3 ❓ `BillType` 取值

`POSSellOut.BillType` 存在但**具体枚举值未分析**（连接中断）。
使用前先执行：`SELECT BillType, COUNT(*) FROM POSSellOut GROUP BY BillType;`

## 3. 退换货原因 `ReturnReason`

### 3.1 ✅ 格式：`编码$自由文本`

| 实测取值 | 出现次数 |
|---|---:|
| `01补发$` | 847 |
| `02换货$` | 626 |
| `03退款$刷单` | 578 |
| `03退款$` | 334 |
| `04其他$补单` | 207 |
| `02换货$下错单` | 191 |
| `换货$下错单` | 19（无编码，只有文本） |

### 3.2 ✅ 编码含义

| 编码 | 含义 |
|---|---|
| `01` | 补发 |
| `02` | 换货 |
| `03` | 退款 |
| `04` | 其他 |

> `$` 之后是客服手填备注，**不能用于精确匹配**（文本五花八门）。
> 部分记录连编码都没有（如 `换货$下错单`）。

### 3.3 正确取编码的 SQL

```sql
SELECT
    LEFT(ReturnReason, CHARINDEX('$', ReturnReason + '$') - 1) AS 退换货编码,
    COUNT(*) AS 单数
FROM POSSellOut
WHERE ReturnReason IS NOT NULL AND ReturnReason <> ''
GROUP BY LEFT(ReturnReason, CHARINDEX('$', ReturnReason + '$') - 1);
```

### 3.4 ⚠️ 注意

有 `ReturnReason` 的 7,512 张单据**金额全部为 0**。
说明这个字段记录的是**退换货工单/售后原因**，不是金额冲减依据。
真正的金额冲减靠明细负数行。

## 4. 布尔状态字段（`bit` 型）

所有 `Is*` 字段为 `bit`：`1`=是，`0`=否。**本库没有 NULL 值**（实测），但写 SQL 仍建议 `ISNULL(x,0)` 兜底。

### 4.1 ✅ `POSSellOut` 状态字段实测分布

| 字段 | =1 的单据 | 含义 |
|---|---:|---|
| `IsAuditing` | 11,284,318 | 已审核 |
| `IsTran` | 11,284,313 | 已过账 |
| `IsPOSClose` | 11,284,313 | POS 已日结 |
| `IsSuspend` | 5 | 挂单（几乎不用） |

### 4.2 通用状态字段语义

| 字段模式 | 含义 | 可信度 |
|---|---|:---:|
| `IsAuditing` / `ISAUDITING` | 是否已审核 | ✅ |
| `IsTran` / `ISTRAN` | 是否已过账/处理 | ✅ |
| `IsClose` / `ISCLOSE` | 是否已关闭 | ✅ |
| `IsForbidden` / `ISFORBIDDEN` | 是否禁用（**主数据必过滤**） | ✅ |
| `FDeleted` / `FDELETE` | 是否已删除 | ⚠️ |
| `IsStopSell` / `ISSTOPSELL` | 是否停售 | ✅ |
| `IsStopStock` / `ISSTOPSTOCK` | 是否停采 | ✅ |
| `IsGift` / `ISGIFT` | 是否赠品 | ⚠️ |

> ⚠️ 「已删除」在本库无统一规范（`FDeleted` 只在少数表存在）。
> 统计时**不能默认排除**已删除，需先查该表是否有删除标记字段。

## 5. 商品编码体系

| 字段 | 所在表 | 说明 | 状态 |
|---|---|---|---|
| `MATERIELCODE` | `ORGANIZATIONMATERIELINFO` | 商品编码（业务主键） | ✅ |
| `MATERIELGUID` | `ORGANIZATIONMATERIELINFO` | 商品 GUID | ✅ |
| `MaterielGuid` | `POSSellOutDetail` 等 | 指向 `MATERIELGUID` | ⚠️ 大小写不同 |
| `HH` | `SUBPHK`/`FHDZK`/`STOCKBALANCE` 等 | **货号**（老系统商品标识） | ⚠️ |
| `TJBH` | 多表 | 统计编号 | ⚠️ |
| `PH` / `PH1`~`PH3` | 多表 | **批号** | ✅ |
| `YXQ` / `ValidDate` | 多表 | 有效期 | ✅ |

> ⚠️ **商品有三种标识：`MATERIELCODE`、`HH`（货号）、`TJBH`（统计编号）。**
> 它们之间如何映射、哪个是唯一业务主键，**尚未验证**。
> 跨表按商品关联时，优先用 `MATERIELGUID`/`MaterielGuid`。

## 6. 人员编码

| 表 | 主键 | 说明 | 状态 |
|---|---|---|---|
| `Operators` | `Guid` | 操作员/营业员（1173 行，被 848 处引用） | ✅ |
| `Employees` | `Guid` | 员工（**0 行，空表**） | ✅ |
| `Departments` | `Guid` | 部门（**0 行，空表**） | ✅ |

> ⚠️ **`Employees` 和 `Departments` 都是空表**，但被引用 150/98 次。
> 业务表里的 `EmployeeGuid` / `DepartmentGuid` **关联不到任何数据**。
> 若用户问「按营业员统计」，只能用 `Operators`（通过 `OperatorGuid`）。

## 7. 客户与供应商编码

| 表 | 主键格式 | 行数 | 说明 |
|---|---|---:|---|
| `GL_CUSTOM` | 真 36 位 GUID | 1,793 | 客户档案，226 字段，`MC`=名称 |
| `GL_SUPER` | 真 36 位 GUID | **92** | 供应商档案，仅 92 行有数据 |

> ⚠️ `GL_SUPER` 只有 92 行，但 `SUBPHK` 有 753 万行带 `SUPPLIERCODE`。
> **供应商主数据不完整**，无法从商品行反查供应商名称。

## 8. 仓库编码

| 字段 | 说明 |
||---|---|
| `SUBWAREHOUSE.GUID` | 仓库 GUID（真 36 位） |
| `SUBWAREHOUSE.CODE` | 仓库编码 |
| `SUBWAREHOUSE.NAME` | 仓库名称 |
| `SUBWAREHOUSE.BRANCHGUID` | 所属机构编码 |
| `SUBWAREHOUSE.SUBBH` | 门店编号 |

## 9. 待确认清单

| # | 问题 | 建议确认方式 |
|---|------|-------------|
| 1 | `BillType` 有哪些取值、各代表什么 | `SELECT BillType, COUNT(*) FROM POSSellOut GROUP BY BillType` |
| 2 | `MATERIELCODE` / `HH` / `TJBH` 三者关系 | 抽样比对 |
| 3 | 机构树层级、`IsLeaf=1` 是否都是门店 | 查 `Organization` 树结构 |
| 4 | 会员数据在哪个系统 | 问业务方 |
| 5 | 供应商主数据为何只有 92 行 | 问业务方 |
| 6 | 库存「可用数量」用哪个字段 | 问仓储业务 |
| 7 | 未审核单据是否计入销售额 | 问财务 |