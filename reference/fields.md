# 字段速查（跨表通用字段语义）

> **本文档与 MCP 的分工**
> 这里的知识是**数据库注释里没有、MCP 工具也拿不到**的部分（实测逆向得出）。
> 表结构、字段类型、索引、主键 → 请用 MCP 的 `describe_table` / `batch_metadata` 实时查询。
> 字段实际取值 → 请用 `sample_data` / `profile_column` 实时查询。

> 按「同一含义在不同表的字段名」组织，用于跨表查询时快速对照。
> 表级细节请读 `tables/<表名>.md`。

## 1. 关联键

| 语义 | 字段名（各表叫法） | 指向 | 状态 |
|---|---|---|:---:|
| 机构 | `BranchGuid` / `BRANCHGUID` / `SUBBH` | `Organization.Guid`（**机构编码**） | ✅ |
| 主键 | `Guid` / `GUID` / `ID` / `FID` | 表自身 | ✅ |
| 主表引用 | `MAINGUID` / `MainGuid` / `<主表名>Guid` / `<实体>Guid` | 主表 `Guid` | ⚠️ |
| 制单人 | `OperatorGuid` / `OPERATORGUID` | `Operators.Guid` | ✅ |
| 审核人 | `AuditingGuid` / `AUDITINGGUID` | `Operators.Guid` | ✅ |
| 员工 | `EmployeeGuid` / `EMPLOYEEGUID` | `Employees.Guid`（**空表**） | ✅ |
| 部门 | `DepartmentGuid` / `DEPARTMENTGUID` | `Departments.Guid`（**空表**） | ✅ |
| 仓库 | `WarehouseGuid` / `StockID` / `STOCKID` | `SUBWAREHOUSE.GUID` | ⚠️ |
| 客户 | `CustomerGuid` / `CUSTOMGUID` | `GL_CUSTOM.Guid` | ⚠️ |
| 供应商 | `SupplierGuid` / `SUPPLIERCODE` | `GL_SUPER.Guid` | ⚠️ |
| 商品 | `MaterielGuid` / `MATERIELGUID` | `ORGANIZATIONMATERIELINFO.MATERIELGUID` | ⚠️ |
| 单号 | `DH` / `BillNo` / `BILLNO` / `ORDERNO` | 业务编号 | ✅ |

## 2. 数量类

| 语义 | 字段名 | 说明 | 状态 |
|---|---|---|:---:|
| 基本数量 | `SingleQuantity` | 新系统标准数量 | ✅ |
| 辅助数量 | `AuxQuantity` | 辅助单位 | ✅ |
| 件数 | `FCount` | 件数 | ✅ |
| 数量（拼音） | `SL` | 老系统数量 | ✅ |
| 中包装数量 | `ZZSL` | 中包装 | ⚠️ |
| 库存数量 | `KCSL` / `CURRNETSTOCK` | 库存 | ⚠️ |
| 退货数量 | `THSL` / `RTVQuantityTotal` | 退货 | ⚠️ |
| 数量（英文表） | `Quantity` / `QUANTITY` | 订单/采购数量 | ⚠️ |

## 3. 金额类（口径敏感）

| 语义 | 字段名 | 可靠性 |
|---|---|:---:|
| 含税金额（明细） | `POSSellOutDetail.AmountTax` | ✅ **销售金额用这个** |
| 单据金额（主表） | `POSSellOut.Amount` | ⚠️ OMS 单为 0 |
| 零售金额 | `POSSellOut.RetailAmount` | ❌ **全表为 0** |
| 利润金额 | `POSSellOut.ProfitAmount` | ❌ **全表为 0** |
| 成本金额 | `POSSellOutDetail.COSTAMOUNT` | ❌ **全表为 0** |
| 含税单价 | `UnitPriceTax` | ✅ |
| 折后价 | `DiscountPrice` | ✅ |
| 成本单价 | `COSTPRICE` | ✅ |
| 金额（拼音） | `JE` | ⚠️ 老系统 |
| 价税合计（拼音） | `JSHJ` | ⚠️ 老系统 |
| 单价（拼音） | `DJ` / `SJ` | ⚠️ 老系统（DJ=单价，SJ=实际售价） |
| 折扣率 | `DiscountRate` / `ZK` | ⚠️ |

## 4. 时间类

| 语义 | 字段名 | 状态 |
|---|---|:---:|
| 单据日期 | `BillDate` / `BILLDATE` | ✅ **时间维度用这个** |
| 单据时间 | `BillTime` / `BILLTIME` | ✅ |
| 开单日期 | `KDRQ` | ✅ 老系统 |
| 创建时间 | `CreateDate` / `CREATEDATE` | ✅ |
| 更新时间 | `UpdateDate` / `UPDATEDATE` | ✅ |
| 审核日期 | `AuditingDate` / `AUDITINGDATE` | ✅ |
| 业务日期 | `TRANDATE` / `trandate` | ⚠️ |
| 会计年度 | `FYEAR` / `FYear` | ⚠️ |
| 会计期间 | `FPERIOD` / `FPeriod` | ⚠️ |

## 5. 状态类（bit）

| 语义 | 字段名 | 状态 |
|---|---|:---:|
| 已审核 | `IsAuditing` / `ISAUDITING` | ✅ |
| 已过账 | `IsTran` / `ISTRAN` | ✅ |
| 已关闭 | `IsClose` / `ISCLOSE` | ✅ |
| 已禁用 | `IsForbidden` / `ISFORBIDDEN` | ✅ |
| 已删除 | `FDeleted` / `FDELETE` | ⚠️ 非全表通用 |
| 停售 | `IsStopSell` / `ISSTOPSELL` | ✅ |
| 停采 | `IsStopStock` / `ISSTOPSTOCK` | ✅ |
| 赠品 | `IsGift` / `ISGIFT` | ⚠️ |
| 挂单 | `IsSuspend` | ✅ |

## 6. 商品相关

| 语义 | 字段名 | 状态 |
|---|---|:---:|
| 商品编码 | `MATERIELCODE` / `MaterielCode` | ✅ |
| 商品GUID | `MATERIELGUID` / `MaterielGuid` | ✅ |
| 货号 | `HH` | ⚠️ 老系统商品标识 |
| 统计编号 | `TJBH` | ⚠️ |
| 品名 | `PM` / `Name` | ⚠️ |
| 规格 | `GG` | ✅ |
| 单位 | `DW` / `MeasureUnitGuid` | ✅ |
| 批号 | `PH` / `PH1`~`PH3` / `BatchNo` / `BATCHNUMBER` | ✅ |
| 有效期 | `YXQ` / `ValidDate` | ✅ |
| 生产日期 | `SCRQ` | ✅ |
| 零售价 | `RETAILPRICE` / `LSJ` | ✅ |
| 批发价 | `TRADEPRICE` / `PFJ` | ✅ |
| 会员价 | `MEMBERPRICE` | ✅ |
| 税率 | `TAXRATE` | ✅ |

## 7. 其他高频字段

| 语义 | 字段名 |
|---|---|
| 备注 | `Notes` / `NOTES` / `BZ` / `Remark` |
| 单据编号 | `BillNo` / `BILLNO` |
| POS 机名 | `POSName` |
| 班次 | `WorkShiftID` |
| 明细行号 | `DetailNo` / `DETAILNO` / `XH` |
| 助记码 | `ZJM` / `HelpCode` |
| 制单人姓名 | 需 JOIN `Operators` 取 `Name` |