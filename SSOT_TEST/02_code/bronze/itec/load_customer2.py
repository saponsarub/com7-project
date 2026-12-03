# -*- coding: utf-8 -*-
"""
BRONZE · ITEC-Rep dbo.Customer2 → raw_itec.customer2 บนเครื่อง 250 (ดึงอย่างเดียว · ยังไม่ clean · 26 พ.ย. 2026)

    python load_customer2.py --dry-run     อ่านจากต้นทาง 2 ก้อน วัดเวลา ไม่เขียนอะไร
    python load_customer2.py               โหลด (ทำต่อจากรหัสล่าสุดได้ถ้าหยุดกลางทาง)
    python load_customer2.py --restart     ล้างตารางแล้วโหลดใหม่ทั้งหมด (ใช้รีเฟรช · ~24.9M แถว)

ดึงแค่ CusCode (ผู้ใช้ต้องการแค่รายการ cuscode · 26 พ.ย. 2026) · Name / CRMID ไม่ถูก mask แต่ยังไม่ดึง
  Customer2 ใช้ Dynamic Data Masking (ไม่มีสิทธิ์ UNMASK ตั้งแต่ 16 พ.ย. 2026) → Surname / Tel / Email / CitizenNo / TaxNo / HBD / วันที่ ได้ค่าปลอม
  → ไม่ดึงมาเก็บ (ค่าที่ถูก mask ใช้อะไรไม่ได้) · ได้สิทธิ์แล้วค่อยเพิ่มคอลัมน์ + ทำ silver ITEC
ใช้ทำอะไรตอนนี้: รายการ cuscode ทั้งหมด (รวมลูกค้าที่ไม่ใช่สมาชิก) สำหรับตาราง mapping ของ MKT

ต้นทาง ITEC-Rep 10.100.101.50 · SSSynced50 (profile itec · env ITEC_USER / ITEC_PWD) · อ่านอย่างเดียว · ทีละ 50,000 แถวตาม PK CusCode
ปลายทาง 250 ฐาน _db1_ · schema raw_itec (ของเรา) · สถานะ meta.load_state / load_history (bu = itec)
CDC ทำไม่ได้: วันที่แก้ (UTime) ถูก mask → รีเฟรชด้วย --restart เป็นระยะ
"""
import argparse
import json
import os
import socket
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
CODE = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [CODE]
sys.stdout.reconfigure(encoding="utf-8")

import db  # noqa: E402
from ssot.layer_common import log, new_run_id, start_log, target_connect  # noqa: E402

BU, TBL, TARGET = "itec", "customer2", "raw_itec.customer2"
BATCH = 50_000
PAUSE = 0.2                                     # พักระหว่างก้อน · ไม่ให้กระทบ ITEC-Rep

DDL = ["IF SCHEMA_ID('raw_itec') IS NULL EXEC('CREATE SCHEMA raw_itec')",
       f"""IF OBJECT_ID('{TARGET}') IS NULL
CREATE TABLE {TARGET} (
    cuscode       varchar(20)    NOT NULL,      -- Customer2.CusCode (PK ต้นทาง)
    row_id        bigint IDENTITY(1,1) NOT NULL,
    _run_id       bigint         NOT NULL,
    _ingest_time  datetime2(0)   NOT NULL CONSTRAINT df_raw_itec_customer2 DEFAULT SYSDATETIME(),
    CONSTRAINT pk_raw_itec_customer2 PRIMARY KEY CLUSTERED (cuscode))""",
]
SRC_SQL = ("SELECT TOP ({n}) CusCode FROM dbo.Customer2 WITH (NOLOCK) "
           "WHERE CusCode > ? ORDER BY CusCode")


def state(tc):
    r = tc.cursor().execute("SELECT status, last_key, rows_loaded FROM meta.load_state WHERE bu = ? AND tbl = ?", BU, TBL).fetchone()
    return None if r is None else dict(status=r[0], last=(json.loads(r[1])[0] if r[1] else ""), rows=r[2] or 0)


