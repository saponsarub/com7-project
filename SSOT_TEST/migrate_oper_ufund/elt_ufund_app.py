# -*- coding: utf-8 -*-
"""
โหลดใบสมัคร UFUND (ระบบ ITOS) ไปตาราง [Public-Zone].Operation.Ufund_App บนเครื่อง 250
1 แถวต่อ 1 ใบสมัคร (application_id)

ทำไมไม่ join บน ITOS: linked server ตัดที่ 600 วินาที และตาราง INTERFACE_QUOTATIONS ช้ามาก
จึงดึงเฉพาะคอลัมน์ที่ใช้มาไว้ที่ raw_itos.ufund_* บนเครื่อง 250 ก่อน แล้วค่อย join บนเครื่อง 250
(ตรรกะเดียวกับ ufund_app.sql ยกเว้นไม่ join M_CUST_PHONE_NO / M_CUST_CUSTOMER เพราะไม่มีคอลัมน์ไหนถูกใช้)

วิธีใช้:
    python elt_ufund_app.py --step apps     ใบสมัคร R_APPLICATION ทีละเดือน      -> raw_itos.ufund_application
    python elt_ufund_app.py --step track    วันที่ reject / cancel ทีละเดือน      -> raw_itos.ufund_track
    python elt_ufund_app.py --step small    รุ่น / สาขา / ค่ากลาง                  -> raw_itos.ufund_model, _branch, _master
    python elt_ufund_app.py --step quot     ใบเสนอราคา active (ใช้เวลานาน)       -> raw_itos.ufund_quotation
    python elt_ufund_app.py --step build    join บนเครื่อง 250 -> Ufund_App
    python elt_ufund_app.py --step fast     apps + track + small + build (ไม่ดึงใบเสนอราคาใหม่)

ต้นทาง: เครื่อง K2 (profile k2) ผ่าน linked server ILOAN_DATASOURCE อ่านอย่างเดียว ห้ามใช้ NOLOCK
"""
import argparse
import datetime as dt
import decimal
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
CODE_DIR = os.path.join(os.path.dirname(HERE), "02_code")
sys.path[:0] = [CODE_DIR]
sys.stdout.reconfigure(encoding="utf-8")

import db  # noqa: E402
from ssot.layer_common import log, start_log, target_connect  # noqa: E402

RAW = "raw_itos"                              # schema ของเราบนเครื่อง 250 (ฐาน _db1_)
DB = "[Public-Zone]"
SCHEMA = "Operation"
TABLE = "Ufund_App"
LOAD = f"{DB}.{SCHEMA}.[{TABLE}_load]"        # ตารางพัก ตรวจผ่านแล้วค่อยเปลี่ยนชื่อเป็นตารางจริง
D = "[ILOAN_DATASOURCE].[dbo]."               # ตารางบน ITOS
BATCH = 50_000


# ---------- ตัวช่วย ----------

def oq(sql):
    """ห่อ SQL ด้วย OPENQUERY ให้ไปรันบน ITOS ทั้งก้อน"""
    escaped = sql.replace("'", "''")
    return f"SELECT * FROM OPENQUERY([ILOAN_DATASOURCE], '{escaped}')"


def sql_type(desc):
    """แปลงชนิดคอลัมน์จาก cursor.description เป็นชนิดของ SQL Server"""
    _, py_type, _, size, precision, scale, _ = desc
    if py_type is str:
        if size and 0 < size <= 4000:
            return f"nvarchar({size})"
        return "nvarchar(max)"
    if py_type is int:
        return "bigint" if (precision or 0) > 10 else "int"
    if py_type is decimal.Decimal:
        return f"decimal({precision},{scale})"
    if py_type is dt.datetime:
        return "datetime2"
    if py_type is dt.date:
        return "date"
    if py_type is bool:
        return "bit"
    if py_type is float:
        return "float"
    return "nvarchar(max)"


