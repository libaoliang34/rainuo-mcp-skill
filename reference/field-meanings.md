# 字段中文含义（实测逆向）

> **本文档存的是 MCP 拿不到的东西**
>
> `describe_table` 会告诉你 `MaterielGuid` 是 `varchar(50)`、可空，
> 但**不会**告诉你它存的是「商品编码」而不是 GUID。
> 这个库建库时几乎没写 `MS_Description`（`POSSellOut` 91 列 0 条注释），
> 以下 **990 条**含义全部来自实测逆向：抽样看值、跑匹配率、交叉验证。
>
> **使用方式**：先用 `describe_table` 拿结构，再用本文档查含义。

## 阅读说明

| 标记 | 含义 |
|---|---|
| ✅ | 已实测验证 |
| ⚠️ | 有陷阱，必须注意 |
| ❌ | 不可用（空表/全空列/0 匹配） |

## 零售销售（POS）

### `POSSellOut`

| 字段 | 类型 | 含义 |
|---|---|---|
| `Guid` | varchar(50) | 主键。`OMS_` 前缀=线上同步单（主表金额恒为0） |
| `BranchGuid` | varchar(50) | 机构编码 → Organization.Guid（实测 579/579 匹配） |
| `BillType` | varchar(50) | 单据类型 |
| `BillNo` | varchar(50) | 单据编号；带 `_TH` 后缀为退货单 |
| `BillDate` | datetime | 单据日期（统计时间维度） |
| `BillTime` | datetime | 单据时间 |
| `OriginalNo` | varchar(50) | 原始单号（被退货/冲红引用的原单） |
| `OriginalDate` | datetime | 原始单据日期 |
| `SellOutType` | varchar(50) | 销售出库类型 |
| `CustomerGuid` | varchar(50) | ⚠️ 不是客户号：实测与所有客户表 0 匹配，1133 万行中 1128 万个值只出现 1 次，疑似外部系统ID。本库无法做客户维度分析 |
| `EmployeeGuid` | varchar(50) | 营业员GUID |
| `DepartmentGuid` | varchar(50) | 部门GUID（→ Departments） |
| `WarehouseGuid` | varchar(50) | ⚠️ 全表仅一个值 "1"，无实际意义；仓库维度请用 BranchGuid |
| `OperatorGuid` | varchar(50) | 制单人 → Operators.Guid（实测 99.6% 匹配，3 个孤儿值） |
| `MemberGuid` | varchar(50) | ⚠️ 全表为空，不可用 |
| `SettleGuid` | varchar(50) | 结算方式GUID |
| `POSName` | varchar(50) | POS机名称 |
| `WorkShiftID` | varchar(50) | 班次ID |
| `IsSuspend` | bit | 是否挂单 |
| `IsPOSClose` | bit | 是否POS日结 |
| `IsTran` | bit | 是否已过账 |
| `IsAuditing` | bit | 是否已审核（实测 1128万已审 / 3.9万未审） |
| `IsChalk` | bit | 是否已对账 |
| `IsChecked` | bit | 是否已盘点 |
| `FCash` | decimal(18,2) | 现金收款 |
| `FChange` | decimal(18,2) | 找零 |
| `Notes` | varchar(100) | 备注 |
| `BonusPointValue` | decimal(18,4) | 赠送积分值 |
| `Amount` | decimal(18,4) | 单据金额。仅普通POS单有效，OMS单恒为0；统计须用明细 AmountTax |
| `RetailAmount` | decimal(18,4) | 零售金额（实测全表为 0，禁止使用） |
| `ProfitAmount` | decimal(18,4) | 利润金额（实测全表为 0，禁止使用） |
| `IsSaveCard` | bit | 是否保存卡 |
| `AUDITINGGUID` | varchar(50) | 审核人GUID（→ Operators） |
| `AUDITINGDATE` | datetime | 审核日期 |
| `PRINTCOUNT` | int | 打印次数 |
| `PERIOD` | int | 期间 |
| `FYEAR` | int | 会计年度 |
| `RECEIVEDATE` | datetime | 收货日期 |
| `BALANCETYPEGUID` | varchar(50) | 结算类型GUID |
| `CHALKDATE` | datetime | 对账日期 |
| `CHALKGUID` | varchar(50) | 对账人GUID |
| `INTEGRALVALUE` | decimal(18,2) | 积分值 |
| `CustomerInfo` | varchar(50) | 客户信息 |
| `ISIMPORT` | smallint | 是否导入 |
| `ISYL` | smallint | 是否医保 |
| `ISYB` | smallint | 是否医保 |
| `PersonName` | varchar(100) | 人员姓名 |
| `IDCardNo` | varchar(100) | 身份证号 |
| `ISYL1` | smallint | 是否医保1 |
| `PAZFBILLNO` | varchar(50) | 平安支付交易单号 |
| `PAZFCARDNO` | varchar(50) | 平安支付卡号 |
| `PAZFAMOUNT` | decimal(18,4) | 平安支付支付金额 |
| `ISHYQB` | smallint | 是否会员券包 |
| `ISZFB` | smallint | 是否支付宝 |
| `ISWXZF` | smallint | 是否微信支付 |
| `PharmacistName` | varchar(50) | 药师姓名（处方审核） |
| `ZFBBILLNO` | varchar(50) | 支付宝交易单号 |
| `ZFBCARDNO` | varchar(50) | 支付宝卡号 |
| `ZFBAMOUNT` | decimal(18,4) | 支付宝支付金额 |
| `WXZFBILLNO` | varchar(50) | 微信支付交易单号 |
| `WXZFCARDNO` | varchar(50) | 微信支付卡号 |
| `WXZFAMOUNT` | decimal(18,4) | 微信支付支付金额 |
| `AuditingName` | varchar(50) | 审核人姓名 |
| `Address` | varchar(200) | 地址 |
| `Tele` | varchar(50) | 电话 |
| `CLName` | varchar(50) | 客户/会员姓名 |
| `DoctorCode` | varchar(50) | 医生编码 |
| `DoctorName` | varchar(50) | 医生姓名 |
| `PatientName` | varchar(50) | 患者姓名 |
| `IsYFB` | smallint | 是否云闪付 |
| `YFBBILLNO` | varchar(50) | 云闪付交易单号 |
| `YFBCARDNO` | varchar(50) | 云闪付卡号 |
| `YFBAMOUNT` | decimal(18,4) | 云闪付支付金额 |
| `ISYLK` | smallint | 是否医疗卡 |
| `YLKBILLNO` | varchar(50) | 医疗卡交易单号 |
| `YLKCARDNO` | varchar(50) | 医疗卡卡号 |
| `YLKAMOUNT` | decimal(18,4) | 医疗卡支付金额 |
| `ISTKK` | smallint | 是否退卡卡 |
| `TKKBILLNO` | varchar(50) | 退卡卡交易单号 |
| `TKKCARDNO` | varchar(50) | 退卡卡卡号 |
| `TKKAMOUNT` | decimal(18,4) | 退卡卡支付金额 |
| `c_Temp1` | varchar(50) | 客户临时字段1 |
| `c_Temp2` | varchar(50) | 客户临时字段2 |
| `c_Temp3` | varchar(50) | 客户临时字段3 |
| `C_TEST1` | varchar(50) | 测试字段1 |
| `C_TEST2` | varchar(50) | 测试字段2 |
| `C_TEST3` | varchar(50) | 测试字段3 |
| `C_TEST4` | decimal(18,6) | 测试字段4 |
| `VIPCODE` | varchar(50) | ⚠️ 全表为空，不可用 |
| `DJLX` | int | 单据类型 |
| `ReturnReason` | varchar(200) | 退换货原因，格式 `编码$备注`；01补发/02换货/03退款/04其他 |

### `POSSellOutDetail`

