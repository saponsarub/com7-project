# -*- coding: utf-8 -*-
"""
สร้างตาราง mapping ให้ทีม MKT: gold.mkt_crm_map (ไม่แตะตารางหรือ dashboard เดิมของ MKT)

วิธีใช้:
    python build_mkt_map.py            แสดง SQL อย่างเดียว
    python build_mkt_map.py --apply    สร้างตาราง (ครั้งแรก) และเติมข้อมูลใหม่ทั้งตาราง

ตาราง:
- 1 แถว = 1 cuscode
- unique_customer_id = gold.customer_master.master_id (เลขเดียวกัน = คนเดียวกัน)
- is_main = 1 คือแถวหลักของคน ตรงกับ cuscode / crm_id ใน gold.customer_master
- match_by = รหัสกฎที่ใช้รวม ดูคำอธิบายใน gold.match_rule
- ชื่อ นามสกุล อีเมล เบอร์ ถูกซ่อนตั้งแต่ตอนสร้าง (3 ตัวแรก + xxxxx)

วิธีใช้ฝั่ง MKT:
    นับคนจริง    COUNT(DISTINCT unique_customer_id) หรือ COUNT(*) WHERE is_main = 1
    รวมยอดตามคน  JOIN ตารางเดิมด้วย cuscode แล้ว GROUP BY unique_customer_id

ต้องรันหลัง run_gold.py ทุกอย่างคำนวณบนเครื่อง 250
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))  # 02_code
sys.stdout.reconfigure(encoding="utf-8")

from ssot.identity import write_rule_ref  # noqa: E402
from ssot.layer_common import target_connect  # noqa: E402

TABLE = "gold.mkt_crm_map"

# สร้างตาราง (ถ้ายังไม่มี) และแปลงตารางรุ่นเก่าให้เป็นแบบปัจจุบัน
DDL = f"""
IF OBJECT_ID('{TABLE}') IS NOT NULL AND COL_LENGTH('{TABLE}', 'is_member') IS NULL
    DROP TABLE {TABLE};
IF OBJECT_ID('{TABLE}') IS NOT NULL AND (SELECT TYPE_NAME(system_type_id) FROM sys.columns
    WHERE object_id = OBJECT_ID('{TABLE}') AND name = 'match_by') = 'nvarchar'
BEGIN TRUNCATE TABLE {TABLE}; ALTER TABLE {TABLE} ALTER COLUMN match_by varchar(4) NOT NULL; END
IF OBJECT_ID('{TABLE}') IS NULL
CREATE TABLE {TABLE} (
    cuscode            varchar(50)   NOT NULL PRIMARY KEY,  -- รหัสลูกค้า ITEC
    crmid              varchar(20)   NULL,                  -- รหัสสมาชิก CRM
    is_member          bit           NOT NULL,              -- 1 = มี crmid
    unique_customer_id bigint        NULL,                  -- เลขเดียวกัน = คนเดียวกัน
    is_main            bit           NOT NULL,              -- 1 = แถวหลักของคนนั้น
    cuscode_count      int           NOT NULL,              -- คนนี้มีกี่ cuscode
    match_by           varchar(4)    NOT NULL,              -- รหัสกฎ ดูใน gold.match_rule
    cuscode_shared     bit           NOT NULL,              -- 1 = cuscode นี้ผูกกับมากกว่า 1 crmid
    first_name         nvarchar(10)  NULL,                  -- ซ่อนแล้ว
    last_name          nvarchar(10)  NULL,
    email              nvarchar(10)  NULL,
    phone              varchar(10)   NULL,
    updated_at         datetime2(0)  NOT NULL
);
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = 'ix_mkt_crm_map_unique' AND object_id = OBJECT_ID('{TABLE}'))
    CREATE INDEX ix_mkt_crm_map_unique ON {TABLE} (unique_customer_id) INCLUDE (is_main);
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = 'ix_mkt_crm_map_crmid' AND object_id = OBJECT_ID('{TABLE}'))
    CREATE INDEX ix_mkt_crm_map_crmid ON {TABLE} (crmid);