def k2(timeout):
    """ต่อเครื่อง K2  timeout = เพดานเวลาต่อคำสั่ง (0 = ไม่มีเพดาน)"""
    conn = db.connect("k2", timeout=max(timeout, 60))
    conn.timeout = timeout
    return conn


def copy(kc, tc, sql, target, create, say=""):
    """รัน SQL บน ITOS แล้วเขียนผลลงตาราง target บนเครื่อง 250 ทีละ 50,000 แถว

    create=True  ลบตารางเดิมแล้วสร้างใหม่ตามชนิดคอลัมน์ที่ได้
    say          ถ้าใส่ จะพิมพ์ความคืบหน้าทุกก้อน
    คืนค่า (จำนวนแถว, วินาที)
    """
    t0 = time.time()
    src = kc.cursor()
    src.execute(oq(sql))
    cols = [(d[0], sql_type(d)) for d in src.description]

    cur = tc.cursor()
    if create:
        col_defs = ", ".join(f"[{name}] {col_type} NULL" for name, col_type in cols)
        cur.execute(f"IF OBJECT_ID('{target}') IS NOT NULL DROP TABLE {target}")
        cur.execute(f"CREATE TABLE {target} ({col_defs})")
        tc.commit()

    col_list = ", ".join(f"[{name}]" for name, _ in cols)
    marks = ", ".join("?" * len(cols))
    insert_sql = f"INSERT INTO {target} ({col_list}) VALUES ({marks})"

    cur.fast_executemany = True
    total = 0
    while True:
        rows = src.fetchmany(BATCH)
        if not rows:
            break
        cur.executemany(insert_sql, [tuple(r) for r in rows])
        tc.commit()
        total += len(rows)
        if say:
            log(f"   {say}: {total:,} แถว · {time.time() - t0:.0f}s")
    cur.fast_executemany = False
    return total, time.time() - t0


def months(kc):
    """รายการเดือน (วันแรกของเดือน, วันแรกของเดือนถัดไป) ตั้งแต่ใบสมัครแรกถึงล่าสุด"""
    sql = oq(f"select min(DOCUMENT_DATE), max(DOCUMENT_DATE) from {D}[R_APPLICATION]")
    first, last = kc.cursor().execute(sql).fetchone()
    if isinstance(last, dt.datetime):
        last = last.date()

    result = []
    month = dt.date(first.year, first.month, 1)
    while month <= last:
        if month.month == 12:
            next_month = dt.date(month.year + 1, 1, 1)
        else:
            next_month = dt.date(month.year, month.month + 1, 1)
        result.append((month, next_month))
        month = next_month
    return result


def ranges(kc):
    """เงื่อนไขแบ่งก้อนทีละเดือน และอีกก้อนสำหรับใบที่ไม่มีวันที่"""
    result = []
    for start, end in months(kc):
        cond = f"x.DOCUMENT_DATE >= '{start:%Y-%m-%d}' and x.DOCUMENT_DATE < '{end:%Y-%m-%d}'"
        result.append((f"{start:%Y-%m}", cond))
    result.append(("null", "x.DOCUMENT_DATE is null"))
    return result


# ---------- ดึงข้อมูลดิบ ----------

APP_COLS = ("APPLICATION_ID, APP_CODE, LOAN_PRODUCT_ID, LOAN_TYPE_ID, DOCUMENT_DATE, COMP_BRANCH_CODE, TITLE, SCORING_TOTAL, "
            "STATUS, SUB_STATUS, APPROVE_CREATEDATE, APPROVE_REASON_DESC, APPROVE_REMARK, ANALYST_REASON_DESC, "
            "CANCEL_CODE, CANCEL_REMARK, QUOTATION_ID")