| 字段 | 类型 | 含义 |
|---|---|---|
| `Guid` | varchar(50) | 全局唯一标识（主键） |
| `SellOutGuid` | varchar(50) | → POSSellOut.Guid（实测 99.98% 匹配） |
| `DetailNo` | varchar(50) | 明细行号 |
| `WarehouseGuid` | varchar(50) | 仓库GUID（→ SUBWAREHOUSE） |
| `MaterielGuid` | varchar(50) | → ORGANIZATIONMATERIELINFO.MATERIELCODE（实测 99.98%）；虽为GUID格式但存的是商品编码 |
| `MeasureUnitGuid` | varchar(50) | 计量单位GUID |
| `EmployeeGuid` | varchar(50) | 员工GUID（→ Employees） |
| `DiscountPrice` | decimal(18,6) | 折后价 |
| `UnitPriceTax` | decimal(18,6) | 含税单价 |
| `DiscountRate` | decimal(18,2) | 折扣率 |
| `AmountTax` | decimal(18,4) | 含税金额，明细级权威金额；负数行为退货冲减 |
| `Coefficient` | decimal(18,10) | 换算系数 |
| `IsTran` | bit | 是否已过账 |
| `Notes` | varchar(2000) | 备注 |
| `AuxQuantity` | decimal(18,6) | 辅助单位数量 |
| `SingleQuantity` | decimal(18,6) | 基本单位数量 |
| `FCount` | int | 件数 |
| `IsAuditing` | bit | 是否已审核 |
| `BatchNo` | varchar(50) | 批号 |
| `BatchNumber` | varchar(50) | 批次号 |
| `ValidDate` | datetime | 有效期至 |
| `POLICYGUID` | varchar(50) | 促销政策GUID |
| `POLICYDETAILGUID` | varchar(50) | 促销政策明细GUID |
| `COURTESYCARDTYPEID` | varchar(50) | 礼遇卡类型ID |
| `COSTPRICE` | decimal(18,6) | 成本单价 |
| `COSTAMOUNT` | decimal(18,4) | 成本金额（实测全表为 0，禁止使用） |
| `BATCHPRICE` | decimal(18,6) | 批次价 |
| `BATCHDATE` | datetime | 批次日期 |
| `BALANCEBASEPRICE` | decimal(18,6) | 结算基价 |
| `APPGUID` | varchar(50) | APP单GUID |
| `APPDETAILGUID` | varchar(50) | APP单明细GUID |
| `NOTALLOWMODIFY` | bit | 禁止修改 |
| `NOTALLOWDELETED` | bit | 禁止删除 |
| `POLICYTYPE` | int | 促销政策类型 |
| `NOINTEGRAL` | smallint | 不计积分 |
| `NoAbate` | bit | 不参与折扣 |
| `integralvalue` | decimal(18,6) | 积分值 |
| `JFMEMBERGUID` | varchar(50) | 积分会员GUID |
| `RightOptCode` | varchar(50) | 权限操作码 |
| `WorkShiftID` | varchar(50) | 班次ID |
| `GG` | varchar(80) | 规格 |
| `DW` | varchar(10) | 单位 |
| `SN` | varchar(4000) | 序列号 |
| `BillTime` | datetime | 单据时间 |
| `RTVQuantityTotal` | decimal(18,6) | 退货总数量 |
| `HANDYHAMOUNT` | decimal(18,6) | 手工调整金额 |
| `ZZSL` | decimal(18,2) | 中包装数量 |
| `PRESJ` | decimal(18,6) | 促销实际价 |
| `PREZK` | decimal(18,6) | 折前折扣 |
| `PREJSHJ` | decimal(18,6) | 促销价税合计 |
| `PRESE` | decimal(18,6) | 促销税额 |
| `PREML` | decimal(18,6) | 促销毛利 |

## 主数据

### `Organization`

| 字段 | 类型 | 含义 |
|---|---|---|
| `Guid` | varchar(50) | 机构编码（不是GUID；取值形如 `00`/`0001`/`0345`/`浙1002`） |
| `Code` | varchar(50) | 机构编码（与 Guid 同一编码体系） |
| `CORRCODE` | varchar(50) | 对照编码 |
| `Name` | nvarchar(50) | 机构名称 |
| `HelpCode` | varchar(50) | 助记码 |
| `FullName` | nvarchar(500) | 全称 |
| `Notes` | nvarchar(100) | 备注 |
| `ParentGuid` | varchar(50) | 上级机构编码（→ Organization.Guid） |
| `IsLeaf` | decimal(10,0) | 是否末级机构 |
| `EnglishName` | varchar(100) | 英文名称 |
| `OtherName` | varchar(100) | 别名 |
| `OrganizationTypeGuid` | varchar(50) | 机构类型GUID |
| `FinanceCode` | varchar(50) | 财务编码 |
| `ChtName` | varchar(50) | 中文名称 |
| `FullCode` | varchar(50) | 全码 |
| `AccountConnString` | varchar(500) | 账号连接串 |
| `IsForbidden` | bit | 是否禁用 |
| `ISDETAIL` | bit | 是否明细 |
| `SUBSELLPRICETYPE` | varchar(50) | 门店销售价格类型 |
| `ISDIRECTNOADDPRICE` | bit | 是否直接不加价 |
| `ISSENDERORGANIZATION` | smallint | 是否发货机构 |
| `SubCommissType` | varchar(50) | 门店提成类型 |
| `Forbiddendate` | datetime | 禁用日期 |
| `Opendate` | datetime | 开业日期 |
| `ForbiddenGuid` | varchar(50) | 禁用操作人GUID |
| `ORGANIZATIONTAXRATE` | bit | 机构税率 |
| `ISACCOUNT` | bit | 是否记账 |
| `SUBTYPE` | varchar(50) | 门店类型 |
| `SUBRANGE` | varchar(100) | 门店范围 |
| `SUBSCALE` | varchar(50) | 门店规模 |
| `COMPETESTATUSTYPE` | varchar(50) | 竞品状态类型 |
| `SELLPRICESTATUSTYPE` | varchar(50) | 销售价状态类型 |
| `MEDINSURANCEANALYSETYPE` | varchar(50) | 医保分析类型 |
| `ADDR` | varchar(200) | 地址 |
| `SUBDESCRIBE` | varchar(200) | 门店描述 |
| `STOREMANAGERNAME` | varchar(50) | 店长姓名 |
| `TEL` | varchar(20) | 电话 |
| `STOREMANAGERBIRTH` | datetime | 店长生日 |
| `STOREMANAGERINAUGURALDAY` | datetime | 店长任职日 |
| `ISHASPIECE` | bit | 是否有件数 |
| `WORKAGE` | decimal(18,2) | 工龄 |
| `ISCITYMEDINSURANCE` | bit | 是否市医保 |
| `ISPROVINCEMEDINSURANCE` | bit | 是否省医保 |
| `ISRAILWAYMEDINSURANCE` | bit | 是否铁路医保 |
| `ENTERPRISEAGE` | decimal(18,2) | 企业年限 |
| `ISCHRONICMEDINSURANCE` | bit | 是否慢病医保 |
| `ISSPECIALMEDINSURANCE` | bit | 是否特门医保 |
| `PLANDAILYSALEAMOUNT` | decimal(18,4) | 计划日销售额 |
| `PLANDAILYGROSSAMOUNT` | decimal(18,4) | 计划日毛利额 |
| `PRESERVEDAILYGROSSAMOUNT` | decimal(18,4) | 保底日毛利额 |
| `YEARSALETARGETAMOUNT` | decimal(18,4) | 年度销售目标额 |
| `YEARGROSSTARGETAMOUNT` | decimal(18,4) | 年度毛利目标额 |
| `YEARGROSSRATETARGET` | decimal(18,4) | 年度毛利率目标 |
| `STOCKMONTHLYTARGET` | decimal(18,4) | 库存月度目标 |
| `YEARFEETARGET` | decimal(18,4) | 年度费用目标 |
| `SUBSKUCHECKQUANTITY` | decimal(18,4) | 门店SKU检查数量 |
| `PERSONNELORGCOUNT` | decimal(18,4) | 人员机构数 |
| `ACTUALMANCOUNT` | decimal(18,4) | 实际人数 |
| `SALECLERKCOUNT` | decimal(18,4) | 营业员人数 |
| `SALEPROMOTERCOUNT` | decimal(18,4) | 促销员人数 |
| `LEASESIGNDATE` | datetime | 租赁签订日期 |
| `LeaseMATURITYDATE` | datetime | 租赁到期日期 |
| `BUILDAREA` | decimal(18,4) | 建筑面积 |
| `BUSINESSAREA` | decimal(18,4) | 营业面积 |
| `AREAUSERATE` | decimal(18,2) | 面积使用率 |
| `STORERENT` | decimal(18,4) | 门店租金 |
| `DAILYRENT` | decimal(18,4) | 日租金 |
| `YEARTOTALRENT` | decimal(18,4) | 年度总租金 |
| `YEARBUSINESSRENT` | decimal(18,4) | 年度经营租金 |
| `PXDEVOTEAIM` | decimal(18,4) | 培训投入目标 |
| `YEARSALEPERHEADAIM` | decimal(18,4) | 年度人均销售目标 |
| `SALECLERKPERAIM` | decimal(18,4) | 营业员人均目标 |
| `SUMMARY` | varchar(200) | 摘要 |
| `isFranchise` | bit | 是否加盟 |
| `PAYSTYLEGROUP` | varchar(400) | 付款方式分组 |
| `PRINTNO` | varchar(100) | 打印次数序号 |
| `ISAUDITING` | smallint | 是否已审核 |
| `AUDITINGDATE` | datetime | 审核日期 |
| `AUDITINGGUID` | varchar(100) | 审核人GUID（→ Operators） |
| `FSTARTYEAR` | int | 起始年度 |
| `FSTARTPERIOD` | int | 起始期间 |
| `FCURRYEAR` | int | 当前年度 |
| `FCURRPERIOD` | int | 当前期间 |
| `FOperationCheck` | bit | 操作校验 |
| `accountdate` | datetime | 记账日期 |
| `accounttime` | varchar(10) | 记账时间 |
| `PHONENO` | varchar(50) | 电话号码 |
| `CONTACTNAME` | varchar(50) | 联系人姓名 |
| `FSEX` | char(1) | 性别 |
| `TELENO` | varchar(50) | 电话号 |
| `CONTACTPOSITION` | varchar(50) | 联系人职务 |
| `MAJORDIRECTION` | varchar(50) | 主营方向 |
| `REGNUMBER` | varchar(50) | 注册号 |
| `BUSINESSMODEL` | varchar(50) | 经营模式 |
| `BUSINESSADDRESS` | varchar(200) | 营业地址 |
| `POSTCODE` | varchar(50) | 邮政编码 |
| `WEBSITE` | varchar(50) | 网址 |
| `ORGINFO` | varchar(500) | 机构信息 |
| `ORGIMAGEPATH` | varchar(200) | 机构图片路径 |
| `REGCAPITAL` | int | 注册资本 |
| `REGPOSITION` | varchar(100) | 注册地址 |
| `REGYEAR` | varchar(50) | 注册年份 |
| `LEGALPERSON` | varchar(50) | 法人代表 |
| `ACCOUNTBANK` | varchar(100) | 开户行 |
| `ACCOUNTNO` | varchar(50) | 账号 |
| `CONTACTINFO` | varchar(200) | 联系信息 |
| `AUDITINGNAME` | varchar(50) | 审核人姓名 |
| `CREATEGUID` | varchar(50) | 创建人GUID |
| `CREATENAME` | varchar(50) | 创建人 |
| `CREATEDATE` | datetime | 创建时间 |
| `UPDATEGUID` | varchar(50) | 更新人GUID |
| `UPDATENAME` | varchar(50) | 更新人 |
| `UPDATEDATE` | datetime | 更新时间 |
| `ISSUPPLIER` | char(1) | 是否供应商 |
| `CONTACTPHONE` | varchar(50) | 联系电话 |
| `FADDRESS` | varchar(100) | 地址 |
| `CLOUDPLATCODE` | varchar(50) | 云平台编码 |
| `CloudEntCode` | varchar(100) | 云端企业编码 |
| `CloudEntKey` | varchar(100) | 云端企业密钥 |
| `TOKEN` | varchar(50) | 令牌 |
| `OPENID` | varchar(50) | 微信OpenID |
| `FUNCTIONNAME` | varchar(50) | 功能名称 |
| `BRANCHACCOUNTINFO` | varchar(1000) | 机构账户信息 |
| `LAT` | decimal(18,6) | 纬度 |
| `LNG` | decimal(18,6) | 经度 |
| `isTelDelivery` | smallint | 是否电话配送 |
| `HLJMedOrgAuto` | varchar(50) | 黑龙江医保机构授权 |
| `FKFSJH` | varchar(50) | 门店支付方式集合 |
| `WXGZH` | varchar(50) | 微信公众号 |
| `CHECKSTOCKSUBBH` | varchar(1000) | 盘点仓库门店编号 |
| `ALLOWDISCOUNTAMOUNT` | decimal(18,2) | 允许折扣金额 |
| `CRMTYPE` | varchar(5) | CRM类型 |
| `ReportConnection` | varchar(500) | 报表连接串 |
| `shopId` | varchar(50) | 店铺ID |
| `ISUSEYB` | smallint | 是否使用医保 |
| `STORE_ID` | varchar(50) | 门店ID |
| `THIRD_ID` | varchar(50) | 第三方ID |
| `JS_ISUP` | smallint | 是否已上传 |
| `MDXZRQ` | varchar(50) | 门店下载日期 |
| `SHOP_ID` | varchar(50) | 店铺ID |
| `jxyjmd` | char(1) | 机修印鉴码 |
| `ISYJSC` | int | 是否一键上传 |
| `UNICODE` | varchar(50) | 编码 |
| `REGIONCODE` | varchar(50) | 区域编码 |
| `LONGITUDE` | varchar(50) | 经度 |
| `LATITUDE` | varchar(50) | 纬度 |

