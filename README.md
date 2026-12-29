# rainuo-erp Skill

雨诺 ERP 数据分析 Skill，与 [`rainuo-mcp`](https://github.com/libaoliang34/rainuo-mcp) 配套使用。

## 定位

```
┌──────────────────┐        ┌──────────────────┐        ┌──────────────┐
│ 本 Skill          │──────▶│ AI Agent          │──────▶│ rainuo-mcp   │
│ 业务语义/口径/流程 │        │ (Hermes/Claude)   │        │ 工具+安全边界 │
└──────────────────┘        └──────────────────┘        └──────┬───────┘
                                                                │
                                                         ┌──────▼───────┐
                                                         │ SQL Server   │
                                                         │ MYT (275GB)  │
                                                         └──────────────┘
```

| | 负责什么 | 为什么这样分 |
|---|---|---|
| **Skill** | 业务词→表的语义、销售额三口径、9 个陷阱的「为什么」、七步工作流、汇报规范 | 纯文档，可版本化、可 review、改一行不用重新部署 |
| **MCP** | 工具能力、只读校验、行数限额、语义 lint | 服务端强制，模型无法绕过 |

**关键**：Skill 里的规则如果只写在文档里，模型可能不遵守；
凡是「必须强制」的（如禁止 `SUM(主表.Amount)`），都已在 MCP 的
`inspect_sql` 里做成了机器校验。Skill 负责解释「为什么」，MCP 负责「不允许」。

## 与旧版 `rainuo-db-skill` 的区别

| | 旧版（`Rainuo/rainuo-db-skill/`） | 本版 |
|---|---|---|
| 定位 | 静态知识库（37 文件 / 229 KB） | 编排指南（1 文件 / ~20 KB） |
| 表结构 | 内置 20 张表的完整字段清单 | **不内置**，用 MCP 的 `describe_table` 实时取 |
| 字段含义 | 850 条字段名字典 | **不内置**，用 `search_schema` + `sample_data` |
| 适用场景 | AI 能主动读多文件的 Agent（Claude Code） | 单文件 `AGENTS.md` 场景 / MCP 客户端 |

**为什么瘦身**：MCP 的 `describe_table` / `search_schema` / `sample_data` 已经能
实时拿到 schema 和真实数据，Skill 再存一份就会**不一致**（库里加字段，Skill 不知道）。
旧版保留作为深度参考资料，本版是运行时用的精简版。

## 安装

### Hermes Agent

```toml
# HERMES_HOME/config.toml
[skills]
external_dirs = [
  "/data/repos/rainuo-mcp-skill",   # 本 Skill（SKILL.md 在根目录）
]
```

Skill 与 MCP 独立部署：改 Skill 只需更新文件（热加载或重启 Agent），
改 MCP 才需重建容器。

### Claude Code / Claude Desktop / Cursor

把 `SKILL.md` 作为项目级指令文件放到工作区根目录，或按客户端要求
重命名为 `AGENTS.md` / `CLAUDE.md`。

### 其他 MCP 客户端

将 `SKILL.md` 内容作为 system prompt 的一部分，或放进项目的 `AGENTS.md`。

## 配套 MCP 启动

```bash
# 在 rainuo-mcp 目录
cp .env.example .env      # 填 RAINUO_API_TOKEN / RAINUO_DB_*
docker compose up -d
curl http://127.0.0.1:8091/readyz
```

MCP 客户端配置：

```json
{
  "mcpServers": {
    "rainuo": {
      "type": "http",
      "url": "http://127.0.0.1:8091/mcp",
      "headers": { "Authorization": "Bearer <RAINUO_API_TOKEN>" }
    }
  }
}
```

## 验证闭环

`scripts/skill_loop.py` 验证「AI 按 SKILL.md 行动能否拿到正确答案」——
不是测工具能否调用（那是 MCP 的 `e2e.py`），而是测**组合效果**。

```bash
cd rainuo-mcp-skill
python scripts/skill_loop.py
```

覆盖 5 个场景、18 项检查：

| 场景 | 验证内容 |
|---|---|
| 1. 七步工作流 | 按 Skill 第 5 节顺序调用工具，能否产出正确的门店排名 |
| 2. 三口径 | `get_business_rules` + 实测金额，与 Skill 附录基线比对（±10%） |
| 3. 陷阱拦截 | Skill 第 4 节列的 4 类错误写法，`inspect_sql` 是否都能挡住 |
| 4. 诚实边界 | 客户维度是否被明确标记为不可用（而非返回误导性 0 行） |
| 5. 工具编排 | `batch_metadata` 批量取结构是否生效 |

实测输出（2026-12-30）：

```
[PASS] 步骤2 search_schema 命中 POSSellOutDetail
[PASS] 步骤3 describe_table 拿到 4 个关键字段
[PASS] 步骤4 sample_data 看到中文门店名
[PASS] 步骤5 inspect_sql 通过（无 error）
[PASS] 步骤6 执行成功并出数
[PASS] 步骤7 门店 TOP1 是西安店
[PASS] 步骤7 TOP1 金额与基线一致（±10%）
        → 直营-Toppop隐形眼镜（西安店）  2,758,011.31  单数 99238
[PASS] 实收销售额与基线一致（±10%）
        → 实收 171,503,254.32（基线 171,320,437.26）
[PASS] 拦截 A-1 MATERIELGUID 错误关联 → BROKEN_JOIN
[PASS] 拦截 B-1 主表 Amount → METRIC_TRAP
[PASS] 拦截 B-2 负数当退货 → NEGATIVE_AMOUNT_AS_RETURN
[PASS] 拦截 C-1 大表无过滤 → FULL_SCAN_RISK
[PASS] search_schema('客户') 明确告知 0 匹配
[PASS] inspect_sql 拦截客户维度 JOIN → BROKEN_JOIN
检查项 18   失败 0
```

## Skill 内容结构

| 节 | 内容 | 何时看 |
|---|---|---|
| 0 | 心智模型（Skill 与 MCP 的分工） | 第一次用 |
| 1 | 三条硬事实（71% 空表 / 5.78 亿行 / 只读） | 写 SQL 前 |
| 2 | 业务词→表速查 | 不知道查哪张表 |
| 3 | **销售额三口径** | 回答任何金额问题前 |
| 4 | **九个实测陷阱** | 写 SQL 时 |
| 5 | **七步工作流** | 每个查询都走 |
| 6 | SQL 模板（5 个常用场景） | 直接改 |
| 7 | 汇报规范（结论+口径+不确定性） | 输出前 |
| 8 | 工具编排顺序 | 不确定调哪个工具 |
| 9 | 常见问题的正确答法 | 对照检查 |
| 10 | 什么时候该说「不知道」 | 遇到边界 |
| 附录 | 基线数字（自查用） | 结果偏离时 |

## 维护

### 什么时候该改 Skill

| 触发 | 改哪节 |
|---|---|
| 发现新的数据陷阱 | 第 4 节 + 同步加到 MCP 的 `BusinessKnowledge.cs` |
| 业务口径变化（如新增促销类型） | 第 3 节 + `get_business_rules` 工具 |
| 新增常用 SQL 场景 | 第 6 节 |
| 基线数字漂移超过 10% | 附录（同时检查是否数据本身变了） |

### 改完必须做的

```bash
python scripts/skill_loop.py     # 18 项检查必须全过
```

**注意**：凡是 Skill 里写成「必须/禁止」的规则，都应同步到 MCP 的
`SqlInspector` 或 `BusinessKnowledge` 里做机器校验——文档约束不如代码约束可靠。

## 已知局限

Skill 明确列出以下问题**当前无法回答**，遇到时应当如实告知用户：

- 客户维度分析（`CustomerGuid` 与任何客户表 0 匹配）
- 会员分析（`VIPCODE` / `MemberGuid` 全表为空）
- 库存准确口径（`STOCKBALANCE` 是快照还是流水未验证）
- 采购口径（`StockOrderForm` / `SUBRKD` 未验证）
- 毛利率（成本类字段实测全为 0）
- `BillType` 枚举含义（无字典表）

## 协议

MIT