def step_apps(kc, tc):
    """ใบสมัคร ทีละเดือน"""
    t0 = time.time()
    columns = ", ".join("x." + c.strip() for c in APP_COLS.split(","))
    total = 0
    for i, (label, cond) in enumerate(ranges(kc)):
        sql = f"select {columns} from {D}[R_APPLICATION] x where {cond}"
        n, sec = copy(kc, tc, sql, f"{RAW}.ufund_application", create=(i == 0))
        total += n
        log(f"apps {label}: {n:,} ใบ · {sec:.0f}s · รวม {total:,}")
    log(f"apps ✓ {total:,} ใบ · {time.time() - t0:.0f}s")


def step_track(kc, tc):
    """วันที่ไม่อนุมัติ (R) และวันที่ยกเลิก (C1, C2) ของแต่ละใบ ทีละเดือน"""
    t0 = time.time()
    total = 0
    for i, (label, cond) in enumerate(ranges(kc)):
        sql = (f"select a.application_id, max(case when a.[status] = 'R' then a.create_date end) as reject_date, "
               f"max(case when a.[status] in ('C1', 'C2') then a.create_date end) as cancle_date "
               f"from {D}[R_APPLICATION_TRACK] a where a.[status] in ('R', 'C1', 'C2') "
               f"and a.application_id in (select x.application_id from {D}[R_APPLICATION] x where {cond}) group by a.application_id")
        n, sec = copy(kc, tc, sql, f"{RAW}.ufund_track", create=(i == 0))
        total += n
        log(f"track {label}: {n:,} · {sec:.0f}s")
    log(f"track ✓ {total:,} ใบที่มี reject/cancel · {time.time() - t0:.0f}s")


SMALL_TABLES = [
    (f"select MODEL_ID, MODEL_CODE, NAME_THA, BRAND_CODE, ACTIVE, UPDATE_DATE from {D}[M_Model]", "ufund_model"),
    (f"select COMPANY_BRANCH_CODE, BRANCH_ID, COMPANY_CODE, COMPANY_BRANCH_NAME from {D}[CM_M_COMPANY_BRANCH] "
     f"where LANGUAGE_TYPE = 'THA'", "ufund_branch"),
    (f"select MASTER_TYPE_ID, MASTER_ID, NAME_THA from {D}[HP_COMMON_MASTER] "
     f"where MASTER_TYPE_ID in ('CustomerTitle', 'AppSubStatus')", "ufund_master"),
]


def step_small(kc, tc):
    """ตารางเล็ก: รุ่นสินค้า, สาขา (ภาษาไทย), คำนำหน้า / สถานะย่อย"""
    for sql, target in SMALL_TABLES:
        n, sec = copy(kc, tc, sql, f"{RAW}.{target}", create=True)
        log(f"small {target}: {n:,} แถว · {sec:.1f}s")


def step_quot(kc, tc):
    """ใบเสนอราคา active โหลดลงตารางพักก่อน เสร็จแล้วค่อยเปลี่ยนชื่อ (ระหว่างโหลด ตารางเดิมยังใช้ได้)"""
    sql = f"select q.QUOTATION_ID, q.PRODUCT_SERIES, q.UPDATE_DATE from {D}[INTERFACE_QUOTATIONS] q where q.IS_ACTIVE = 1"
    n, sec = copy(kc, tc, sql, f"{RAW}.ufund_quotation_load", create=True, say="quot")
    cur = tc.cursor()
    cur.execute(f"IF OBJECT_ID('{RAW}.ufund_quotation') IS NOT NULL DROP TABLE {RAW}.ufund_quotation")
    cur.execute(f"EXEC sp_rename '{RAW}.ufund_quotation_load', 'ufund_quotation'")
    tc.commit()
    log(f"quot ✓ {n:,} แถว · {sec / 60:.1f} นาที")