### `ORGANIZATIONMATERIELINFO`

| 字段 | 类型 | 含义 |
|---|---|---|
| `GUID` | varchar(50) | 全局唯一标识（主键） |
| `MATERIELGUID` | varchar(50) | 商品GUID |
| `MATERIELCODE` | varchar(50) | 商品编码（业务主键，价格按此对齐） |
| `RETAILPRICE` | decimal(18,6) | 零售价 |
| `TRADEPRICE` | decimal(18,6) | 批发价 |
| `FACTPRICE` | decimal(18,6) | 实际价 |
| `MEMBERPRICE` | decimal(18,6) | 会员价 |
| `TAXRATE` | decimal(18,6) | 税率(%) |
| `COSTPRICE` | decimal(18,6) | 成本价 |
| `LASTPRICE` | decimal(18,6) | 上次价格 |
| `LASTPURCHASEINDATE` | datetime | 上次进货日期 |
| `LASTSELLDATE` | datetime | 上次销售日期 |
| `BASESELLPRICE` | decimal(18,6) | 基础销售价 |
| `TAKEMONEYINFO` | decimal(18,6) | 收款信息 |
| `UNLINEARITYMATERIEL_TAG` | smallint | 非连锁商品标记 |
| `RETAILNOTABATE_TAG` | smallint | 零售不折扣标记 |
| `FAVOURABLETYPE` | varchar(50) | 优惠政策类型 |
| `RETAILPRICEMANAGETYPE` | varchar(50) | 零售价管理类型 |
| `SENDGOODSNOTSPLIT_TAG` | smallint | 发货不拆零标记 |
| `NOTJOINADDCONSUME_TAG` | smallint | 不参与凑单标记 |
| `NOTJOINMEMBERINTEGRAL_TAG` | smallint | 不参与会员积分标记 |
| `MEMBERMATERIELREBATETYPE` | varchar(50) | 会员商品返利类型 |
| `MEMBERINTEGRALTYPE` | varchar(50) | 会员积分类型 |
| `NOTES` | varchar(200) | 备注 |
| `CREATEDATE` | datetime | 创建时间 |
| `UPDATEDATE` | datetime | 更新时间 |
| `ISSTOPSELL` | smallint | 是否停售 |
| `STOPSELLDATE` | datetime | 停售日期 |
| `STOPSELLGUID` | varchar(50) | 停售操作人GUID |
| `ISSTOPSTOCK` | smallint | 是否停采 |
| `STOPSTOCKDATE` | datetime | 停采日期 |
| `STOPSTOCKGUID` | varchar(50) | 停采操作人GUID |
| `FDELETE` | smallint | 是否已删除 |
| `FDELETEDATE` | datetime | 删除日期 |
| `FDELETEGUID` | varchar(50) | 删除人GUID |
| `OPERATORGUID` | varchar(50) | 制单人GUID（→ Operators，473 张表使用） |
| `BRANCHGUID` | varchar(50) | 机构编码 → Organization.Guid |
| `LIMITDAYS` | int | 限售天数 |
| `MINIMUMDAYS` | int | 最小天数 |
| `HALFQUARTERSALES` | decimal(18,6) | 半年销量 |
| `AVERAGEMONTHLYSALES` | decimal(18,6) | 月均销量 |
| `AVERAGEDAYSALES` | decimal(18,6) | 日均销量 |
| `AVERAGEMOTHLYSTOCK` | decimal(18,6) | 月均库存 |
| `AVERAGEWEEKLYSTOCK` | decimal(18,6) | 周均库存 |
| `FIRSTSTORAGEDATE` | datetime | 首次入库日期 |
| `MINQUANTITY` | decimal(18,6) | 最小库存量 |
| `MAXQUANTITY` | decimal(18,6) | 最大库存量 |
| `CURRNETSTOCK` | decimal(18,6) | 当前库存 |
| `PLANQUANTITY` | decimal(18,6) | 计划数量 |
| `CALCUTEQUANTITY` | decimal(18,6) | 计算数量 |
| `LASTSTOCK` | varchar(50) | 上次库存 |
| `APPLYABCLB` | varchar(50) | ABC分类申请 |
| `AVEMONTHAMOUNT` | decimal(18,4) | 月均金额 |
| `AMONTPERCENTAGE` | decimal(18,4) | 金额占比 |
| `AMONTPERCENTAGECUMUL` | decimal(18,4) | 金额累计占比 |
| `HISTORYCODE` | varchar(50) | 历史编码 |
| `AVERAGEALLSALES` | decimal(18,6) | 历史总销量 |
| `AVERAGEALLSTOCK` | decimal(18,6) | 历史总库存 |
| `ISNEWPRICETAG` | smallint | 是否新价格标记 |
| `KH` | varchar(50) | 客户/卡号 |
| `GJXJ` | decimal(18,6) | 公斤单价 |
| `TAKEMONEYTYPE` | varchar(50) | 收款类型 |
| `SELLCOSTREBATE` | decimal(18,6) | 销售成本返利 |
| `SUPPERCODE` | varchar(50) | 供应商编码 |
| `EMPLOYEECODE` | varchar(50) | 员工编码 |
| `ISNOTUSEING` | smallint | 是否停用 |
| `MAXDISPLAY` | decimal(18,6) | 最大陈列量 |
| `SUBDIRCT` | smallint | 门店区域 |
| `THISMONTHSELLQUANTITY` | decimal(18,6) | 本月销量 |
| `PREMONTHSELLQUANTITY` | decimal(18,6) | 上月销量 |
| `FORBIDDENREASON` | varchar(50) | 禁用原因 |
| `STOPPURCHASEREASON` | varchar(50) | 停采原因 |
| `STOPSALEREASON` | varchar(50) | 停售原因 |
| `IsMustPurchase` | smallint | 是否必购 |
| `SplitRetailPrice` | decimal(18,6) | 拆零零售价 |
| `SplitMemberPrice` | decimal(18,6) | 拆零会员价 |
| `SALESPROMOTIONTYPEID` | varchar(50) | 促销类型ID |
| `SFZKP` | smallint | 是否整箱开票 |
| `plats` | varchar(200) | 平台标识 |
| `istran` | decimal(1,0) | 是否已处理 |
| `trandate` | datetime | 交易日期 |
| `JS_SPID` | varchar(50) | 三方商品ID |
| `JS_SKUID` | varchar(50) | 三方SKU ID |
| `JS_SPUID` | varchar(50) | 三方SPU ID |

