# -*- coding: utf-8 -*-
"""
ขั้น 2 · สร้างตารางบนเครื่อง 250 (ทำครั้งเดียว · มีอยู่แล้วจะข้าม ไม่ลบของเดิม)

    python step2_create_tables.py           แสดง SQL ที่จะรัน (ยังไม่สร้าง)
    python step2_create_tables.py --apply   สร้างจริง

สร้าง: schema raw_crm · meta  +  ตารางสถานะ meta.load_state / meta.load_history
       + ตาราง raw_crm.<ชื่อ> ตามคอลัมน์จริงของ CRM (อ่านจาก information_schema) + _run_id + _ingest_time
ชนิดข้อมูล: ข้อความทุกชนิด → nvarchar (ภาษาไทยไม่เพี้ยน) · datetime/timestamp → datetime2(3) · json/text → nvarchar(max)
"""
import argparse

import config as C
from common import crm_connect, target_connect

META_SQL = [
    f"IF SCHEMA_ID('{C.TARGET_SCHEMA}') IS NULL EXEC('CREATE SCHEMA [{C.TARGET_SCHEMA}]')",
    "IF SCHEMA_ID('meta') IS NULL EXEC('CREATE SCHEMA [meta]')",
    "IF SCHEMA_ID('stg') IS NULL EXEC('CREATE SCHEMA [stg]')",       # ตารางพักชั่วคราวของ Phase 2 (upsert)
    """IF OBJECT_ID('meta.load_state') IS NULL CREATE TABLE meta.load_state (
        bu varchar(20) NOT NULL, tbl varchar(128) NOT NULL, mode varchar(10) NOT NULL, status varchar(10) NOT NULL,
        stage varchar(10) NOT NULL, last_key nvarchar(2000) NULL, watermark nvarchar(40) NULL,
        rows_loaded bigint NOT NULL DEFAULT 0, batches int NOT NULL DEFAULT 0, run_id bigint NULL,
        last_ok_at datetime2(0) NULL, updated_at datetime2(0) NULL, CONSTRAINT PK_load_state PRIMARY KEY (bu, tbl))""",
    """IF OBJECT_ID('meta.load_history') IS NULL CREATE TABLE meta.load_history (
        run_id bigint NOT NULL, bu varchar(20) NOT NULL, tbl varchar(128) NOT NULL, mode varchar(10) NOT NULL,
        status varchar(10) NOT NULL, started_at datetime2(0) NOT NULL DEFAULT SYSDATETIME(), ended_at datetime2(0) NULL,
        rows_loaded bigint NOT NULL DEFAULT 0, batches int NOT NULL DEFAULT 0, read_sec decimal(10,1) NULL,
        write_sec decimal(10,1) NULL, since nvarchar(40) NULL, last_key nvarchar(2000) NULL, watermark nvarchar(40) NULL,
        raw_rows bigint NULL, checks_ok int NULL, checks_failed int NULL, checks nvarchar(max) NULL,
        error nvarchar(2000) NULL, host varchar(64) NULL, CONSTRAINT PK_load_history PRIMARY KEY (run_id, bu, tbl))""",
]

SKIP = {"blob", "longblob", "mediumblob", "tinyblob", "binary", "varbinary", "geometry"}      # ไม่ดึงไฟล์/รูป


def sql_type(data_type, column_type, length, precision, scale):
    """ชนิด MySQL → ชนิด SQL Server"""
    t = data_type.lower()
    fixed = {"tinyint": "smallint", "smallint": "int", "mediumint": "int", "bigint": "bigint", "float": "float",
             "double": "float", "bit": "bit", "date": "date", "datetime": "datetime2(3)", "timestamp": "datetime2(3)",
             "time": "time", "year": "smallint", "json": "nvarchar(max)", "text": "nvarchar(max)",
             "mediumtext": "nvarchar(max)", "longtext": "nvarchar(max)", "tinytext": "nvarchar(255)"}
    if t == "int":
        return "bigint" if "unsigned" in column_type else "int"
    if t in fixed:
        return fixed[t]
    if t == "decimal":
        return f"decimal({min(precision, 38)},{scale})"          # MySQL ได้ถึง 65 หลัก · SQL Server สูงสุด 38
    if t in ("varchar", "char", "enum", "set"):
        # MySQL นับตัวอักษร · SQL Server นับหน่วย UTF-16 (อีโมจิ = 2) → เผื่อ 2 เท่า
        return f"nvarchar({length * 2 if length and length <= 2000 else 'max'})"
    return "nvarchar(max)"


def table_sql(crm, table, key):
    """สร้างคำสั่ง CREATE TABLE ของ 1 ตาราง จากคอลัมน์จริงใน CRM"""
    with crm.cursor() as c:
        c.execute("""SELECT COLUMN_NAME, DATA_TYPE, COLUMN_TYPE, CHARACTER_MAXIMUM_LENGTH, NUMERIC_PRECISION, NUMERIC_SCALE
                     FROM information_schema.COLUMNS WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s ORDER BY ORDINAL_POSITION""",
                  (C.CRM_DATABASE, table))
        cols = [r for r in c.fetchall() if r[1].lower() not in SKIP]
    lines = [f"    [{name}] {sql_type(dt, ct, ln, pr, sc)} NULL" for name, dt, ct, ln, pr, sc in cols]
    lines += ["    [_run_id] bigint NULL", "    [_ingest_time] datetime2(3) NOT NULL DEFAULT SYSDATETIME()"]
    full = f"{C.TARGET_SCHEMA}.[{table}]"
    return (f"IF OBJECT_ID('{C.TARGET_SCHEMA}.{table}') IS NULL\nBEGIN\nCREATE TABLE {full} (\n" + ",\n".join(lines) +
            f"\n);\nCREATE CLUSTERED INDEX CIX_{table} ON {full} ([{key}]);\nEND")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true", help="สร้างจริง (ไม่ใส่ = แสดง SQL อย่างเดียว)")
    a = ap.parse_args()
    crm = crm_connect()
    statements = META_SQL + [table_sql(crm, t, cfg["key"] or cfg["index"]) for t, cfg in C.TABLES.items()]
    if not a.apply:
        print("\n\n".join(statements))
        print("\n-- ยังไม่ได้สร้าง · ใส่ --apply เพื่อสร้างจริง")
        return
    tc = target_connect()
    for s in statements:
        tc.cursor().execute(s)
        tc.commit()
        print("ok:", s.strip().splitlines()[0][:90])
    print("เสร็จ · ตารางที่มีอยู่แล้วถูกข้าม (ไม่ลบ ไม่แก้)")


if __name__ == "__main__":
    main()