def ensure_quot(tc):
    """ถ้ายังไม่เคยโหลดใบเสนอราคา สร้างตารางว่างไว้ให้ build join ได้
    คืน True ถ้ามีข้อมูลใบเสนอราคา"""
    cur = tc.cursor()
    if cur.execute(f"SELECT OBJECT_ID('{RAW}.ufund_quotation')").fetchone()[0] is None:
        cur.execute(f"CREATE TABLE {RAW}.ufund_quotation "
                    f"(QUOTATION_ID nvarchar(50) NULL, PRODUCT_SERIES nvarchar(50) NULL, UPDATE_DATE datetime2 NULL)")
        tc.commit()
        return False
    return cur.execute(f"SELECT COUNT_BIG(*) FROM {RAW}.ufund_quotation").fetchone()[0] > 0


# ---------- สร้างตาราง Ufund_App ----------
# [แก้ n] = จุดที่แก้จาก query เดิมของทีม (ดูใน ufund_app.sql)

BUILD = f"""
WITH quotation1 AS (                                    -- [แก้ 2] แถว active ล่าสุดต่อใบเสนอราคา
    SELECT QUOTATION_ID, PRODUCT_SERIES,
           ROW_NUMBER() OVER (PARTITION BY QUOTATION_ID ORDER BY UPDATE_DATE DESC, PRODUCT_SERIES DESC) AS rn
    FROM {RAW}.ufund_quotation),
branch1 AS (                                            -- [แก้ 6] COMP_BRANCH_CODE ในใบสมัครคือ BRANCH_ID (ไม่ใช่รหัสสาขา)
    SELECT CAST(BRANCH_ID AS nvarchar(20)) AS BRANCH_ID, COMPANY_BRANCH_NAME,
           ROW_NUMBER() OVER (PARTITION BY BRANCH_ID ORDER BY COMPANY_BRANCH_CODE) AS rn
    FROM {RAW}.ufund_branch WHERE BRANCH_ID IS NOT NULL),
model1 AS (                                             -- [แก้ 3] 1 แถวต่อรหัสรุ่น
    SELECT MODEL_CODE, NAME_THA, BRAND_CODE,
           ROW_NUMBER() OVER (PARTITION BY MODEL_CODE ORDER BY ACTIVE DESC, UPDATE_DATE DESC, MODEL_ID DESC) AS rn
    FROM {RAW}.ufund_model)
SELECT  appin.APPLICATION_ID AS application_id
       ,appin.APP_CODE AS application_no
       ,CAST(CAST(appin.LOAN_PRODUCT_ID AS nvarchar) + '-' + CAST(appin.LOAN_TYPE_ID AS nvarchar) AS nvarchar(61)) AS product_id
       ,CAST(appin.DOCUMENT_DATE AS date) AS application_date
       ,appin.COMP_BRANCH_CODE AS application_branch_id
       ,brn.COMPANY_BRANCH_NAME AS application_branch_name
       ,prefix.NAME_THA AS applicant_prefix
       ,CAST('xx' AS varchar(3)) AS applicant_name
       ,CAST('xx' AS varchar(3)) AS applicant_surname
       ,CAST('xx' AS varchar(3)) AS applicant_citizen_id
       ,CAST('xx' AS varchar(3)) AS applicant_mobile_no
       ,CAST('xxx' AS varchar(3)) AS applicant_address_regis
       ,CAST('xxx' AS varchar(3)) AS applicant_address_current
       ,CAST('xxx' AS varchar(3)) AS applicant_address_delivery
       ,appin.SCORING_TOTAL AS credit_score
       ,CAST('xx' AS varchar(3)) AS guarantor_prefix
       ,CAST('xx' AS varchar(3)) AS guarantor_name
       ,CAST('xx' AS varchar(3)) AS guarantor_surname
       ,CAST('xx' AS varchar(3)) AS guarantor_citizen_id
       ,CAST('xx' AS varchar(3)) AS guarantor_address_regis
       ,CAST('xx' AS varchar(3)) AS guarantor_address_current
       ,CAST('xx' AS varchar(3)) AS guarantor_address_delivery
       ,appin.STATUS AS application_status_id
       ,appin.SUB_STATUS AS application_sub_status_id
       ,appstatus.NAME_THA AS application_status_description
       ,CAST(appin.APPROVE_CREATEDATE AS date) AS approve_date
       ,CAST(tr.reject_date AS date) AS reject_date
       ,CAST(tr.cancle_date AS date) AS cancle_date
       ,NULLIF(LTRIM(RTRIM(CONCAT(appin.APPROVE_REASON_DESC, ' ', appin.APPROVE_REMARK))), '') AS approve_reason      -- [แก้ 5]
       ,NULLIF(LTRIM(RTRIM(CONCAT(appin.ANALYST_REASON_DESC, ' ', appin.APPROVE_REASON_DESC))), '') AS reject_reason
       ,NULLIF(LTRIM(RTRIM(CONCAT(appin.CANCEL_CODE, ' ', appin.CANCEL_REMARK))), '') AS cancle_reason
       ,q.PRODUCT_SERIES AS product_series
       ,m.NAME_THA AS application_model
       ,m.BRAND_CODE AS application_model_brand
       ,SYSDATETIME() AS loaded_at
INTO {LOAD}
FROM {RAW}.ufund_application appin
LEFT JOIN branch1 brn ON appin.COMP_BRANCH_CODE = brn.BRANCH_ID AND brn.rn = 1                               -- [แก้ 4] THA · [แก้ 6] ต่อด้วย BRANCH_ID
LEFT JOIN {RAW}.ufund_master prefix ON appin.TITLE = prefix.MASTER_ID AND prefix.MASTER_TYPE_ID = 'CustomerTitle'
LEFT JOIN {RAW}.ufund_master appstatus ON appin.SUB_STATUS = appstatus.MASTER_ID AND appstatus.MASTER_TYPE_ID = 'AppSubStatus'
LEFT JOIN {RAW}.ufund_track tr ON appin.APPLICATION_ID = tr.application_id
LEFT JOIN quotation1 q ON appin.QUOTATION_ID = q.QUOTATION_ID AND q.rn = 1
LEFT JOIN model1 m ON q.PRODUCT_SERIES = m.MODEL_CODE AND m.rn = 1
"""

