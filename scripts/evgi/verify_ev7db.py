# -*- coding: utf-8 -*-
"""ตรวจฐาน EV7 Taxi (SQL Server · LOB_DB_PROD · ฐาน EV7) แบบเบา — ไม่สแกนตาราง GPS ใหญ่ · นับ/สรุปเท่านั้น

    python scripts/evgi/verify_ev7db.py   → _out/ev7_tables.csv · _out/ev7_columns.csv · _out/ev7_verify.json

กติกาฐานนี้: นับแถวด้วย sys.partitions (ไม่ COUNT(*) ตารางใหญ่) · WITH (NOLOCK) · ตารางที่ > 3M แถวไม่ query เนื้อข้อมูล
"""
import json
import sys
import time
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import db  # noqa: E402

OUT = Path(__file__).parent / "_out"
BIG = 3_000_000
ID13 = "REPLACE(REPLACE(LTRIM(RTRIM({c})),'-',''),' ','')"


def run(cn, sql):
    cur = cn.cursor()
    t0 = time.time()
    cur.execute(sql)
    cols = [d[0] for d in cur.description]
    rows = cur.fetchall()
    time.sleep(0.5)
    return cols, rows, time.time() - t0


def main():
    cn = db.connect("ev7", timeout=60)
    cols, rows, _ = run(cn, """
        SELECT t.name, SUM(p.rows) AS rows_, CAST(SUM(a.used_pages) * 8 / 1024.0 AS decimal(12,1)) AS mb,
               t.create_date, t.modify_date
        FROM sys.tables t
        JOIN sys.partitions p ON p.object_id = t.object_id AND p.index_id IN (0, 1)
        JOIN (SELECT container_id, SUM(used_pages) used_pages FROM sys.allocation_units GROUP BY container_id) a
             ON a.container_id = p.partition_id
        GROUP BY t.name, t.create_date, t.modify_date ORDER BY rows_ DESC""")
    tb = pd.DataFrame.from_records([tuple(r) for r in rows], columns=cols)
    tb.to_csv(OUT / "ev7_tables.csv", index=False, encoding="utf-8-sig")
    cols, rows, _ = run(cn, """SELECT TABLE_NAME, COLUMN_NAME, ORDINAL_POSITION, DATA_TYPE, CHARACTER_MAXIMUM_LENGTH, IS_NULLABLE
                               FROM INFORMATION_SCHEMA.COLUMNS ORDER BY TABLE_NAME, ORDINAL_POSITION""")
    co = pd.DataFrame.from_records([tuple(r) for r in rows], columns=cols)
    co.to_csv(OUT / "ev7_columns.csv", index=False, encoding="utf-8-sig")
    _, ver, _ = run(cn, "SELECT @@VERSION")
    print(ver[0][0].splitlines()[0])
    print(f"{len(tb)} tables · {int(tb.rows_.sum()):,} rows · {float(tb.mb.sum()):,.0f} MB · empty {int((tb.rows_ == 0).sum())}")
    print(tb.head(25).to_string(index=False))

    small = set(tb.loc[tb.rows_ < BIG, "name"])
    checks = {
        "customer_operation": f"""
            SELECT COUNT(*) n, SUM(CASE WHEN LEN({ID13.format(c='identitycard')}) = 13 THEN 1 ELSE 0 END) id_13,
                   COUNT(DISTINCT NULLIF({ID13.format(c='identitycard')}, '')) id_distinct,
                   MIN(CAST(contract_date AS date)) first_contract, MAX(CAST(contract_date AS date)) last_contract
            FROM dbo.EV7_CUSTOMER_OPERATION WITH (NOLOCK)""",
        "contract_info": f"""
            SELECT COUNT(*) n, COUNT(DISTINCT CONTRACT_NO) contracts,
                   SUM(CASE WHEN LEN({ID13.format(c='CITIZEN_ID')}) = 13 THEN 1 ELSE 0 END) citizen_13,
                   SUM(CASE WHEN NULLIF(LTRIM(RTRIM(PHONE)),'') IS NOT NULL THEN 1 ELSE 0 END) phone
            FROM dbo.EV7_ContractInformation WITH (NOLOCK)""",
        "customer_card": """
            SELECT COUNT(DISTINCT CONTRACT_NO) contracts, COUNT(*) installments,
                   MIN(DUE_DATE) first_due, MAX(DUE_DATE) last_due
            FROM dbo.EV7_CUSTOMER_CARD WITH (NOLOCK)""",
    }
    res = {"tables": len(tb), "rows": int(tb.rows_.sum())}
    for name, sql in checks.items():
        try:
            c, r, sec = run(cn, sql)
            res[name] = dict(zip(c, [str(v) for v in r[0]]))
            print(f"\n== {name} ({sec:.1f}s)\n  ", res[name])
        except Exception as e:
            res[name] = {"error": str(e)[:300]}
            print(f"\n== {name} ERROR {str(e)[:250]}")
    cn.close()
    (OUT / "ev7_verify.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\nsmall tables (content-checked allowed):", len(small))


if __name__ == "__main__":
    main()