### `SUBWAREHOUSE`

| 字段 | 类型 | 含义 |
|---|---|---|
| `GUID` | varchar(50) | 仓库GUID（真36位GUID） |
| `CODE` | varchar(50) | 仓库编码 |
| `FINANCECODE` | varchar(50) | 财务编码 |
| `HELPCODE` | varchar(50) | 助记码 |
| `ADDRESS` | varchar(100) | 地址 |
| `EMAIL` | varchar(50) | 邮箱 |
| `WAREHOUSETYPEGUID` | varchar(50) | 仓库类型GUID |
| `PARENTGUID` | varchar(50) | 上级节点GUID |
| `ISLEAF` | smallint | 是否末级节点 |
| `BRANCHGUID` | varchar(50) | 机构编码 → Organization.Guid |
| `EMPLOYEEGUID` | varchar(50) | 员工GUID |
| `TELENUMBER` | varchar(50) | 电话号码 |
| `WAREHOUSEPROPERTYGUID` | varchar(50) | 仓库属性GUID |
| `WAREHOUSEGROUPGUID` | varchar(50) | 仓库分组GUID |
| `ISWAREHOUSEPLACE` | smallint | 是否仓库货位 |
| `ISFORBIDDEN` | smallint | 是否禁用 |
| `FORBIDDENDATE` | datetime | 禁用日期 |
| `FORBIDDENGUID` | varchar(50) | 禁用操作人GUID |
| `PRINTCOUNT` | int | 打印次数 |
| `NOTES` | varchar(100) | 备注 |
| `SUBBH` | varchar(50) | 门店编号 |
| `ISSELECTBATCH` | smallint | 是否选择批次 |
| `NAME` | varchar(50) | 仓库名称 |

### `Operators`

| 字段 | 类型 | 含义 |
|---|---|---|
| `Guid` | varchar(50) | 操作员GUID |
| `Code` | varchar(50) | 操作员编码 |
| `Name` | nvarchar(100) | 操作员姓名 |
| `HelpCode` | varchar(100) | 助记码 |
| `Password` | binary(50) | 密码（哈希） |
| `IsForbidden` | bit | 是否禁用 |
| `GroupGuid` | varchar(50) | 分组GUID |
| `IsSystem` | bit | 是否系统内置 |
| `EndDate` | datetime | 失效日期 |
| `EmployeeGuid` | varchar(50) | 员工GUID（→ Employees） |
| `SupplierGuid` | varchar(50) | 供应商GUID |
| `CustomerGuid` | varchar(50) | 客户GUID（→ GL_CUSTOM） |
| `DepartmentGuid` | varchar(50) | 部门GUID（→ Departments） |
| `BranchGuid` | varchar(50) | 机构GUID（→ Organization） |
| `Notes` | nvarchar(100) | 备注 |
| `IsRemotingTran` | bit | 是否远程交易 |
| `IsPosUser` | bit | 是否POS用户 |
| `WareHouseGuid` | varchar(2000) | 仓库GUID |
| `POSPass` | varchar(50) | POS密码 |
| `PriceScheme` | varchar(50) | 价格方案 |
| `LIMITPRICE` | varchar(50) | 限价 |
| `MAXPRICE` | varchar(50) | 最高价 |
| `AUDITINGLEVEL` | decimal(10,0) | 审核级次 |
| `FDEPTCODE` | varchar(50) | 部门编码 |
| `ORGIDENTITYGUID` | varchar(50) | 机构身份GUID |
| `SUBWAREHOUSEGUID` | varchar(50) | 门店仓库GUID |
| `KH` | varchar(2000) | 客户/卡号 |
| `WMSUSERID` | varchar(50) | WMS用户ID |
| `RightBranchGuid` | varchar(50) | 权限机构GUID（数据权限范围） |
| `cloudplatcode` | varchar(50) | 云平台编码 |
| `cloudplatpass` | varchar(50) | 云平台密码 |
| `IsForbiddenOutPut` | smallint | 是否禁止出库 |
| `PosLimitPrice` | varchar(50) | POS限价 |
| `PosMaxPrice` | varchar(50) | POS最高价 |
| `IsModifyPass` | smallint | 是否可改密码 |
| `MODIFYPASSWORDTIME` | datetime | 密码修改时间 |
| `LASTLOGINTIME` | datetime | 最后登录时间 |
| `PASSWORDERRORCOUNT` | int | 密码错误次数 |
| `IsFingerMark` | smallint | 是否指纹标记 |
| `ColumnHiddenGroupGuid` | varchar(50) | 列隐藏分组GUID |
| `POSLIMITDISCOUNT` | decimal(18,6) | POS最低折扣 |
| `POSMAXDISCOUNT` | decimal(18,6) | POS最高折扣 |
| `IsAllBillDisplay` | decimal(1,0) | 是否显示全部单据 |
| `isSurveyQuest` | smallint | 是否问卷 |

### `GL_CUSTOM`

| 字段 | 类型 | 含义 |
|---|---|---|
| `TJBH` | varchar(50) | 统计编号 |
| `MC` | varchar(80) | 客户名称 |
| `ZJM` | varchar(50) | 客户助记码 |
| `ADDR` | varchar(500) | 地址 |
| `TEL` | varchar(80) | 客户电话 |
| `JE` | decimal(18,2) | 金额 |
| `KDRQ` | datetime | 开单日期 |
| `BZ` | varchar(100) | 备注 |
| `ZK` | decimal(18,2) | 折扣率 |
| `XSR` | varchar(80) | 销售人 |
| `EMAIL` | varchar(80) | 邮箱 |
| `BZ1` | varchar(100) | 备注1 |
| `BZ2` | varchar(100) | 备注2 |
| `BZ4` | varchar(500) | 备注4 |
| `Guid` | varchar(50) | 客户GUID（真36位GUID） |
| `OperatorGuid` | varchar(50) | 制单人GUID（→ Operators） |
| `IsAuditing` | smallint | 是否已审核 |
| `STOCKID` | varchar(50) | 仓库ID |

### `GL_SUPER`