# ตารางที่ join ต้องไม่มีคีย์ซ้ำ (ไม่งั้นใบสมัครจะเบิ้ล)
DUPLICATE_CHECKS = [
    (f"SELECT COUNT(*) FROM (SELECT BRANCH_ID FROM {RAW}.ufund_branch WHERE BRANCH_ID IS NOT NULL "
     f"GROUP BY BRANCH_ID HAVING COUNT(*) > 1) x", "สาขา (BRANCH_ID)"),
    (f"SELECT COUNT(*) FROM (SELECT MASTER_TYPE_ID, MASTER_ID FROM {RAW}.ufund_master "
     f"GROUP BY MASTER_TYPE_ID, MASTER_ID HAVING COUNT(*) > 1) x", "master"),
    (f"SELECT COUNT(*) FROM (SELECT application_id FROM {RAW}.ufund_track "
     f"GROUP BY application_id HAVING COUNT(*) > 1) x", "track"),
]


def step_build(tc):
    """join บนเครื่อง 250 -> ตารางพัก -> ตรวจ -> เปลี่ยนชื่อเป็น Ufund_App"""
    t0 = time.time()
    has_quotation = ensure_quot(tc)
    cur = tc.cursor()
    cur.execute("SET LOCK_TIMEOUT 60000")

    for sql, name in DUPLICATE_CHECKS:
        dup = cur.execute(sql).fetchone()[0]
        if dup:
            raise SystemExit(f"{name} มีคีย์ซ้ำ {dup} — หยุด ไม่สร้างตาราง")

    cur.execute(f"IF NOT EXISTS (SELECT 1 FROM {DB}.sys.schemas WHERE name = '{SCHEMA}') "
                f"EXEC {DB}.sys.sp_executesql N'CREATE SCHEMA {SCHEMA}'")
    cur.execute(f"IF OBJECT_ID('{DB}.{SCHEMA}.{TABLE}_load') IS NOT NULL DROP TABLE {LOAD}")
    cur.execute(BUILD)

    # ตรวจ: 1 แถวต่อใบสมัคร และจำนวนเท่ากับข้อมูลดิบ
    rows, unique_rows = cur.execute(f"SELECT COUNT_BIG(*), COUNT_BIG(DISTINCT application_id) FROM {LOAD}").fetchone()
    raw_rows, raw_unique = cur.execute(
        f"SELECT COUNT_BIG(*), COUNT_BIG(DISTINCT APPLICATION_ID) FROM {RAW}.ufund_application").fetchone()
    if rows != unique_rows or rows != raw_rows or raw_rows != raw_unique:
        tc.rollback()
        raise SystemExit(f"ยอดไม่ตรง: ตาราง {rows:,} · ไม่ซ้ำ {unique_rows:,} · ใบสมัครดิบ {raw_rows:,} (ไม่ซ้ำ {raw_unique:,}) — ไม่สลับ")

    # ใส่ primary key แล้วสลับตารางพักเป็นตารางจริง
    id_type = cur.execute(
        f"SELECT TYPE_NAME(system_type_id) FROM {DB}.sys.columns "
        f"WHERE object_id = OBJECT_ID('{DB}.{SCHEMA}.{TABLE}_load') AND name = 'application_id' ").fetchone()[0]
    cur.execute(f"ALTER TABLE {LOAD} ALTER COLUMN application_id {id_type} NOT NULL")
    cur.execute(f"ALTER TABLE {LOAD} ADD CONSTRAINT [PK_{TABLE}_{int(time.time())}] PRIMARY KEY (application_id)")
    cur.execute(f"IF OBJECT_ID('{DB}.{SCHEMA}.{TABLE}') IS NOT NULL EXEC {DB}.sys.sp_rename N'{SCHEMA}.{TABLE}', N'{TABLE}_old'")
    cur.execute(f"EXEC {DB}.sys.sp_rename N'{SCHEMA}.{TABLE}_load', N'{TABLE}'")
    cur.execute(f"IF OBJECT_ID('{DB}.{SCHEMA}.{TABLE}_old') IS NOT NULL DROP TABLE {DB}.{SCHEMA}.[{TABLE}_old]")
    tc.commit()

    with_series = cur.execute(f"SELECT COUNT_BIG(product_series) FROM {DB}.{SCHEMA}.[{TABLE}]").fetchone()[0]
    note = ""
    if not has_quotation:
        note = " · ยังไม่มีใบเสนอราคา 3 คอลัมน์รุ่นจะว่าง (รัน --step quot แล้ว --step build อีกรอบ)"
    log(f"build ✓ {DB}.{SCHEMA}.{TABLE}: {rows:,} ใบ (ไม่ซ้ำ) · มี product_series {with_series:,}{note} · {time.time() - t0:.0f}s")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--step", required=True, choices=["apps", "track", "small", "quot", "build", "fast"])
    args = parser.parse_args()
    step = args.step

    start_log(os.path.join(HERE, "_out"), f"elt_{step}")
    tc = target_connect()
    tc.cursor().execute(f"IF SCHEMA_ID('{RAW}') IS NULL EXEC('CREATE SCHEMA {RAW}')")
    tc.commit()

    if step == "build":
        step_build(tc)
        return

    # ใบเสนอราคาอ่านนานเกิน 600 วินาที จึงไม่ตั้งเพดานเวลา
    kc = k2(0 if step == "quot" else 580)
    if step in ("apps", "fast"):
        step_apps(kc, tc)
    if step in ("track", "fast"):
        step_track(kc, tc)
    if step in ("small", "fast"):
        step_small(kc, tc)
    if step == "quot":
        step_quot(kc, tc)
    if step == "fast":
        step_build(tc)


if __name__ == "__main__":
    main()
