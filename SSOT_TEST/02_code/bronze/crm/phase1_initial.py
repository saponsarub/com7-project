# -*- coding: utf-8 -*-
"""
Phase 1 · migrate ครั้งแรก — ดึงทั้งตารางจาก CRM เรียงตาม id ทีละ 50,000 แถว · หยุดเมื่อไหร่ รอบหน้าทำต่อจาก id ล่าสุด

    python phase1_initial.py                                   ทุกตาราง · ตาม MAX_ROWS_PER_RUN ใน config.py
    python phase1_initial.py --max-rows 1000000                รอบนี้ไม่เกิน 1 ล้านแถวต่อตาราง
    python phase1_initial.py --table members --max-rows 200000 เฉพาะตารางเดียว
    python phase1_initial.py --table members --restart         ล้างตารางนั้นแล้วเริ่มจาก id แรกใหม่

ทำงานยังไง (ต่อ 1 ตาราง)
  1. ดูสถานะใน meta.load_state
       ไม่มีสถานะ หรือ --restart → ล้างตาราง raw แล้วเริ่มจาก id 0 · จำเวลา CRM ตอนเริ่ม (ใช้เป็นจุดเริ่ม CDC)
       running   → ทำต่อจาก id ล่าสุด
       done      → ข้าม (ครบแล้ว · ใช้ Phase 2)
  2. วน: SELECT ... WHERE id > id_ล่าสุด ORDER BY id LIMIT 50000 → เขียนลง 250 → จำ id สุดท้าย → commit พร้อมกัน
     (หยุด/พัง/เน็ตหลุดกลางทาง ไม่เสียข้อมูล รันใหม่ทำต่อจาก batch ถัดไป)
  3. หยุดเมื่อ: ได้น้อยกว่า 50,000 แถว (หมดตาราง → done) หรือครบ max rows (→ partial · รอบหน้าทำต่อ)
"""
import argparse
import time
from datetime import timedelta

import config as C
from common import (lock_table, unlock_table, crm_connect, crm_now, get_state, history_end, history_start, insert_rows, log, new_run_id, read_batch,
                    save_state, start_log, target_columns, target_connect)


def _run_initial(crm, tc, table, max_rows, run_id, restart=False):
    """migrate 1 ตาราง · คืน 'done' (ครบตาราง) / 'partial' (ครบ max rows · รอบหน้าทำต่อ) / 'skip' (ครบไปแล้ว)"""
    key = C.TABLES[table]["key"]
    cols = target_columns(tc, table)
    st = get_state(tc, table)

    if st and st["status"] == "done" and not restart:
        log(f"{table}: Phase 1 ครบแล้ว → ข้าม (ใช้ phase2_cdc.py)")
        return "skip"

    if st is None or restart:                                   # เริ่มใหม่: ล้างตาราง + จำเวลาเริ่ม
        tc.cursor().execute(f"TRUNCATE TABLE {C.TARGET_SCHEMA}.[{table}]")
        st = dict(last_id=0, rows=0, batches=0, watermark=crm_now(crm))
        save_state(tc, table, mode="full", status="running", stage="raw", last_id=0, rows=0, batches=0,
                   watermark=st["watermark"], run_id=run_id)
        tc.commit()
        log(f"{table}: เริ่ม Phase 1 ใหม่ (ล้างตารางแล้ว) · เวลาเริ่ม CRM {st['watermark']}")
    elif st["watermark"] is None:
        # โหลดค้างจากโค้ดชุดเก่า (ยังไม่เคยจำเวลาเริ่ม) → ใช้ "ตอนนี้ − 7 วัน" ให้ CDC ย้อนครอบช่วงที่โหลดไปแล้ว
        st["watermark"] = crm_now(crm) - timedelta(days=7)
        save_state(tc, table, watermark=st["watermark"])
        tc.commit()

    history_start(tc, run_id, table, "full")
    last_id, rows_total, batches = st["last_id"], st["rows"], st["batches"]
    h = dict(rows=0, batches=0, read=0.0, write=0.0, last_id=last_id)
    log(f"{table}: ต่อจาก id {last_id:,} · มีแล้ว {rows_total:,} แถว · รอบนี้ไม่เกิน {max_rows or 'ไม่จำกัด'} แถว")

    while True:
        t0 = time.time()
        data = read_batch(crm, table, cols, f"`{key}` > %s", (last_id,), f"`{key}`")      # ① อ่าน CRM
        t1 = time.time()
        if not data:
            break
        insert_rows(tc, table, cols, data, run_id)                                          # ② เขียน 250
        last_id = data[-1][cols.index(key)]
        rows_total += len(data); batches += 1
        save_state(tc, table, last_id=last_id, rows=rows_total, batches=batches, status="running", run_id=run_id)
        tc.commit()                                                                          # ③ ข้อมูล + id ล่าสุด commit พร้อมกัน
        t2 = time.time()
        h.update(rows=h["rows"] + len(data), batches=h["batches"] + 1, read=h["read"] + t1 - t0,
                 write=h["write"] + t2 - t1, last_id=last_id)
        log(f"  {table} +{len(data):,} แถว (รวม {rows_total:,}) · อ่าน {t1 - t0:.1f}s · เขียน {t2 - t1:.1f}s · id ล่าสุด {last_id}")
        if len(data) < C.BATCH_ROWS:                                                         # ④ หมดตาราง
            break
        if max_rows and h["rows"] >= max_rows:                                               #    ครบจำนวนที่สั่ง
            history_end(tc, run_id, table, "partial", h)
            log(f"{table}: หยุดตาม max rows ({h['rows']:,} แถว) → รอบหน้าทำต่อจาก id {last_id}")
            return "partial"

    save_state(tc, table, status="done", mode="full", watermark=st["watermark"])            # ครบ → Phase 2 ใช้ต่อ
    tc.commit()
    history_end(tc, run_id, table, "done", h)
    log(f"{table}: Phase 1 ครบ ✓ {rows_total:,} แถว · คืนถัดไปเป็น Phase 2 CDC")
    return "done"