| 字段 | 类型 | 含义 |
|---|---|---|
| `TJBH` | varchar(30) | 统计编号 |
| `MC` | varchar(80) | 供应商名称 |
| `ZJM` | varchar(30) | 助记码（拼音首字母检索） |
| `ADDR` | varchar(80) | 地址 |
| `TEL` | varchar(80) | 电话 |
| `JE` | decimal(18,2) | 金额 |
| `KDRQ` | datetime | 开单日期 |
| `BZ` | varchar(200) | 备注 |
| `EMAIL` | varchar(80) | 邮箱 |
| `BZ1` | varchar(100) | 备注1 |
| `BZ2` | datetime | 备注2 |
| `BZ3` | varchar(100) | 备注3 |
| `BZ4` | varchar(500) | 备注4 |
| `Guid` | nvarchar(50) | 供应商GUID（真36位GUID） |
| `OperatorGuid` | varchar(50) | 制单人GUID（→ Operators） |
| `IsAuditing` | bit | 是否已审核 |
| `ZZSL` | decimal(18,2) | 中包装数量 |
| `BranchGuid` | varchar(100) | 机构GUID（→ Organization） |

### `DataItem`

| 字段 | 类型 | 含义 |
|---|---|---|
| `Guid` | varchar(50) | 全局唯一标识（主键） |
| `Code` | varchar(50) | 编码 |
| `Name` | nvarchar(100) | 名称 |
| `HelpCode` | varchar(100) | 助记码 |
| `FullName` | nvarchar(500) | 全称 |
| `ParentGuid` | varchar(50) | 上级节点GUID |
| `IsLeaf` | smallint | 是否末级节点 |
| `ChtName` | varchar(300) | 中文名称 |
| `EnglishName` | varchar(100) | 英文名称 |
| `IsSystem` | bit | 是否系统内置 |
| `Notes` | nvarchar(100) | 备注 |
| `BranchGuid` | varchar(50) | 机构GUID（→ Organization） |
| `IsForbidden` | bit | 是否禁用 |

## 线上渠道

### `ONLINE_ORDER`

| 字段 | 类型 | 含义 |
|---|---|---|
| `GUID` | varchar(50) | 主键 |
| `BILLDATE` | datetime | 单据日期 |
| `POSLSH` | varchar(50) | POS流水号（门店收银流水） |
| `ISCREATE` | varchar(5) | 是否已创建 |
| `CREATEDATE` | datetime | 创建时间 |
| `ERPAMOUNT` | numeric(18,2) | ERP金额 |
| `NOTES` | varchar(200) | 备注 |
| `BILLTYPE` | varchar(5) | 单据类型 |
| `ENTID` | varchar(30) | 企业ID |
| `ORDERNO` | varchar(50) | 订单号 |
| `REFUNDNO` | varchar(50) | 退款单号 |
| `SUBBH` | varchar(50) | 门店编号 → Organization.Guid（实测 467/467 匹配） |
| `ORDERSOURCE` | varchar(50) | 订单来源渠道 |
| `BUYERNAME` | varchar(500) | 买家姓名 |
| `ADDRESS` | varchar(500) | 地址 |
| `ORDERTYPE` | varchar(5) | 订单类型 |
| `TRANTYPE` | varchar(5) | 运输类型 |
| `CONSIGNEENAME` | varchar(100) | 收货人姓名 |
| `CONSIGNEETEL` | varchar(30) | 收货人电话 |
| `BUYERNOTES` | varchar(3000) | 买家留言 |
| `ORDERTIME` | datetime | 下单时间 |
| `TAKINGTIME` | varchar(30) | 提货时间 |
| `DISTRIBUTOR` | varchar(50) | 配送商 |
| `ISINTEGRAL` | varchar(5) | 是否积分商品 |
| `MEMBERNO` | varchar(50) | 会员号 |
| `SALESMANNO` | varchar(50) | 营业员编号 |
| `CASHMANNO` | varchar(50) | 收银员编号 |
| `GKSFJS` | numeric(18,2) | 顾客实付结算 |
| `SPZQJS` | numeric(18,2) | 商品折前结算 |
| `SPZHJS` | numeric(18,2) | 商品折后结算 |
| `FREIGHT` | numeric(18,2) | 运费 |
| `SJYFYH` | numeric(18,2) | 实际运费优惠 |
| `SJSPYH` | numeric(18,2) | 实际商品优惠 |
| `COMMISSION` | numeric(18,2) | 佣金 |
| `PACKAGEFEE` | numeric(18,2) | 包装费 |
| `AMOUNT` | numeric(18,2) | 订单金额 |
| `CONFIGVALUE` | varchar(100) | 配置值 |
| `SFCF` | varchar(5) | 是否拆分/是否重复 |
| `CFIMG` | varchar(2000) | 拆分图片 |
| `BZ1` | varchar(50) | 备注1 |
| `BZ2` | varchar(50) | 备注2 |
| `BZ3` | varchar(50) | 备注3 |
| `BZ4` | varchar(50) | 备注4 |
| `SALESMODEL` | smallint | 销售模式 |
| `CUSTCODE` | varchar(50) | 客户编码 |
| `ORDERSTATE` | smallint | 订单状态 |
| `SALETYPE` | smallint | 销售类型 |
| `INVOICETYPE` | smallint | 发票类型 |
| `SETTLETYPE` | varchar(20) | 结算类型 |
| `TRANSPORTTYPE` | varchar(50) | 运输方式 |
| `StockId` | varchar(50) | 仓库ID |
| `MODETYPE` | varchar(50) | 模式类型 |
| `MODEVALUE1` | varchar(50) | 模式值1 |
| `MODEVALUE2` | varchar(50) | 模式值2 |
| `shopid` | varchar(50) | 店铺ID |
| `ACSETNO` | varchar(50) | 对账设置号 |

### `ONLINE_ORDERDETAIL`

| 字段 | 类型 | 含义 |
|---|---|---|
| `GUID` | varchar(50) | 全局唯一标识（主键） |
| `MAINGUID` | varchar(50) | 主表GUID（明细表指向主表） |
| `ORDERNO` | varchar(50) | 订单号 |
| `XH` | varchar(10) | 序号 |
| `HH` | varchar(50) | 货号 |
| `PM` | varchar(2000) | 品名 |
| `ISGIFT` | varchar(5) | 是否赠品 |
| `PH` | varchar(1000) | 批号 |
| `STOCKID` | varchar(50) | 仓库ID |
| `SL` | numeric(18,4) | 数量 |
| `BHSL` | numeric(18,4) | 补货数量 |
| `ZQJ` | numeric(18,6) | 折前价 |
| `ZQJS` | numeric(18,2) | 折前价税 |
| `ZHJ` | numeric(18,6) | 总价/折后合计 |
| `ZHJS` | numeric(18,2) | 折后价税合计 |
| `ZPTHJ` | numeric(18,6) | 赠品退货价合计 |
| `ZPTHJS` | numeric(18,2) | 赠品退货价税合计 |
| `FTYH` | numeric(18,2) | 返统优惠 |
| `RZQJ` | numeric(18,6) | 折让前价 |
| `RZQJS` | numeric(18,2) | 折让前价税 |
| `RZJ` | numeric(18,6) | 折让价 |
| `RZJS` | numeric(18,2) | 折让价税 |
| `BZ1` | varchar(50) | 备注1 |
| `BZ2` | varchar(50) | 备注2 |
| `DH` | varchar(50) | 单号 |
| `PCDH` | varchar(50) | 批次单号 |
| `ERPDH` | varchar(50) | ERP单号 |
| `MODETYPE` | varchar(50) | 模式类型 |
| `MODEVALUE2` | varchar(50) | 模式值2 |
| `MODEVALUE1` | varchar(50) | 模式值1 |

### `JS_ORDER`

| 字段 | 类型 | 含义 |
|---|---|---|
| `GUID` | varchar(50) | 主键 |
| `SUBBH` | varchar(50) | 门店编号 → Organization.Guid（实测 202/202 匹配） |
| `POSLSH` | varchar(50) | POS流水号（门店收银流水） |
| `BILLDATE` | datetime | 单据日期 |
| `ISCREATE` | smallint | 是否已创建 |
| `ERPAMOUNT` | decimal(18,2) | ERP金额 |
| `CREATEDATE` | datetime | 创建时间 |
| `BILLTYPE` | smallint | 单据类型 |
| `ORDERTYPE` | varchar(20) | 订单类型 |
| `ORDERNO` | varchar(50) | 三方平台订单号 |
| `REFUNDNO` | varchar(50) | 退款单号 |
| `OPERACODE` | varchar(50) | 操作码 |
| `OPERATORGUID` | varchar(50) | 制单人GUID（→ Operators，473 张表使用） |
| `store_id` | varchar(50) | 门店ID |
| `changed_at` | varchar(20) | 变更时间 |
| `type` | varchar(10) | 类型 |
| `order_id` | varchar(50) | 订单ID |
| `order_time` | varchar(20) | 下单时间 |
| `order_remark` | varchar(500) | 订单备注 |
| `order_status` | varchar(10) | 订单状态 |
| `platform_order_id` | varchar(50) | 平台订单ID |
| `platform_day_id` | varchar(10) | 平台日ID |
| `wsb_day_id` | varchar(10) | 网商宝日ID |
| `expect_time` | varchar(20) | 预计送达时间 |
| `is_right_once` | varchar(10) | 是否一次性 |
| `order_amount` | varchar(20) | 订单金额 |
| `order_original_amount` | varchar(20) | 订单原始金额 |
| `order_receivable_amount` | varchar(20) | 订单应收金额 |
| `push_time` | varchar(20) | 推送时间 |
| `platform_refund_id` | varchar(50) | 平台退款ID |
| `refund_money` | decimal(18,2) | 退款金额 |
| `isclose` | int | 是否已关闭 |
| `closery` | varchar(100) | 关闭原因 |
| `notes` | varchar(50) | 备注 |
| `ERRMSG` | varchar(300) | 错误信息 |