"""

# ซ่อนข้อความ: เหลือ 3 ตัวแรก + xxxxx (ถ้ายาวไม่เกิน 3 ตัว เหลือตัวแรกตัวเดียว)
MASK = ("CASE WHEN NULLIF(LTRIM(RTRIM({c})), '') IS NULL THEN NULL "
        "ELSE LEFT(LTRIM(RTRIM({c})), CASE WHEN LEN(LTRIM(RTRIM({c}))) <= 3 THEN 1 ELSE 3 END) + 'xxxxx' END")

# เติมข้อมูล
#   m: สมาชิกทุกคนที่มี cuscode และ master_id ของเขา
#   1 cuscode มี 2 crmid ได้ ให้ใช้ crmid ที่อัปเดตล่าสุด
#   แถวหลักของคน = cuscode เดียวกับใน gold.customer_master
#   คนที่มี cuscode เดียว match_by = NONE
FILL = f"""
TRUNCATE TABLE {TABLE};
WITH m AS (
    SELECT LTRIM(RTRIM(mb.itec_cuscode)) AS cuscode, LTRIM(RTRIM(mb.member_id)) AS crmid,
           x.master_id, x.match_rule, mb.updated_at,
           ROW_NUMBER() OVER (PARTITION BY LTRIM(RTRIM(mb.itec_cuscode)) ORDER BY mb.updated_at DESC, mb.member_id) AS rn_cus,
           COUNT(*)     OVER (PARTITION BY LTRIM(RTRIM(mb.itec_cuscode))) AS n_crmid
    FROM raw_crm.members mb WITH (NOLOCK)
    JOIN gold.customer_xref x WITH (NOLOCK)
      ON x.src_bu = 'crm' AND x.src_table = 'members' AND x.src_id = mb.id
    WHERE NULLIF(LTRIM(RTRIM(mb.itec_cuscode)), '') IS NOT NULL
), c AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY master_id ORDER BY updated_at DESC, cuscode) AS rn_person,
              COUNT(*)     OVER (PARTITION BY master_id) AS n_cus
    FROM m WHERE rn_cus = 1
)
INSERT INTO {TABLE} (cuscode, crmid, is_member, unique_customer_id, is_main, cuscode_count, match_by, cuscode_shared,
                     first_name, last_name, email, phone, updated_at)
SELECT c.cuscode, c.crmid, 1, c.master_id,
       CASE WHEN c.cuscode = g.cuscode THEN 1 ELSE 0 END,
       c.n_cus,
       CASE WHEN c.n_cus = 1 THEN 'NONE' ELSE ISNULL(c.match_rule, 'BASE') END,
       CASE WHEN c.n_crmid > 1 THEN 1 ELSE 0 END,
       {MASK.format(c="g.first_name")}, {MASK.format(c="g.last_name")}, {MASK.format(c="g.email")}, {MASK.format(c="g.phone")},
       SYSDATETIME()
FROM c
LEFT JOIN gold.customer_master g WITH (NOLOCK) ON g.master_id = c.master_id;
"""

# ตรวจความเชื่อมกับ gold.customer_master (ทุกค่าควรเป็น 0)
#   no_master       เลขคนที่ไม่มีใน master
#   main_mismatch   แถวหลักที่ cuscode / crm_id ไม่ตรงกับ master
#   bad_main_count  คนที่มีแถวหลักไม่ใช่ 1 แถว
CHECK = f"""
SELECT SUM(CASE WHEN g.master_id IS NULL THEN 1 ELSE 0 END)                                          AS no_master,
       SUM(CASE WHEN m.is_main = 1 AND (g.cuscode <> m.cuscode OR g.crm_id <> m.crmid) THEN 1 ELSE 0 END) AS main_mismatch,
       (SELECT COUNT(*) FROM (SELECT unique_customer_id FROM {TABLE} GROUP BY unique_customer_id
                              HAVING SUM(CAST(is_main AS int)) <> 1) x)                               AS bad_main_count
