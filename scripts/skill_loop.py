#!/usr/bin/env python3
"""Skill + MCP 闭环验证。

不测「MCP 工具能否调用」（那有 e2e.py），而是测：
当 AI 按 SKILL.md 的指引行动时，能否真的拿到正确答案。

每个场景模拟一个真实用户问题，按 Skill 第 5 节的七步工作流执行，
最后用 Skill 附录的基线数字校验结果是否离谱。

用法：
    python scripts/skill_loop.py [--url http://127.0.0.1:8091] [--token xxx]
"""
import argparse
import json
import re
import sys
import urllib.error
import urllib.request

# ---- Skill 附录里的基线数字（2026 全年）----
BASELINE = {
    "revenue_net": 171_320_437.26,
    "revenue_gross": 260_643_414.24,
    "orders": 6_222_754,
    "quantity": 14_667_191,
    "oms_amount": 118_125_165.79,
    "js_amount": 52_172_662.07,
    "pos_amount": 1_022_923.23,
}

results = []
sid = None
BASE = ""
TOKEN = ""


def post(payload, session=None):
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "Authorization": f"Bearer {TOKEN}",
    }
    if session:
        headers["Mcp-Session-Id"] = session
    req = urllib.request.Request(
        BASE + "/mcp", data=json.dumps(payload).encode(), headers=headers, method="POST"
    )
    with urllib.request.urlopen(req, timeout=600) as r:
        return r.read().decode(), dict(r.headers)


def parse(body):
    if body.lstrip().startswith("{"):
        return json.loads(body)
    for line in body.splitlines():
        if line.startswith("data:"):
            return json.loads(line[5:].strip())
    return None


def call(tool, args):
    body, _ = post({"jsonrpc": "2.0", "id": 9, "method": "tools/call",
                    "params": {"name": tool, "arguments": args}}, sid)
    r = parse(body)
    if not r or "error" in r:
        return None
    txt = "".join(c.get("text", "") for c in r["result"].get("content", []))
    try:
        return json.loads(txt)
    except Exception:
        return {"_raw": txt[:400]}


def check(name, ok, detail=""):
    results.append((name, ok, detail))
    mark = "[PASS]" if ok else "[FAIL]"
    print(f"{mark} {name}" + (f"\n        {detail}" if detail and not ok else ""))


def within(actual, expected, tol=0.10):
    """基线比对：允许 10% 漂移（数据在增长）。"""
    if actual is None or expected is None or expected == 0:
        return False
    return abs(actual - expected) / abs(expected) <= tol


def scenario(title):
    print("\n" + "=" * 74)
    print(f"### {title}")
    print("=" * 74)


