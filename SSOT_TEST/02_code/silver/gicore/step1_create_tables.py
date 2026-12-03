# -*- coding: utf-8 -*-
"""
สร้างตาราง clean ของ GI Core บนเครื่อง 250 (schema silver ของเรา · โครงคอลัมน์เดียวกับ CRM)

    python step1_create_tables.py           แสดง SQL อย่างเดียว (ไม่สร้าง)
    python step1_create_tables.py --apply   สร้างจริง (ที่มีแล้วข้าม)

  silver.gicore_customers   ← raw_gicore.customers   1 แถว = 1 record · key = src_id (id_customer เดิม)
  silver.gicore_taxi        ← raw_gicore.taxi        key = src_id (id_taxi เดิม) · link_id = id_cus_2
  silver.v_gicore_record    view รวม 2 ตาราง + src_table
  ผลซ้ำภายในตาราง (silver_id) / ข้าม BU (master_id) อยู่ใน gold.customer_xref (src_bu = 'gicore')
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(os.path.dirname(HERE))]   # silver\gicore · 02_code
import gicore_config as C  # noqa: E402
from ssot.layer_common import target_connect  # noqa: E402
from ssot.silver_record import COLUMNS, SILVER_BODY  # noqa: E402

COLS = [c for c in COLUMNS if c != "src_table"]
VIEW_SQL = f"CREATE VIEW {C.RECORD_VIEW} AS\n" + "\nUNION ALL\n".join(
    f"SELECT '{t}' AS src_table, {', '.join(COLS)} FROM silver.{C.TARGET[t]}" for t in C.SOURCES)

DDL = ["IF SCHEMA_ID('silver') IS NULL EXEC('CREATE SCHEMA silver')"]
for t in C.SOURCES:
    tb = C.TARGET[t]
    DDL.append(f"""IF OBJECT_ID('silver.{tb}') IS NULL
CREATE TABLE silver.{tb} (
{SILVER_BODY}
    cleaned_at       datetime2(0)   NOT NULL CONSTRAINT df_{tb}_cleaned DEFAULT SYSDATETIME(),
    CONSTRAINT pk_{tb} PRIMARY KEY CLUSTERED (src_id))""")
DDL.append(f"IF OBJECT_ID('{C.RECORD_VIEW}') IS NULL EXEC('" + VIEW_SQL.replace("'", "''") + "')")

if __name__ == "__main__":
    for s in DDL:
        print(s + "\n")
    if "--apply" not in sys.argv:
        print("(ยังไม่สร้าง — ใส่ --apply เพื่อสร้างจริง)")
        sys.exit()
    tc = target_connect()
    for s in DDL:
        tc.cursor().execute(s)
    tc.commit()
    print("สร้างแล้ว (ที่มีอยู่แล้วข้าม)")
