# -*- coding: utf-8 -*-
"""ขั้น 00 · สร้างฐานปลายทาง + schema + ตารางควบคุม (meta) บนเครื่อง 250

    python scripts/ssot/ingest/00_create_db.py            แสดง SQL ที่จะรันเท่านั้น (ค่าเริ่มต้น · ไม่แตะเครื่อง 250)
    python scripts/ssot/ingest/00_create_db.py --apply    สร้างจริง (ต้องตั้ง env SSOT_TEST_USER / SSOT_TEST_PWD = admin เครื่อง 250)

สร้างอะไร
  ฐาน     SSOT_RAW_TEST (เปลี่ยนด้วย env SSOT_TEST_DB) · recovery SIMPLE เพราะโหลดก้อนใหญ่ ไม่ต้องเก็บ log ย้อนหลัง
  schema  raw_itec · raw_crm · raw_k2 · raw_itos · raw_d365   ข้อมูลดิบตามต้นทาง 1:1
          stg                                                พักข้อมูลรอบ snapshot / incr ก่อนสลับเข้า raw
          meta                                               สถานะการโหลด · log ทุก batch · ผลตรวจ
รันซ้ำได้ (IF NOT EXISTS ทุกคำสั่ง)
"""
import argparse

from lib import db, log, start_log, target_connect          # lib ตั้ง path ให้ import scripts/db.py ได้
from manifest import BUS

DBNAME = db.PROFILES["ssot_test"]["database"]

CREATE_DB = f"""
IF DB_ID(N'{DBNAME}') IS NULL
BEGIN
    CREATE DATABASE [{DBNAME}];
    ALTER DATABASE [{DBNAME}] SET RECOVERY SIMPLE;
END"""

SCHEMAS = [f"raw_{b}" for b in BUS] + ["stg", "meta"]

META = [
    # สถานะล่าสุดของแต่ละตาราง → ใช้ทำต่อจากจุดที่ค้าง และรู้ watermark ของรอบถัดไป
    """IF OBJECT_ID('meta.load_state') IS NULL
    CREATE TABLE meta.load_state (
        bu          varchar(20)    NOT NULL,
        tbl         varchar(128)   NOT NULL,
        stage       varchar(10)    NOT NULL,      -- raw = เขียนตรง · stg = กำลังพักรอสลับ
        mode        varchar(10)    NOT NULL,      -- full · incr · append · snapshot
        status      varchar(10)    NOT NULL,      -- running · done · failed
        last_key    nvarchar(2000) NULL,          -- คีย์แถวสุดท้ายที่ commit แล้ว (JSON)
        watermark   nvarchar(40)   NULL,          -- ค่า UTime / updated_at สูงสุดที่โหลดแล้ว
        rows_loaded bigint         NOT NULL DEFAULT 0,
        batches     int            NOT NULL DEFAULT 0,
        run_id      int            NULL,
        started_at  datetime2(0)   NULL,
        updated_at  datetime2(0)   NULL,
        message     nvarchar(1000) NULL,
        CONSTRAINT PK_load_state PRIMARY KEY (bu, tbl))""",
    # หนึ่งแถวต่อการสั่งรัน 1 ครั้ง
    """IF OBJECT_ID('meta.load_run') IS NULL
    CREATE TABLE meta.load_run (
        run_id      int IDENTITY   PRIMARY KEY,
        started_at  datetime2(0)   NOT NULL DEFAULT SYSDATETIME(),
        finished_at datetime2(0)   NULL,
        args        nvarchar(400)  NULL,
        host        nvarchar(100)  NULL,
        status      varchar(10)    NULL)""",
    # หนึ่งแถวต่อ batch → ดูความเร็ว / หาจุดพัง
    """IF OBJECT_ID('meta.load_log') IS NULL
    CREATE TABLE meta.load_log (
        id          bigint IDENTITY PRIMARY KEY,
        run_id      int            NULL,
        bu          varchar(20)    NOT NULL,
        tbl         varchar(128)   NOT NULL,
        mode        varchar(10)    NOT NULL,
        batch_no    int            NOT NULL,
        rows        int            NOT NULL,
        read_sec    decimal(9,2)   NULL,
        write_sec   decimal(9,2)   NULL,
        last_key    nvarchar(2000) NULL,
        at          datetime2(0)   NOT NULL DEFAULT SYSDATETIME())""",
    # ผลตรวจหลังโหลด (04_validate)
    """IF OBJECT_ID('meta.validate_result') IS NULL
    CREATE TABLE meta.validate_result (
        id          bigint IDENTITY PRIMARY KEY,
        bu          varchar(20)    NOT NULL,
        tbl         varchar(128)   NOT NULL,
        check_name  varchar(40)    NOT NULL,      -- rows_match · key_unique · key_not_null
        ok          bit            NOT NULL,
        source_val  bigint         NULL,
        target_val  bigint         NULL,
        detail      nvarchar(400)  NULL,
        at          datetime2(0)   NOT NULL DEFAULT SYSDATETIME())""",
]


def plan(bus=None, create_db=False):
    """ฐาน _db1_ มีอยู่แล้ว (account สร้างฐานใหม่ไม่ได้) → ค่าเริ่มต้นสร้างแค่ schema + meta · --create-db ใช้เมื่อมีสิทธิ์สร้างฐาน"""
    out = [("master", CREATE_DB)] if create_db else []
    sch = [f"raw_{b}" for b in (bus or BUS)] + ["stg", "meta"]
    out += [(DBNAME, f"IF SCHEMA_ID('{s}') IS NULL EXEC('CREATE SCHEMA [{s}]')") for s in sch]
    out += [(DBNAME, m) for m in META]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true", help="สร้างจริง (ไม่ใส่ = แสดง SQL เท่านั้น)")
    ap.add_argument("--bu", action="append", help="สร้างเฉพาะ raw_<bu> (ใส่ซ้ำได้) · ไม่ใส่ = ทุก BU")
    ap.add_argument("--create-db", action="store_true", help="สร้างฐานใหม่ด้วย (ต้องมีสิทธิ์ dbcreator)")
    a = ap.parse_args()
    steps = plan(a.bu, a.create_db)
    if a.apply:
        start_log("00_create_db")
    if not a.apply:
        print(f"-- ปลายทาง: {db.PROFILES['ssot_test']['server']} · ฐาน {DBNAME} · DRY RUN (ยังไม่สร้าง)\n")
        for d, sql in steps:
            print(f"-- on [{d}]\n{sql.strip()};\n")
        print("-- ใส่ --apply เพื่อสร้างจริง")
        return
    for d, sql in steps:
        cn = target_connect(database=d, autocommit=True)
        cn.cursor().execute(sql); cn.close()
        log("ok", sql.strip().splitlines()[0][:90])
    log(f"พร้อม: {DBNAME} · {len(steps)} คำสั่ง")


if __name__ == "__main__":
    main()