### `JS_ORDERDETAIL`

| 字段 | 类型 | 含义 |
|---|---|---|
| `GUID` | varchar(50) | 全局唯一标识（主键） |
| `MAINGUID` | varchar(50) | 主表GUID（明细表指向主表） |
| `ORDERNO` | varchar(50) | 订单号 |
| `HH` | varchar(50) | 货号 |
| `type` | varchar(10) | 类型 |
| `refund_money` | decimal(18,2) | 退款金额 |

## 入库出库（台账）

### `SUBFHD`

| 字段 | 类型 | 含义 |
|---|---|---|
| `FID` | int | 自增主键ID |
| `FYEAR` | int | 会计年度 |
| `DJLX` | int | 单据类型 |
| `FPERIOD` | int | 会计期间 |
| `FTYPE` | int | 单据分类 |
| `JZBZ` | smallint | 记账标志 |
| `SHBZ` | smallint | 审核标志 |
| `LSH` | varchar(50) | 流水号 |
| `KDRQ` | datetime | 开单日期 |
| `SUBBH` | varchar(30) | 门店编号 → Organization.Guid（实测 579/579 匹配） |
| `DH` | varchar(300) | 单号（老系统业务主键） |
| `LB` | varchar(30) | 类别 |
| `HH` | varchar(30) | 货号 |
| `ZZSL` | decimal(18,0) | 中包装数量 |
| `SL` | decimal(18,6) | 数量 |
| `ZK` | decimal(18,2) | 折扣率 |
| `DJ` | decimal(18,6) | 单价 |
| `LSJ` | decimal(18,6) | 零售价 |
| `SJ` | decimal(18,6) | 实际售价 |
| `JE` | decimal(18,2) | 金额 |
| `SE` | decimal(18,2) | 税额 |
| `JSHJ` | decimal(18,4) | 价税合计 |
| `CBJ` | decimal(18,8) | 成本价 |
| `CBE` | decimal(18,2) | 成本额 |
| `ML` | decimal(18,2) | 毛利 |
| `LSZE` | decimal(18,2) | 零售总额 |
| `CJ` | decimal(18,2) | 厂家/差价 |
| `XSR` | varchar(300) | 销售人 |
| `BZ` | varchar(100) | 备注 |
| `CZRY` | varchar(300) | 操作人员 |
| `PH1` | varchar(30) | 批号1 |
| `PH2` | varchar(30) | 批号2 |
| `PH3_SL` | decimal(18,6) | 批号3数量 |
| `PH1_XQ` | datetime | 批号1有效期 |
| `FVCHNUM` | int | 凭证号 |
| `FGROUP` | varchar(30) | 凭证分组 |
| `FVCH` | smallint | 凭证字 |
| `STOCKID` | varchar(30) | 仓库ID |
| `BM` | varchar(30) | 部门 |
| `YHKH` | varchar(30) | 银行客户号 |
| `PCDH` | varchar(300) | 批次单号 |
| `FPZDATE` | datetime | 记账（凭证）日期 |
| `FPZPERIOD` | int | 记账期间 |
| `FPZYEAR` | int | 记账年度 |
| `VCHOPERATION` | varchar(30) | 凭证操作类型 |
| `FVCHID` | varchar(30) | 凭证ID |
| `JZRY` | varchar(500) | 记账人员 |
| `COMMISSIONRATE` | decimal(18,6) | 佣金率 |
| `SCRQ` | datetime | 生产日期 |
| `BATCHPRICE` | decimal(18,6) | 批次价 |
| `BILLTIME` | varchar(20) | 单据时间 |
| `JZRQ` | datetime | 记账日期 |
| `BALANCEBASEPRICE` | decimal(18,6) | 结算基价 |
| `INTEGRALVALUE` | decimal(18,2) | 积分值 |
| `POSGUID` | varchar(50) | POS机GUID |
| `DEALGUID` | varchar(50) | 交易GUID |
| `DALIYLOGDATE` | datetime | 日结日志ID |
| `CUSTOMERINFO` | varchar(50) | 客户信息 |
| `ZBLASTPURCHASEPRICE` | decimal(18,6) | 总部上次进价 |
| `ZBJHDJ` | decimal(18,6) | 总部进货单价 |
| `HEADBATCHNUMBER` | varchar(50) | 批头批次号 |
| `SUPPLIERCODE` | varchar(50) | 供应商编码 |
| `CXFAID` | varchar(50) | 冲销方案ID |
| `PFML` | decimal(18,6) | 批发毛利 |
| `HSML` | decimal(18,6) | 含税毛利 |
| `RIGHTOPTCODE` | varchar(50) | 权限操作码 |
| `WORKSHIFTID` | varchar(50) | 班次ID |
| `TCFS` | varchar(10) | 提成方式 |
| `CXFAMXID` | varchar(50) | 冲销方案明细ID |
| `KH` | varchar(30) | 客户/卡号 |
| `POLICYTYPE` | int | 促销政策类型 |
| `FSFCJ` | smallint | 分时段冲减 |
| `CDBZ` | smallint | 冲单标志 |
| `PERSONNAME` | varchar(30) | 人员姓名 |
| `IDCARDNO` | varchar(30) | 身份证号 |
| `BOXID` | varchar(50) | 装箱ID |
| `tele` | varchar(200) | 电话 |
| `address` | varchar(200) | 地址 |
| `shry` | varchar(50) | 审核人员 |
| `CLName` | varchar(50) | 客户/会员姓名 |
| `DoctorCode` | varchar(50) | 医生编码 |
| `DoctorName` | varchar(50) | 医生姓名 |
| `PatientName` | varchar(50) | 患者姓名 |
| `AuditingName` | varchar(50) | 审核人姓名 |
| `PharmacistName` | varchar(50) | 药师姓名（处方审核） |
| `AppGuid` | varchar(50) | APP单GUID |
| `AppDetailGuid` | varchar(50) | APP单明细GUID |
| `TJBH` | varchar(100) | 统计编号 |
| `posname` | varchar(50) | POS机名称 |
| `PRESJ` | decimal(18,6) | 促销实际价 |
| `PREZK` | decimal(18,6) | 折前折扣 |
| `PRESE` | decimal(18,6) | 促销税额 |
| `PREJSHJ` | decimal(18,6) | 促销价税合计 |
| `PREML` | decimal(18,6) | 促销毛利 |
| `ReturnReason` | varchar(200) | 退货原因 |
| `XSXM` | varchar(50) | 销售项目 |

### `SUBPHK`

