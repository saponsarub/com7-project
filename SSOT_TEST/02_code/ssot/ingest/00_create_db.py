# -*- coding: utf-8 -*-
"""ขั้น 00 · สร้างฐานปลายทาง + schema + ตารางควบคุม (meta) บนเครื่อง 250

    python scripts/ssot/ingest/00_create_db.py            แสดง SQL ที่จะรันเท่านั้น (ค่าเริ่มต้น · ไม่แตะเครื่อง 250)
    python scripts/ssot/ingest/00_create_db.py --apply    สร้างจริง (ต้องตั้ง env SSOT_TEST_USER / SSOT_TEST_PWD = admin เครื่อง 250)

สร้างอะไร
  ฐาน     SSOT_RAW_TEST (เปลี่ยนด้วย env SSOT_TEST_DB) · recovery SIMPLE เพราะโหลดก้อนใหญ่ ไม่ต้องเก็บ log ย้อนหลัง
  schema  raw_itec · raw_crm · raw_k2 · raw_itos · raw_d365   ข้อมูลดิบตามต้นทาง 1:1
          stg                                                พักข้อมูลรอบ snapshot ก่อนสลับเข้า raw (incr ไม่ใช้)
          meta                                               ตารางควบคุม 2 ตาราง:
                                                             load_state   (ตอนนี้ · 1 แถว/ตาราง)
                                                             load_history (ประวัติ · 1 แถว/รอบ/ตาราง + ผลตรวจ)
รันซ้ำได้ (IF NOT EXISTS ทุกคำสั่ง) · --reset-meta ลบตารางใน meta ทิ้งก่อนสร้างใหม่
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

META_TABLES = ["load_state", "load_history"]
META = [
    # ① ตอนนี้ — 1 แถวต่อตาราง: สถานะล่าสุด · ทำต่อจากคีย์ไหน · คืนหน้าเริ่มที่ watermark ไหน
    #    อัปเดตทุก batch ใน transaction เดียวกับแถวข้อมูล → หยุด/พังกลางทาง รันซ้ำทำต่อได้
    """IF OBJECT_ID('meta.load_state') IS NULL
    CREATE TABLE meta.load_state (
        bu          varchar(20)    NOT NULL,
        tbl         varchar(128)   NOT NULL,
        mode        varchar(10)    NOT NULL,      -- full · incr · append · snapshot (รอบล่าสุด)
        status      varchar(10)    NOT NULL,      -- running · done · failed
        stage       varchar(10)    NOT NULL,      -- raw · stg (stg = snapshot กำลังพักรอสลับ)
        last_key    nvarchar(2000) NULL,          -- คีย์แถวสุดท้ายที่ commit แล้ว (JSON) = จุดทำต่อ
        watermark   nvarchar(40)   NULL,          -- UTime / updated_at สูงสุดใน raw = จุดเริ่ม incr คืนถัดไป
        rows_loaded bigint         NOT NULL DEFAULT 0,   -- สะสมของรอบที่กำลังทำ (รวมช่วงที่ resume)
        batches     int            NOT NULL DEFAULT 0,
        run_id      bigint         NULL,          -- รอบล่าสุดที่แตะตารางนี้ → meta.load_history
        last_ok_at  datetime2(0)   NULL,          -- โหลดเสร็จครั้งล่าสุด (ใช้เช็ก "ขาดรอบไหม")
        updated_at  datetime2(0)   NULL,
        CONSTRAINT PK_load_state PRIMARY KEY (bu, tbl))""",
    # ② ประวัติ — 1 แถวต่อ (รอบ × ตาราง): คืนนั้นโหลดอะไร กี่แถว นานเท่าไหร่ ผลตรวจผ่านไหม พังเพราะอะไร
    #    03_load_raw เขียนตอนเริ่ม/จบตาราง · 04_validate เติมผลตรวจลงแถวเดียวกัน
    #    รายละเอียดราย batch (50k) อยู่ในไฟล์ _out/logs/03_load_raw_*.log
    """IF OBJECT_ID('meta.load_history') IS NULL
    CREATE TABLE meta.load_history (
        run_id        bigint         NOT NULL,    -- เวลาเริ่มรอบ yyyymmddhhmmss (ทุก BU ในคืนเดียวกันใช้เลขเดียวกัน)
        bu            varchar(20)    NOT NULL,
        tbl           varchar(128)   NOT NULL,
        mode          varchar(10)    NOT NULL,
        status        varchar(10)    NOT NULL,    -- running · done · partial (หยุดตาม --max-batches) · failed
        started_at    datetime2(0)   NOT NULL DEFAULT SYSDATETIME(),
        ended_at      datetime2(0)   NULL,
        rows_loaded   bigint         NOT NULL DEFAULT 0,   -- แถวที่เขียนในรอบนี้
        batches       int            NOT NULL DEFAULT 0,
        read_sec      decimal(10,1)  NULL,        -- เวลาอ่านต้นทางรวม
        write_sec     decimal(10,1)  NULL,        -- เวลาเขียน 250 รวม
        since         nvarchar(40)   NULL,        -- incr: อ่านแถวที่ watermark ≥ ค่านี้
        last_key      nvarchar(2000) NULL,        -- คีย์สุดท้ายเมื่อจบ
        watermark     nvarchar(40)   NULL,        -- watermark หลังโหลด
        raw_rows      bigint         NULL,        -- จำนวนแถวใน raw หลังโหลด
        checks_ok     int            NULL,        -- 04_validate
        checks_failed int            NULL,
        checks        nvarchar(max)  NULL,        -- JSON [{check, ok, source, target, detail}]
        error         nvarchar(2000) NULL,
        host          varchar(64)    NULL,
        CONSTRAINT PK_load_history PRIMARY KEY (run_id, bu, tbl))""",
]


def drop_meta():
    """ลบทุกตารางใน schema meta (เฉพาะ schema ของเรา) — ใช้เมื่อเปลี่ยนโครงสร้างตารางควบคุม"""
    cn = target_connect(autocommit=True)
    c = cn.cursor()
    names = [r[0] for r in c.execute("SELECT name FROM sys.tables WHERE schema_id = SCHEMA_ID('meta') ORDER BY name").fetchall()]
    for n in names:
        c.execute(f"DROP TABLE meta.[{n}]")
        log("dropped", f"meta.{n}")
    cn.close()
    return names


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
    ap.add_argument("--reset-meta", action="store_true", help="ลบตารางทั้งหมดใน schema meta แล้วสร้างใหม่ (ประวัติ + สถานะหาย)")
    a = ap.parse_args()
    steps = plan(a.bu, a.create_db)
    if a.apply:
        start_log("00_create_db")
        if a.reset_meta:
            drop_meta()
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