def save(tc, status, last, rows, batches, run_id):
    cur = tc.cursor()
    if cur.execute("SELECT 1 FROM meta.load_state WHERE bu = ? AND tbl = ?", BU, TBL).fetchone() is None:
        cur.execute("INSERT INTO meta.load_state (bu, tbl, mode, status, stage) VALUES (?, ?, 'full', 'running', 'raw')", BU, TBL)
    cur.execute("UPDATE meta.load_state SET status = ?, last_key = ?, rows_loaded = ?, batches = ?, run_id = ?, updated_at = SYSDATETIME()"
                + (", last_ok_at = SYSDATETIME()" if status == "done" else "") + " WHERE bu = ? AND tbl = ?",
                status, json.dumps([last], ensure_ascii=False), rows, batches, run_id, BU, TBL)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--restart", action="store_true")
    o = ap.parse_args()
    start_log(HERE, "itec_customer2" + ("_dryrun" if o.dry_run else ""))
    src = db.connect("itec", timeout=300).cursor()
    if o.dry_run:
        last = ""
        for i in range(2):
            t0 = time.time()
            rows = src.execute(SRC_SQL.format(n=BATCH), last).fetchall()
            last = rows[-1][0]
            log(f"dry-run ก้อน {i + 1}: {len(rows):,} แถว · {time.time() - t0:.1f}s")
            time.sleep(PAUSE)
        return
    import pyodbc
    pyodbc.pooling = False
    tc = target_connect()
    cur = tc.cursor()
    if cur.execute("DECLARE @r int; EXEC @r = sp_getapplock @Resource = 'bronze:itec:customer2', @LockMode = 'Exclusive', "
                   "@LockOwner = 'Session', @LockTimeout = 0; SELECT @r").fetchone()[0] < 0:
        log("⚠ มีรอบอื่นกำลังโหลดตารางนี้อยู่ → ไม่ทำซ้อน"); return
    for s in DDL:
        cur.execute(s)
    tc.commit()
    st = state(tc)
    if o.restart or st is None:
        cur.execute(f"TRUNCATE TABLE {TARGET}"); tc.commit()
        last, rows_total = "", 0
    elif st["status"] == "done":
        log(f"โหลดครบแล้ว ({st['rows']:,} แถว) · รีเฟรชใช้ --restart"); return
    else:
        last, rows_total = st["last"], st["rows"]
    run_id = new_run_id()
    cur.execute("INSERT INTO meta.load_history (run_id, bu, tbl, mode, status, since, host) VALUES (?, ?, ?, 'full', 'running', ?, ?)",
                run_id, BU, TBL, f"CusCode>{last}", socket.gethostname()[:64])
    tc.commit()
    log(f"itec customer2 · run_id {run_id} · เริ่มต่อจาก '{last}' · มีแล้ว {rows_total:,} แถว")
    batches, t_start, t_read, t_write = 0, time.time(), 0.0, 0.0
    ins = f"INSERT INTO {TARGET} (cuscode, _run_id) VALUES (?, ?)"
    try:
        while True:
            t0 = time.time()
            rows = src.execute(SRC_SQL.format(n=BATCH), last).fetchall()
            t1 = time.time()
            if not rows:
                break
            cur.fast_executemany = True
            cur.executemany(ins, [(r[0], run_id) for r in rows])
            last = rows[-1][0]
            rows_total += len(rows); batches += 1
            save(tc, "running", last, rows_total, batches, run_id)
            tc.commit()
            t_read += t1 - t0; t_write += time.time() - t1
            if batches % 20 == 0:
                log(f"  {rows_total:,} แถว · อ่าน {t_read:.0f}s · เขียน {t_write:.0f}s · ล่าสุด {last[:4]}…")
            time.sleep(PAUSE)
        save(tc, "done", last, rows_total, batches, run_id)
        cur.execute("UPDATE meta.load_history SET status = 'done', ended_at = SYSDATETIME(), rows_loaded = ?, batches = ?, read_sec = ?, write_sec = ? "
                    "WHERE run_id = ? AND bu = ? AND tbl = ?", rows_total, batches, round(t_read, 1), round(t_write, 1), run_id, BU, TBL)
        tc.commit()
        log(f"✓ ครบ {rows_total:,} แถว · {batches} ก้อน · {time.time() - t_start:.0f}s")
    except Exception as e:
        tc.rollback()
        cur.execute("UPDATE meta.load_history SET status = 'failed', ended_at = SYSDATETIME(), error = ? WHERE run_id = ? AND bu = ? AND tbl = ?",
                    f"{type(e).__name__}: {e}"[:2000], run_id, BU, TBL)
        tc.commit()
        log(f"พัง ✗ {type(e).__name__}: {str(e)[:300]} · รันใหม่จะทำต่อจาก '{last}'")
        sys.exit(1)


if __name__ == "__main__":
    main()