| 字段 | 类型 | 含义 |
|---|---|---|
| `SUBBH` | varchar(30) | 门店编号 |
| `HH` | varchar(100) | 货号 |
| `PH` | varchar(50) | 批号 |
| `STOCKID` | varchar(30) | 仓库ID |
| `DH` | varchar(100) | 单号 → SUBFHD.DH |
| `SL` | decimal(18,6) | 数量 |
| `XQ` | datetime | 效期 |
| `JHDJ` | decimal(18,8) | 进货单价 |
| `SCRQ` | datetime | 生产日期 |
| `YHRQ` | datetime | 验货日期 |
| `SPBZ` | smallint | 商品标志 |
| `QCKC` | decimal(18,6) | 期初库存 |
| `SUPPLIERCODE` | varchar(100) | 供应商编码 |
| `SENDERORGCODE` | varchar(100) | 发货机构编码 |
| `JHSL` | decimal(18,6) | 进货数量 |
| `XHSL` | decimal(18,6) | 销售数量 |
| `BRSL` | decimal(18,6) | 拨入数量 |
| `BCSL` | decimal(18,6) | 拨出数量 |
| `QTSRSL` | decimal(18,6) | 其他收入数量 |
| `QTFCSL` | decimal(18,6) | 其他发出数量 |
| `THSL` | decimal(18,6) | 退货数量 |
| `XH` | varchar(100) | 序号 |
| `SELLPRICE` | decimal(18,6) | 销售价格 |
| `KH` | varchar(100) | 客户/卡号 |
| `REJECTFLAG` | smallint | 拒绝标志 |
| `TM` | varchar(100) | 条码 |
| `HEADBATCHNUMBER` | varchar(100) | 批头批次号 |
| `LASTPURCHASEPRICE` | decimal(18,6) | 上次进价 |
| `YXQ` | varchar(100) | 有效期至 |
| `HYJ` | decimal(18,6) | 会员价 |
| `LOCKNUMBER` | decimal(18,6) | 锁定数量 |
| `NOTSALEREASON` | varchar(2000) | 停售原因 |
| `UNELIGIBILITYQUANTITY` | decimal(18,6) | 不合格数量 |
| `STOCKTAXRATE` | decimal(18,6) | 库存税率 |
| `GUID` | varchar(50) | 主键 |
| `NOTES` | varchar(200) | 备注 |
| `DWBH` | varchar(100) | 单位编号 |
| `ZBJHDJ` | decimal(18,6) | 总部进货单价 |
| `ZBLASTPURCHASEPRICE` | decimal(18,6) | 总部上次进价 |
| `ZBYHRQ` | datetime | 总部验货日期 |
| `SCDW` | varchar(100) | 生产单位 |
| `CD` | varchar(100) | 产地 |
| `BALANCEBASEPRICE` | decimal(18,6) | 结算基价 |
| `ISSTOPSELL` | smallint | 是否停售 |
| `CONVERSIONCONNECTION` | numeric(18,6) | 拆零换算关联 |
| `SPLITFRONTHH` | varchar(100) | 拆零前台货号 |
| `xsxm` | varchar(1000) | 销售项目 |
| `UDI` | varchar(200) | 医疗器械唯一标识（Unique Device Identification） |
| `CPSL` | decimal(18,2) | 拆品数量 |
| `CPYY` | varchar(100) | 拆品原因 |

### `SUBRKD`

| 字段 | 类型 | 含义 |
|---|---|---|
| `FYEAR` | int | 会计年度 |
| `FSFCJ` | smallint | 分时段冲减 |
| `HK_DATE` | datetime | 还款日期 |
| `FKJE` | decimal(18,2) | 付款金额 |
| `YFJE` | decimal(18,2) | 应付金额 |
| `YE` | decimal(18,2) | 余额 |
| `FPERIOD` | int | 会计期间 |
| `FTYPE` | int | 单据分类 |
| `CDBZ` | smallint | 冲单标志 |
| `JZBZ` | smallint | 记账标志 |
| `SHBZ` | smallint | 审核标志 |
| `LSH` | varchar(200) | 流水号 |
| `BH` | varchar(200) | 编号 |
| `TSRQ` | datetime | 退货日期 |
| `KDRQ` | datetime | 开单日期 |
| `TJBH` | varchar(100) | 统计编号 |
| `ZJM` | varchar(100) | 助记码（拼音首字母检索） |
| `DWMC` | varchar(200) | 单位名称 |
| `SUBBH` | varchar(50) | 门店编号 |
| `RKDH` | varchar(100) | 入库单号 |
| `YSDH` | varchar(100) | 验收单号 |
| `HTBH` | varchar(100) | 合同编号 |
| `YFPHM` | varchar(100) | 原发票号码 |
| `YKPRQ` | datetime | 原开票日期 |
| `LB` | varchar(300) | 类别 |
| `HH` | varchar(100) | 货号 |
| `PM_ZJM` | varchar(1000) | 品名助记码 |
| `PM` | varchar(1000) | 品名 |
| `GG` | varchar(800) | 规格 |
| `CD` | varchar(2000) | 产地 |
| `DW` | varchar(300) | 单位 |
| `ZZSL` | decimal(18,0) | 中包装数量 |
| `JJ` | decimal(18,6) | 进价 |
| `PFJ` | decimal(18,6) | 批发价 |
| `LSJ` | decimal(18,6) | 零售价 |
| `CBJ` | decimal(18,8) | 成本价 |
| `YCBJ` | decimal(18,6) | 异常成本价 |
| `HSJ` | decimal(18,6) | 含税价 |
| `SSSL` | decimal(18,6) | 实收数量 |
| `KCSL` | decimal(18,6) | 库存数量 |
| `SHSL` | decimal(18,6) | 实收数量 |
| `SHJE` | decimal(18,2) | 实收金额 |
| `DFFD` | decimal(18,2) | 对方负担 |
| `WFFD` | decimal(18,2) | 我方负担 |
| `JE` | decimal(18,2) | 金额 |
| `SE` | decimal(18,2) | 税额 |
| `JSHJ` | decimal(18,2) | 价税合计 |
| `BZ` | varchar(500) | 备注 |
| `FK_TAG` | varchar(130) | 付款标记 |
| `TAG` | varchar(150) | 标记 |
| `CZRY` | varchar(130) | 操作人员 |
| `SHRY` | varchar(130) | 审核人员 |
| `PH1` | varchar(150) | 批号1 |
| `PH2` | varchar(150) | 批号2 |
| `PH3` | varchar(150) | 批号3 |
| `PH1_SL` | decimal(18,6) | 批号1数量 |
| `PH2_SL` | decimal(18,6) | 批号2数量 |
| `PH3_SL` | decimal(18,6) | 批号3数量 |
| `PH1_XQ` | datetime | 批号1有效期 |
| `PH2_XQ` | varchar(100) | 批号2有效期 |
| `PH3_XQ` | datetime | 批号3有效期 |
| `XQ` | varchar(50) | 效期 |
| `BS` | int | 标识 |
| `JSSL` | decimal(18,6) | 拒收数量 |
| `JSJE` | decimal(18,2) | 结算金额 |
| `JSSE` | decimal(18,2) | 结算税额 |
| `JSJS` | decimal(18,2) | 结算基数 |
| `TZSL` | decimal(18,6) | 调整数量 |
| `TZJE` | decimal(18,2) | 调整金额 |
| `TZSE` | decimal(18,2) | 调整税额 |
| `TZJS` | decimal(18,2) | 调整基数 |
| `JSWB` | int | 结算尾差 |
| `FVCHNUM` | int | 凭证号 |
| `FGROUP` | varchar(30) | 凭证分组 |
| `FVCH` | smallint | 凭证字 |
| `STOCKID` | varchar(30) | 仓库ID |
| `PZWH` | varchar(200) | 批准文号（药品注册证号） |
| `SCDW` | varchar(250) | 生产单位 |
| `SCRQ` | datetime | 生产日期 |
| `SJ` | decimal(18,6) | 实际售价 |
| `BM` | varchar(100) | 部门 |
| `YWY` | varchar(100) | 业务员 |
| `ID` | int | 自增主键 |
| `MJL` | decimal(18,6) | 毛利 |
| `JS` | decimal(18,6) | 结算 |
| `DYDH` | int | 打印单号 |
| `LSZE` | decimal(18,2) | 零售总额 |
| `CJ` | decimal(18,2) | 厂家/差价 |
| `WSLSZE` | decimal(18,2) | 未售零售总额 |
| `ZK` | decimal(18,2) | 折扣率 |
| `FPZDATE` | datetime | 记账（凭证）日期 |
| `FPZPERIOD` | int | 记账期间 |
| `FPZYEAR` | int | 记账年度 |
| `VCHOPERATION` | varchar(100) | 凭证操作类型 |
| `FVCHID` | varchar(100) | 凭证ID |
| `RECEIVESTATUS` | int | 收货状态 |
| `SUPPLIERCODE` | varchar(100) | 供应商编码 |
| `ISDOWNLOAD` | smallint | 是否已下载 |
| `HEADBATCHNUMBER` | varchar(100) | 批头批次号 |
| `BILLTIME` | varchar(100) | 单据时间 |
| `THSL` | decimal(18,6) | 退货数量 |
| `ZBLASTPURCHASEPRICE` | decimal(18,6) | 总部上次进价 |
| `ZBJHDJ` | decimal(18,6) | 总部进货单价 |
| `ZBYHRQ` | datetime | 总部验货日期 |
| `rkdheadguid` | varchar(100) | 入库单头GUID |
| `xsxm` | varchar(1000) | 销售项目 |
| `udi` | varchar(100) | 医疗器械唯一标识 |

### `FHDZK`

