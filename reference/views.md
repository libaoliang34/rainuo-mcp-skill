# 视图与结构对象清单

> **本文档回答 MCP 拿不到的信息**：视图/函数是什么、能不能用、有没有数据。
>
> MCP 的 `describe_table` 对视图同样有效（返回 `type: "view"`），
> 但**不告诉你这个视图是干什么的、有没有数据**——那需要实测。

## 0. 关键事实

| 项 | 值 | 说明 |
|---|---:|---|
| 视图总数 | **83** | 全部在 `dbo` schema |
| 内联表值函数 | 39 | 见 `sql-generation.md` |
| 存储过程 | **0** | 本库无存储过程 |
| 物理外键 | **1** | 自引用，业务关联全靠约定 |

> **账号限制**：`AI_read` 无 `VIEW DEFINITION` 权限，`OBJECT_DEFINITION()` 返回 NULL。
> 所以**看不到视图源码**，只能靠列名、命名规律和抽样数据推断用途。

## 1. 实测可用的大视图

这些视图已被实测确认有大量数据，可作为查询入口：

| 视图 | 行数 | 说明 |
|---|---:|---|
| `VW_RM_SUBPHKBF` | **94,345,060** | 配货报表视图，行数极大，必加时间/门店过滤 |

> 用前务必 `sample_data(table="VW_RM_SUBPHKBF", limit=2)` 确认字段后再写 SQL。

## 2. 视图分类清单

### 其他视图（40 个）

| `DataBillItem` | `MsgOperatorGroupMember` | `RKYSZK` |
|---|---|---|
| `VWBATCHBALANCE` | `VWDEALGOODSPLAN` | `VWFH` |
| `VWFHHEAD` | `VWFHHeadPrint` | `VWFHPrint` |
| `VWFHSTOCK` | `VWHY` | `VWMD` |
| `VWORGPROFILE` | `VWPHKCKALL` | `VWPHKCKSingle` |
| `VWRK` | `VWRKPrint` | `VWSP` |
| `VWSPEEDFH` | `VWSPZHCX` | `VWSUPERPICSET` |
| `VWSaleAnalyse_ZuHe` | `VWSellAuditing` | `VWYSDPrint` |
| `VWZY` | `VWt_Task_Detail` | `Vwfhdzk_Detail` |
| `YN_MOBILE_SUBBH_HH_HZ_TMP` | `YN_MOBILE_SUBBH_HZ_TMP` | `YN_MOBILE_SUBBH_MLQJ_VIEW` |
| `YN_MOBILE_SUBBH_SJD_TMP` | `YN_MOBILE_SUBBH_SJD_VIEW` | `YN_MOBILE_SUBBH_XSR_HZ_TMP` |
| `YN_MOBILE_SUBBH_ZFFS_HZ_TMP` | `vwphk` | `vwproperty` |
| `vwsale` | `vwstockstateinfo` | `vwysd` |
| `vwywbalance` |

### 业务视图（31 个）

| `VW_CBJ` | `VW_CKFHD` | `VW_GL_CUSTOM` |
|---|---|---|
| `VW_GL_CUSTOM_ALL` | `VW_GP_IN` | `VW_GP_OUT` |
| `VW_GP_PHK` | `VW_JJ` | `VW_MERGEPHK` |
| `VW_OtherMenuSubFunction` | `VW_OtherMenuSubSystem` | `VW_OtherMenuTemplateDetail` |
| `VW_OtherRightModel` | `VW_OtherRights` | `VW_PHK` |
| `VW_PHK_PH` | `VW_QTMXK_DETAIL` | `VW_RKD` |
| `VW_RKDZK` | `VW_RKDZK_HH` | `VW_RKDZK_LB` |
| `VW_RKYSD` | `VW_RKYSD_DETAIL` | `VW_SPECIAL_MATERIAL` |
| `VW_SUPBALITEMRELATION` | `VW_SYSMODEL` | `VW_XHJS` |
| `VW_YWKC` | `VW_ZKC` | `vw_StockSubID` |
| `vw_gysywy` |

### RM 报表（视图）（12 个）

| `VW_RM_GL_CUSTOM` | `VW_RM_GL_DEPT` | `VW_RM_GL_HY` |
|---|---|---|
| `VW_RM_GL_RYK` | `VW_RM_GL_STOCK` | `VW_RM_GL_SUPER` |
| `VW_RM_ORGANIZATIONMATERIELINFO` | `VW_RM_PHK` | `VW_RM_SUBPHK` |
| `VW_RM_SUBYWK` | `VW_RM_YWBALANCE` | `VW_RM_YW_KCK` |

## 3. 使用建议

### 什么时候用视图，什么时候直接查表

| 场景 | 建议 | 理由 |
|---|---|---|
| 要「报表式」的现成汇总 | 先用视图 | 视图可能已经算好了口径 |
| 需要精确控制口径 | **直接查表** | 视图口径未知（读不到源码） |
| 做性能敏感的大查询 | **直接查表** | 视图可能嵌套多层，无法优化 |
| 不确定视图有没有数据 | `sample_data` 先看 | 大量视图可能是空壳 |

### 验证视图的固定流程

```python
# 1. 确认视图存在并看列
describe_table(name="VW_RM_SUBPHKBF")

# 2. 抽样看数据长什么样
sample_data(table="VW_RM_SUBPHKBF", limit=2)

# 3. 算行数（视图行数元数据不可靠，要实测）
run_readonly_query(sql="SELECT COUNT_BIG(*) FROM VW_RM_SUBPHKBF", timeoutSeconds=240)
```

### 不要做的事

- ❌ 假设视图的字段含义（读不到源码，命名可能误导）
- ❌ 在视图上做多表 JOIN 聚合（无法判断是否已聚合过，会重复计数）
- ❌ 把视图当「官方口径」（雨诺的视图没有文档，口径需实测）

## 4. 相关：内联表值函数

本库有 **39 个内联表值函数**（`IF`/`TF` 类型），用法类似视图：

```sql
SELECT * FROM dbo.<函数名>(参数)   -- 不是 SELECT * FROM <表>
```

查函数清单：
```python
find_objects(keyword="", objectTypes=["function"], limit=50)
```

> 注意：函数**必须传参**，且 `AI_read` 读不到函数签名，
> 需要先用 `describe_table` 或 `find_objects` 确认参数。
