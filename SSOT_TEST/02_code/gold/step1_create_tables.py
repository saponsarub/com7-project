# -*- coding: utf-8 -*-
"""
สร้าง schema gold + ตาราง บนเครื่อง 250 (ฐาน _db1_ · schema ของเราเอง · ไม่แตะ dbo / ci / dim ...)
ใช้ร่วมทุก BU (ตอนนี้ CRM) · ตาราง silver.<bu>_record สร้างด้วย 02_code\\silver\\<bu>\\step1_create_tables.py

    python step1_create_tables.py           แสดง SQL อย่างเดียว (ไม่สร้าง)
    python step1_create_tables.py --apply   สร้างจริง (ที่มีแล้วข้าม)

  gold.customer_xref    1 แถว = 1 record ต้นทาง → silver_id (ซ้ำภายในตาราง) + master_id (ซ้ำข้ามตาราง/BU) ← ตารางอ้างอิงเลขเดิม
  gold.customer_master  1 แถว = 1 คน · master_id ใหม่ + ค่าที่ดีที่สุดของกลุ่ม + crm_id / cuscode หลัก
  gold.id_merge_log     silver_id / master_id ที่ถูกรวม/แยกข้ามรอบ: old_id → new_id
  gold.match_rule       คำอธิบายรหัสกฎ R0–R7 · BASE · NONE (ใช้แปล silver_rule · match_rule · mkt_crm_map.match_by)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # 02_code
from ssot.layer_common import target_connect  # noqa: E402
from ssot.identity import RULE_REF_DDL  # noqa: E402
from ssot.survivor import ATTR_DDL, ID_COLS_ALTER, ID_COLS_DDL  # noqa: E402

DDL = [
    "IF SCHEMA_ID('gold') IS NULL EXEC('CREATE SCHEMA gold')",
    """IF OBJECT_ID('gold.customer_xref') IS NULL
CREATE TABLE gold.customer_xref (
    src_bu           varchar(20)    NOT NULL,   -- crm · gicore · k2 · itos · itec · d365
    src_table        varchar(30)    NOT NULL,
    src_id           bigint         NOT NULL,   -- เลขลูกค้าเดิม
    silver_id        bigint         NULL,       -- คนเดียวกัน "ภายในตารางเดียวกัน" (silver) · คงที่ข้ามรอบ
    silver_rule      varchar(3)     NULL,       -- กฎที่ทำให้รวมภายในตาราง (R0–R7) · NULL = ไม่ซ้ำ
    master_id        bigint         NULL,       -- คนเดียวกัน "ข้ามตาราง/ข้าม BU" (gold) · คงที่ข้ามรอบ
    match_rule       varchar(3)     NULL,       -- กฎที่ทำให้รวมข้ามตาราง
    match_layer      varchar(2)     NULL,       -- L0 link · L1 เลขบัตร · L2 ชื่อ+วันเกิด · L3 เบอร์ · L4 อีเมล
    run_id           bigint         NOT NULL,
    updated_at       datetime2(0)   NOT NULL CONSTRAINT df_customer_xref_upd DEFAULT SYSDATETIME(),
    CONSTRAINT pk_customer_xref PRIMARY KEY CLUSTERED (src_bu, src_table, src_id))""",
    """IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = 'ix_customer_xref_master')
CREATE INDEX ix_customer_xref_master ON gold.customer_xref (master_id) INCLUDE (src_bu, src_table, src_id)""",
    f"""IF OBJECT_ID('gold.customer_master') IS NULL
CREATE TABLE gold.customer_master (
    master_id        bigint         NOT NULL,
    record_type      tinyint        NOT NULL,   -- 0 = มีอย่างน้อย 1 record เป็นบุคคล
    n_records        int            NOT NULL,   -- กี่ record ต้นทางรวมเป็นคนนี้
    n_customer_master int           NOT NULL,   -- แยกตาราง CRM
    n_members        int            NOT NULL,
    n_member_auth    int            NOT NULL,
    bu_list          varchar(100)   NULL,       -- BU ที่คนนี้มีข้อมูล (crm,gicore,...)
{ID_COLS_DDL},
{ATTR_DDL},
    run_id           bigint         NOT NULL,
    CONSTRAINT pk_customer_master PRIMARY KEY CLUSTERED (master_id))""",
    ID_COLS_ALTER,                                  # ตารางเดิม (ก่อน 27 พ.ย. 2026) → เติม crm_id · cuscode · n_crm_id · n_cuscode
    RULE_REF_DDL,                                   # gold.match_rule (ข้อมูลเขียนโดย run_gold)
    """IF OBJECT_ID('gold.id_merge_log') IS NULL
CREATE TABLE gold.id_merge_log (
    log_id           bigint IDENTITY(1,1) NOT NULL,
    level            varchar(6)     NOT NULL,   -- silver (silver_id) | gold (master_id)
    src_table        varchar(30)    NULL,       -- silver: ตารางที่จับคู่ · gold: NULL
    old_id           bigint         NOT NULL,   -- เลขเดิม
    new_id           bigint         NOT NULL,   -- เลขที่ใช้แทน
    rows_moved       int            NOT NULL,
    reason           varchar(10)    NOT NULL,   -- merge (รวมกลุ่ม) | split (กลุ่มแตก)
    run_id           bigint         NOT NULL,
    logged_at        datetime2(0)   NOT NULL CONSTRAINT df_id_merge_log DEFAULT SYSDATETIME(),
    CONSTRAINT pk_id_merge_log PRIMARY KEY CLUSTERED (log_id),
    INDEX ix_id_merge_log_old (level, old_id))""",
]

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