| 字段 | 类型 | 含义 |
|---|---|---|
| `DJLX` | int | 单据类型 |
| `FSFCJ` | smallint | 分时段冲减 |
| `FTYPE` | int | 单据分类 |
| `CDBZ` | smallint | 冲单标志 |
| `JZBZ` | smallint | 记账标志 |
| `SHBZ` | smallint | 审核标志 |
| `LSH` | varchar(50) | 流水号 |
| `BH` | varchar(50) | 编号 |
| `KDRQ` | datetime | 开单日期 |
| `TJBH` | varchar(50) | 统计编号 |
| `ZJM` | varchar(50) | 助记码（拼音首字母检索） |
| `DWMC` | varchar(80) | 单位名称 |
| `DH` | varchar(50) | 单号 |
| `LB` | varchar(50) | 类别 |
| `HH` | varchar(50) | 货号 |
| `PM_ZJM` | varchar(50) | 品名助记码 |
| `PM` | varchar(80) | 品名 |
| `GG` | varchar(80) | 规格 |
| `CD` | varchar(150) | 产地 |
| `DW` | varchar(50) | 单位 |
| `ZZSL` | decimal(18,0) | 中包装数量 |
| `SL` | decimal(18,6) | 数量 |
| `ZK` | decimal(18,2) | 折扣率 |
| `DJ` | decimal(18,6) | 单价 |
| `PFJ` | decimal(18,6) | 批发价 |
| `LSJ` | decimal(18,6) | 零售价 |
| `SJ` | decimal(18,6) | 实际售价 |
| `KCSL` | decimal(18,6) | 库存数量 |
| `JE` | decimal(18,2) | 金额 |
| `SE` | decimal(18,2) | 税额 |
| `JSHJ` | decimal(18,2) | 价税合计 |
| `CBJ` | decimal(18,6) | 成本价 |
| `CBE` | decimal(18,2) | 成本额 |
| `ML` | decimal(18,2) | 毛利 |
| `LSZE` | decimal(18,2) | 零售总额 |
| `WSLSZE` | decimal(18,2) | 未售零售总额 |
| `CJ` | decimal(18,2) | 厂家/差价 |
| `XSR` | varchar(50) | 销售人 |
| `KH` | varchar(50) | 客户/卡号 |
| `HTBH` | varchar(50) | 合同编号 |
| `BZ` | varchar(100) | 备注 |
| `CZRY` | varchar(50) | 操作人员 |
| `SHRY` | varchar(50) | 审核人员 |
| `FK_TAG` | int | 付款标记 |
| `PH1` | varchar(50) | 批号1 |
| `PH3` | varchar(50) | 批号3 |
| `PH1_SL` | decimal(18,6) | 批号1数量 |
| `PH3_SL` | decimal(18,6) | 批号3数量 |
| `PH1_XQ` | datetime | 批号1有效期 |
| `PH3_XQ` | datetime | 批号3有效期 |
| `BS` | int | 标识 |
| `HK_DATE` | datetime | 还款日期 |
| `JSSL` | decimal(18,6) | 拒收数量 |
| `JSJE` | decimal(18,2) | 结算金额 |
| `JSSE` | decimal(18,2) | 结算税额 |
| `JSJS` | decimal(18,2) | 结算基数 |
| `JSWB` | int | 结算尾差 |
| `BM` | varchar(50) | 部门 |
| `DYDH` | int | 打印单号 |
| `YHKH` | varchar(50) | 银行客户号 |
| `JS` | decimal(18,6) | 结算 |
| `PCDH` | varchar(50) | 批次单号 |
| `CXFAID` | varchar(50) | 冲销方案ID |
| `BranchGuid` | varchar(50) | 机构编码 → Organization.Guid（实测 86/86 匹配） |
| `THSL` | decimal(18,6) | 退货数量 |
| `BOXID` | varchar(50) | 装箱ID |
| `IsAuditing` | smallint | 是否已审核 |
| `OriginalNo` | varchar(50) | 原始单号（被退货/冲红引用的原单） |
| `IsTran` | int | 是否已处理 |
| `BALANCEBASEPRICE` | decimal(18,6) | 结算基价 |
| `JZRQ` | datetime | 记账日期 |
| `BATCHPRICE` | decimal(18,6) | 批次价 |
| `SCRQ` | datetime | 生产日期 |
| `CustomerInfo` | varchar(100) | 客户信息 |
| `RightOptCode` | varchar(100) | 权限操作码 |
| `WorkShiftID` | varchar(100) | 班次ID |
| `IDCardNo` | varchar(30) | 身份证号 |
| `UDI` | varchar(200) | 医疗器械唯一标识（Unique Device Identification） |

### `SUBDFKFS`

| 字段 | 类型 | 含义 |
|---|---|---|
| `SUBBH` | varchar(30) | 门店编号（组织维度核心键，193 张表使用） |
| `XHLSH` | varchar(30) | 子流水号 |
| `FKFSID` | varchar(50) | 付款方式ID |
| `FKFSNAME` | varchar(50) | 付款方式名称 |
| `FKJE` | numeric(18,2) | 付款金额 |
| `ISZL` | bit | 是否赠礼 |
| `ZK` | decimal(18,2) | 折扣率 |
| `ZHJ` | numeric(18,2) | 总价/折后合计 |
| `KDRQ` | datetime | 开单日期 |
| `CARDNO` | varchar(50) | 卡号 |
| `CARDNAME` | varchar(50) | 卡名 |
| `LASTAMOUNT` | decimal(18,2) | 上次金额 |
| `BILLGUID` | varchar(50) | 单据GUID |
| `GUID` | varchar(50) | 全局唯一标识（主键） |
| `CZRY` | varchar(50) | 操作人员 |
| `HKGUID` | varchar(50) | 还款GUID |
| `HKDATE` | datetime | 还款日期 |

## 采购

### `StockOrderForm`

| 字段 | 类型 | 含义 |
|---|---|---|
| `Guid` | varchar(50) | 全局唯一标识（主键） |
| `BillNo` | varchar(50) | 单据编号 |
| `BillDate` | datetime | 单据日期 |
| `IsAuditing` | bit | 是否已审核 |
| `AuditingName` | varchar(50) | 审核人姓名 |
| `OPERATORGUID` | varchar(50) | 制单人GUID（→ Operators，473 张表使用） |
| `STOCKID` | varchar(50) | 仓库ID |
| `AUDITINGDATE` | datetime | 审核日期 |
| `ORDERTYPE` | varchar(20) | 订单类型 |
| `xsxm` | varchar(1000) | 销售项目 |

### `StockOrderFormDetail`

| 字段 | 类型 | 含义 |
|---|---|---|
| `Guid` | varchar(50) | 全局唯一标识（主键） |
| `HH` | varchar(50) | 货号 |
| `AmountTax` | decimal(18,5) | 含税金额 |
| `BatchNo` | varchar(50) | 批号 |
| `IsAuditing` | bit | 是否已审核 |
| `AUDITINGGUID` | varchar(50) | 审核人GUID（→ Operators） |
| `SUPPLIERCODE` | varchar(50) | 供应商编码 |
| `LASTPURCHASEINDATE` | datetime | 上次进货日期 |
| `PH` | varchar(100) | 批号 |
| `XQ` | date | 效期 |
| `SCRQ` | date | 生产日期 |

## 库存

### `STOCKBALANCE`

| 字段 | 类型 | 含义 |
|---|---|---|
| `HH` | varchar(50) | 货号 |
| `BRANCHGUID` | varchar(50) | 机构编码 |
| `SL` | varchar(50) | 数量 |
| `ISTRAN` | decimal(1,0) | 是否已处理 |
| `TRANDATE` | date | 业务日期 |

---

## 全局字段命名规律（跨表通用）

本库字段命名有几套并存的风格，识别后可减少查询次数：

| 规律 | 例子 | 含义 |
|---|---|---|
| `*Guid` / `*GUID` | `BranchGuid`, `MaterielGuid` | **不一定是真 GUID**。`MaterielGuid` 存商品编码，`BranchGuid` 存机构 GUID |
| `SUB*` 前缀 | `SUBFHD`, `SUBPHK`, `SUBBH` | SUB 是雨诺的模块前缀；`SUBBH` = 机构编号 |
| `Is*` / `IS*` | `IsForbidden`, `ISTRAN` | 布尔标志，`bit` 类型 |
| `F*` 前缀 | `FCash`, `FChange` | 财务/期初类字段 |
| `*Amount` / `*AMOUNT` | `Amount`, `PAZFAMOUNT` | 金额，多数是 `decimal(18,4)` |
| `*Date` / `*DATE` | `BillDate`, `TRANDATE` | 日期，注意有的是 `datetime` 有的是 `date` |

> ⚠️ **不要靠命名推断类型**：`MaterielGuid` 看着像 GUID 实际是编码，
> `WarehouseGuid` 全表只有一个值 `'1'`。一律用 `sample_data` 验证。