def run_initial(src, tc, table, *args, **kw):
    """ห่อ _run_initial ด้วยล็อกรายตาราง — มีรอบอื่นโหลดตารางนี้อยู่ → ข้าม (ไม่โหลดซ้อน)"""
    if C.TABLES[table].get("snapshot"):                     # ไม่มี id → โหลดใหม่ทั้งตาราง
        from snapshot import run_snapshot
        return run_snapshot(src, tc, table, args[1] if len(args) > 1 else kw["run_id"])
    if not lock_table(tc, table):
        log(f"{table}: ⚠ มีรอบอื่นกำลังโหลดตารางนี้อยู่ → ข้ามรอบนี้ (กันแถวซ้ำ)")
        return "locked"
    try:
        return _run_initial(src, tc, table, *args, **kw)
    finally:
        unlock_table(tc, table)


def main():
    ap = argparse.ArgumentParser(description="Phase 1 · migrate CRM ครั้งแรก")
    ap.add_argument("--table", choices=list(C.TABLES), help="เฉพาะตารางนี้ (ไม่ใส่ = ทุกตาราง)")
    ap.add_argument("--max-rows", type=int, default=C.MAX_ROWS_PER_RUN, help="รอบนี้ไม่เกินกี่แถวต่อตาราง (0 = ไม่จำกัด)")
    ap.add_argument("--restart", action="store_true", help="ล้างตารางแล้วเริ่มใหม่ (ต้องใส่ --table)")
    a = ap.parse_args()
    if a.restart and not a.table:
        raise SystemExit("--restart ต้องระบุ --table ด้วย (กันล้างทุกตารางโดยไม่ตั้งใจ)")
    start_log("phase1")
    run_id = new_run_id()
    crm, tc = crm_connect(), target_connect()
    log(f"Phase 1 · run_id {run_id}")
    for table in ([a.table] if a.table else C.TABLES):
        try:
            run_initial(crm, tc, table, a.max_rows, run_id, a.restart)
        except Exception as e:                                     # พัง: บันทึกไว้ แล้วไปตารางถัดไป · รอบหน้าทำต่อเอง
            log(f"{table}: พัง ✗ {type(e).__name__}: {str(e)[:200]}")
            try:
                tc.rollback(); history_end(tc, run_id, table, "failed", {}, f"{type(e).__name__}: {e}")
            except Exception:
                tc, crm = target_connect(), crm_connect()          # connection หลุด → เปิดใหม่
    log("จบ Phase 1 · ดูสถานะ: python step1_check.py")


if __name__ == "__main__":
    main()