FROM {TABLE} m LEFT JOIN gold.customer_master g WITH (NOLOCK) ON g.master_id = m.unique_customer_id"""

SUMMARY = f"""
SELECT COUNT(*), SUM(CAST(is_member AS int)), COUNT(DISTINCT unique_customer_id), SUM(CAST(is_main AS int)),
       SUM(CASE WHEN cuscode_count > 1 THEN 1 ELSE 0 END), SUM(CAST(cuscode_shared AS int)),
       SUM(CASE WHEN unique_customer_id IS NULL THEN 1 ELSE 0 END), SUM(CASE WHEN first_name IS NULL THEN 1 ELSE 0 END)
FROM {TABLE}"""


def check_gold_ready(cur):
    """หยุดถ้า gold ยังไม่พร้อม"""
    no_master = cur.execute("SELECT COUNT_BIG(*) FROM gold.customer_xref WITH (NOLOCK) "
                            "WHERE src_bu = 'crm' AND src_table = 'members' AND master_id IS NULL").fetchone()[0]
    master_rows = cur.execute("SELECT COUNT_BIG(*) FROM gold.customer_master WITH (NOLOCK)").fetchone()[0]
    has_cuscode_col = cur.execute("SELECT COL_LENGTH('gold.customer_master', 'cuscode')").fetchone()[0]
    cuscode_rows = 0
    if has_cuscode_col:
        cuscode_rows = cur.execute("SELECT COUNT_BIG(cuscode) FROM gold.customer_master WITH (NOLOCK)").fetchone()[0]

    if not cuscode_rows:
        raise SystemExit("gold.customer_master ยังไม่มี cuscode → รัน run_gold.py (เวอร์ชัน 27 พ.ย. 2026 ขึ้นไป) ก่อน")
    if no_master or not master_rows:
        raise SystemExit(f"gold ยังไม่ครบ (members ไม่มี master_id {no_master:,} · customer_master {master_rows:,} แถว) "
                         "→ รัน run_gold.py ให้จบก่อน")


def print_summary(cur, seconds):
    r = cur.execute(SUMMARY).fetchone()
    print(f"{TABLE}: cuscode {r[0]:,} (สมาชิก {r[1]:,}) · คนจริง {r[2]:,} (แถวหลัก {r[3]:,}) · "
          f"cuscode ที่อยู่ในกลุ่มซ้ำ {r[4]:,} · cuscode ผูกหลาย crmid {r[5]:,} · ไม่มีเลขคน {r[6]:,} · ไม่มีชื่อ {r[7]:,} · "
          f"{seconds:.0f}s")

    k = cur.execute(CHECK).fetchone()
    result = "ผ่าน" if not any(k) else "ไม่ผ่าน ต้องดู"
    print(f"เชื่อมกับ gold.customer_master: เลขคนไม่มีใน master {k[0]:,} · แถวหลักไม่ตรง cuscode/crm_id ของ master {k[1]:,} · "
          f"คนที่แถวหลัก ≠ 1 {k[2]:,}  {result}")

    print("\nmatch_by:")
    rows = cur.execute(f"SELECT m.match_by, r.rule_name, COUNT(*) FROM {TABLE} m "
                       "LEFT JOIN gold.match_rule r ON r.code = m.match_by "
                       "GROUP BY m.match_by, r.rule_name ORDER BY 3 DESC").fetchall()
    for code, name, n in rows:
        print(f"  {code:5} {name or '(ไม่มีในตาราง match_rule)':32} {n:>12,}")


def main():
    if "--apply" not in sys.argv:
        print(DDL, FILL, SUMMARY, CHECK, sep="\n")
        print("-- แสดง SQL เท่านั้น · สร้างจริง: python build_mkt_map.py --apply")
        return

    tc = target_connect()
    cur = tc.cursor()
    check_gold_ready(cur)

    t0 = time.time()
    write_rule_ref(cur)  # ตาราง gold.match_rule
    cur.execute(DDL)
    cur.execute(FILL)
    tc.commit()
    print_summary(cur, time.time() - t0)


if __name__ == "__main__":
    main()