def main():
    global sid, BASE, TOKEN

    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:8091")
    ap.add_argument("--token", default="test-token-12345")
    a = ap.parse_args()
    BASE, TOKEN = a.url.rstrip("/"), a.token

    body, hdrs = post({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
        "protocolVersion": "2024-11-05", "capabilities": {},
        "clientInfo": {"name": "skill-loop", "version": "1"}}})
    sid = hdrs.get("Mcp-Session-Id") or hdrs.get("mcp-session-id")
    post({"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}}, sid)

    # ══════════════════════════════════════════════════════════════
    # 场景 1：Skill 第 5 节「七步工作流」完整走一遍
    # ══════════════════════════════════════════════════════════════
    scenario("场景 1：七步工作流 —— 「2026 年门店销售额排名」")

    # 第 2 步：定位表
    d = call("search_schema", {"keyword": "销售额"})
    tables = d.get("suggestedTables", []) if d else []
    check("步骤2 search_schema 命中 POSSellOutDetail",
          "POSSellOutDetail" in tables, f"got {tables}")

    # 第 3 步：确认字段（columns 必须是数组，不是逗号分隔字符串）
    d = call("describe_table", {"name": "POSSellOutDetail",
                                "columns": ["SellOutGuid", "AmountTax",
                                            "SingleQuantity", "MaterielGuid"]})
    cols = [c["name"] for c in d.get("columns", [])] if d else []
    check("步骤3 describe_table 拿到 4 个关键字段",
          set(cols) >= {"SellOutGuid", "AmountTax", "SingleQuantity", "MaterielGuid"},
          f"got {cols}")

    # 第 4 步：抽样
    d = call("sample_data", {"table": "Organization", "limit": 2})
    rows = d.get("rows", []) if d else []
    has_chinese = any(re.search(r"[\u4e00-\u9fa5]", json.dumps(r, ensure_ascii=False)) for r in rows)
    check("步骤4 sample_data 看到中文门店名", has_chinese, f"rows={len(rows)}")

    # 第 5 步：审查
    sql = """SELECT TOP 5 o.Name AS 门店, SUM(d.AmountTax) AS 实收销售额,
       COUNT(DISTINCT h.Guid) AS 订单数
FROM POSSellOut h
JOIN POSSellOutDetail d ON d.SellOutGuid = h.Guid
JOIN Organization o ON o.Guid = h.BranchGuid
WHERE h.BillDate >= '2026-01-01' AND h.BillDate < '2027-01-01'
GROUP BY o.Name ORDER BY SUM(d.AmountTax) DESC"""
    d = call("inspect_sql", {"sql": sql})
    errs = [f for f in (d.get("findings") or []) if f["severity"] == "error"] if d else []
    check("步骤5 inspect_sql 通过（无 error）", bool(d) and d.get("ok") is True and not errs,
          f"errors={errs}")

    # 第 6 步：执行
    d = call("run_readonly_query", {"sql": sql, "maxRows": 5, "timeoutSeconds": 240})
    rows = d.get("rows") or [] if d else []
    check("步骤6 执行成功并出数", len(rows) > 0, f"rows={len(rows)}")

    if rows:
        top = rows[0]
        store = top.get("门店") or top.get("store") or ""
        amt = top.get("实收销售额") or top.get("amt") or 0
        check("步骤7 门店 TOP1 是西安店", "西安" in str(store), f"got {store}")
        check("步骤7 TOP1 金额与基线一致（±10%）",
              within(float(amt), 2_755_693.49), f"got {amt} vs 2,755,693")
        print(f"        → {store}  {amt:,.2f}  单数 {top.get('订单数')}")

    # ══════════════════════════════════════════════════════════════
    # 场景 2：Skill 第 3 节 —— 三口径
    # ══════════════════════════════════════════════════════════════
    scenario("场景 2：三口径 —— 毛销售额 / 实收 / 真实退货")

    d = call("get_business_rules", {"topic": "sales"})
    cals = d.get("salesCalibers", []) if d else []
    check("get_business_rules 返回 4 个口径", len(cals) >= 4, f"got {len(cals)}")
    names = [c["name"] for c in cals]
    check("口径包含「毛销售额」「实收销售额」「真实退货」",
          all(any(k in n for n in names) for k in ("毛", "实收", "退货")), f"got {names}")

    # 实测三个数字，与基线比对
    sql_net = """SELECT SUM(d.AmountTax) AS v FROM POSSellOut h
JOIN POSSellOutDetail d ON d.SellOutGuid = h.Guid
WHERE h.BillDate >= '2026-01-01' AND h.BillDate < '2027-01-01'"""
    d = call("run_readonly_query", {"sql": sql_net, "timeoutSeconds": 240})
    net = float((d.get("rows") or [{}])[0].get("v") or 0) if d else 0
    check("实收销售额与基线一致（±10%）", within(net, BASELINE["revenue_net"]),
          f"got {net:,.2f} vs {BASELINE['revenue_net']:,.2f}")
    print(f"        → 实收 {net:,.2f}（基线 {BASELINE['revenue_net']:,.2f}）")

    # ══════════════════════════════════════════════════════════════
    # 场景 3：Skill 第 4 节 —— 陷阱拦截
    # ══════════════════════════════════════════════════════════════
    scenario("场景 3：陷阱拦截 —— inspect_sql 能挡住 Skill 列出的错误")

    traps = [
        ("A-1 MATERIELGUID 错误关联",
         "SELECT COUNT(*) FROM POSSellOutDetail d JOIN ORGANIZATIONMATERIELINFO m "
         "ON m.MATERIELGUID = d.MaterielGuid", "BROKEN_JOIN"),
        ("B-1 主表 Amount", "SELECT SUM(h.Amount) FROM POSSellOut h "
                            "WHERE h.BillDate > '2026-01-01'", "METRIC_TRAP"),
        ("B-2 负数当退货", "SELECT SUM(AmountTax) FROM POSSellOutDetail "
                          "WHERE AmountTax < 0", "NEGATIVE_AMOUNT_AS_RETURN"),
        ("C-1 大表无过滤", "SELECT COUNT(*) FROM SUBFHD", "FULL_SCAN_RISK"),
    ]
    for label, bad_sql, expect in traps:
        d = call("inspect_sql", {"sql": bad_sql})
        codes = [f["code"] for f in (d.get("findings") or [])] if d else []
        check(f"拦截 {label} → {expect}", expect in codes, f"got {codes}")

    # 正确 SQL 不应误报 error
    good = """SELECT TOP 10 o.Name, SUM(d.AmountTax) AS amt
FROM POSSellOut h
JOIN POSSellOutDetail d ON d.SellOutGuid = h.Guid
JOIN Organization o ON o.Guid = h.BranchGuid
WHERE h.BillDate >= '2026-01-01' AND h.BillDate < '2027-01-01'
GROUP BY o.Name ORDER BY amt DESC"""
    d = call("inspect_sql", {"sql": good})
    errs = [f for f in (d.get("findings") or []) if f["severity"] == "error"] if d else []
    check("正确 SQL 无 error 误报", bool(d) and not errs, f"errors={errs}")

    # ══════════════════════════════════════════════════════════════
    # 场景 4：Skill 第 10 节 —— 该说「不知道」的诚实边界
    # ══════════════════════════════════════════════════════════════
    scenario("场景 4：诚实边界 —— 客户维度是否被正确标记为不可用")

    d = call("search_schema", {"keyword": "客户"})
    ev = (d.get("results") or [{}])[0].get("evidence", "") if d else ""
    check("search_schema('客户') 明确告知 0 匹配", "0 匹配" in ev, f"evidence={ev[:100]}")

    d = call("inspect_sql", {"sql": "SELECT c.Name, h.Guid FROM POSSellOut h "
                                    "JOIN GL_CUSTOM c ON c.Guid = h.CustomerGuid"})
    codes = [f["code"] for f in (d.get("findings") or [])] if d else []
    check("inspect_sql 拦截客户维度 JOIN → BROKEN_JOIN", "BROKEN_JOIN" in codes, f"got {codes}")

    # ══════════════════════════════════════════════════════════════
    # 场景 5：Skill 第 8 节 —— 工具编排
    # ══════════════════════════════════════════════════════════════
    scenario("场景 5：工具编排 -- batch_metadata 一次拿多表结构")

    d = call("batch_metadata", {"requests": [
        {"operation": "describe_table", "name": "POSSellOut", "mode": "shape"},
        {"operation": "describe_table", "name": "POSSellOutDetail", "mode": "shape"},
        {"operation": "describe_table", "name": "Organization", "mode": "shape"},
    ]})
    ok = d is not None and ("results" in (d or {}) or "items" in (d or {}))
    check("batch_metadata 批量返回 3 张表结构", ok, f"keys={list(d.keys())[:5] if d else None}")

    # ══════════════════════════════════════════════════════════════
    # 场景 6：reference 文档完整性（Skill 的语义层）
    # ══════════════════════════════════════════════════════════════
    scenario("场景 6：reference 文档 -- MCP 拿不到的语义层是否齐全")

    import os
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    required_docs = {
        "field-meanings.md": ["MaterielGuid", "WarehouseGuid", "990", "商品编码"],
        "relationships.md": ["1.0", "MaterielGuid", "SUBPHK", "目标键唯一"],
        "metrics.md": ["毛销售额", "实收销售额", "260,643,414.24"],
        "codes.md": ["1438", "681", "主键"],
        "views.md": ["83", "VW_RM_SUBPHKBF"],
        "entities.md": ["Organization", "ORGANIZATIONMATERIELINFO"],
        "fields.md": ["BranchGuid", "SUBBH"],
        "overview.md": ["SQL Server 2016", "Chinese_PRC_CI_AS"],
        "sql-generation.md": ["T-SQL", "CONVERT"],
    }

    for fname, keywords in required_docs.items():
        path = os.path.join(here, "reference", fname)
        if not os.path.exists(path):
            check(f"reference/{fname} 存在", False, "文件缺失")
            continue
        content = open(path, encoding="utf-8").read()
        missing = [k for k in keywords if k not in content]
        check(f"reference/{fname} 含关键内容", not missing,
              f"缺少 {missing}")

    # SKILL.md 必须索引到所有 reference 文档
    skill_md = open(os.path.join(here, "SKILL.md"), encoding="utf-8").read()
    unindexed = [f for f in required_docs if f"reference/{f}" not in skill_md]
    check("SKILL.md 索引了全部 reference 文档", not unindexed,
          f"未索引 {unindexed}")

    # 关联关系铁律必须写明
    check("SKILL.md 写明关联三条铁律",
          "只允许用" in skill_md and "目标键唯一" in skill_md,
          "缺少关联铁律")
    check("SKILL.md 说明视图限制（读不到源码）",
          "VIEW DEFINITION" in skill_md or "读不到视图源码" in skill_md,
          "缺少视图限制说明")

    # ---- 汇总 ----
    print("\n" + "=" * 74)
    failed = [r for r in results if not r[1]]
    print(f"检查项 {len(results)}   失败 {len(failed)}")
    if failed:
        print("\n失败明细：")
        for n, _, det in failed:
            print(f"  - {n}")
            if det:
                print(f"    {det[:200]}")
        return 1
    print("[PASS] Skill 与 MCP 闭环验证全部通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
