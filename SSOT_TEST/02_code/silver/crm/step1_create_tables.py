# -*- coding: utf-8 -*-
"""
สร้าง schema silver + ตาราง clean ของ CRM บนเครื่อง 250 (ฐาน _db1_ · schema ของเราเอง · ไม่แตะ dbo / ci / dim ...)
**clean แยกตามตารางต้นทาง** (ตามแผนในสไลด์: customer_master · members · member_auth นับ/clean แยกกัน) · โครงคอลัมน์เดียวกัน
ตาราง GOLD (customer_xref · customer_master · id_merge_log) สร้างด้วย 02_code\\gold\\step1_create_tables.py

    python step1_create_tables.py           แสดง SQL อย่างเดียว (ไม่สร้าง)
    python step1_create_tables.py --apply   สร้างจริง (ที่มีแล้วข้าม)

  silver.crm_customer_master   ← raw_crm.customer_master   1 แถว = 1 record · key = src_id (เลขเดิม)
  silver.crm_members           ← raw_crm.members
  silver.crm_member_auth       ← raw_crm.member_auth        (ไม่มีชื่อ/วันเกิด · ชื่ออยู่ที่ members ผ่าน link_id)
  silver.v_crm_record          view รวม 3 ตาราง + src_table (ให้ขั้นจับคู่/gold อ่านทีเดียว · ไม่เก็บข้อมูลซ้ำ)
  ผลซ้ำภายในตาราง (silver_id) อยู่ใน gold.customer_xref
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(os.path.dirname(HERE))]   # silver\crm · 02_code
import crm_config as C  # noqa: E402
from ssot.silver_record import COLUMNS, SILVER_BODY  # noqa: E402
from ssot.layer_common import target_connect  # noqa: E402

BODY = SILVER_BODY          # โครงคอลัมน์ silver ชุดเดียวกันทุก BU (ssot/silver_record.py)

COLS = [c for c in COLUMNS if c != "src_table"]
VIEW_SQL = "CREATE VIEW silver.v_crm_record AS\n" + "\nUNION ALL\n".join(
    f"SELECT '{t}' AS src_table, {', '.join(COLS)} FROM silver.{C.TARGET[t]}" for t in C.SOURCES)

DDL = ["IF SCHEMA_ID('silver') IS NULL EXEC('CREATE SCHEMA silver')"]
for t in C.SOURCES:
    tb = C.TARGET[t]
    DDL.append(f"""IF OBJECT_ID('silver.{tb}') IS NULL
CREATE TABLE silver.{tb} (
{BODY}
    cleaned_at       datetime2(0)   NOT NULL CONSTRAINT df_{tb}_cleaned DEFAULT SYSDATETIME(),
    CONSTRAINT pk_{tb} PRIMARY KEY CLUSTERED (src_id))""")
DDL.append("IF OBJECT_ID('silver.v_crm_record') IS NULL EXEC('" + VIEW_SQL.replace("'", "''") + "')")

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
