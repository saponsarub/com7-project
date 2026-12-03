# -*- coding: utf-8 -*-
"""
ดึงเฉพาะข้อมูลที่เปลี่ยนจาก CRM (ใช้กับตารางที่โหลดครั้งแรกครบแล้ว)

วิธีใช้:
    python phase2_cdc.py                   ทุกตาราง
    python phase2_cdc.py --table members   เฉพาะตารางเดียว

ขั้นตอนต่อ 1 ตาราง:
1. แถวที่แก้ไข: cdc_col (เช่น updated_at) ตั้งแต่เวลาเริ่มรอบก่อนลบ overlap_days
   ลบแถว id เดียวกันในเครื่อง 250 แล้วใส่ใหม่ อ่านเรียงตาม (cdc_col, id) เพื่อให้ CRM ใช้ index
2. แถวใหม่: id มากกว่า id สูงสุดที่มีอยู่ เพิ่มต่อท้าย
3. จำเวลา CRM ตอนเริ่มรอบนี้ไว้ รอบหน้าเริ่มจากตรงนี้

ข้อจำกัด: แถวที่ถูกลบใน CRM จะยังค้างในเครื่อง 250
ควรโหลดใหม่เดือนละครั้งด้วย phase1_initial.py --table <ชื่อ> --restart
"""
import argparse
import time
from datetime import timedelta

import config as C
from common import (crm_connect, crm_now, get_state, history_end, history_start, insert_rows, lock_table, log, max_id,
                    new_run_id, read_batch, save_state, start_log, target_columns, target_connect, unlock_table, upsert_rows)


def _run_cdc(crm, tc, table, run_id):
    """อัปเดต 1 ตาราง คืนค่า 'done' หรือ 'skip' (ถ้ายังโหลดครั้งแรกไม่ครบ)"""
    cfg = C.TABLES[table]
    key = cfg["key"]
    time_col = cfg["cdc_col"]

    state = get_state(tc, table)
    if not state or state["status"] != "done":
        log(f"{table}: Phase 1 ยังไม่ครบ -> ข้าม (รัน phase1_initial.py ก่อน)")
        return "skip"

    started = crm_now(crm)  # เวลาเริ่มรอบนี้ จะเป็นจุดเริ่มของรอบหน้า
    since = state["watermark"] - timedelta(days=cfg["overlap_days"])
    top_id = max_id(tc, table, key)  # id สูงสุดในเครื่อง 250 ตอนเริ่ม
    cols = target_columns(tc, table)
    time_index = cols.index(time_col)
    key_index = cols.index(key)

    history_start(tc, run_id, table, "incr", since)
    stats = dict(rows=0, batches=0, read=0.0, write=0.0, last_id=top_id)
    log(f"{table}: CDC · แถวที่เปลี่ยนตั้งแต่ {since} · แถวใหม่ id > {top_id:,}")

    # 1. แถวที่แก้ไข (เฉพาะ id ที่มีอยู่แล้ว) เดินทีละก้อนด้วยคู่ (เวลา, id) ล่าสุด
    last_time = since
    last_key = 0
    changed = 0
    while True:
        t0 = time.time()
        rows = read_batch(crm, table, cols,
                          f"`{key}` <= %s AND (`{time_col}` > %s OR (`{time_col}` = %s AND `{key}` > %s))",
                          (top_id, last_time, last_time, last_key),
                          f"`{time_col}`, `{key}`")
        t1 = time.time()
        if not rows:
            break
        upsert_rows(tc, table, cols, key, rows, run_id)
        tc.commit()
        changed += len(rows)
        last_time = rows[-1][time_index]
        last_key = rows[-1][key_index]
        stats["rows"] += len(rows)
        stats["batches"] += 1
        stats["read"] += t1 - t0
        stats["write"] += time.time() - t1
        log(f"  {table} แก้ไข {len(rows):,} แถว · อ่าน {t1 - t0:.1f}s · เขียน {time.time() - t1:.1f}s")
        if len(rows) < C.BATCH_ROWS:
            break

    # 2. แถวใหม่ (id มากกว่าที่มี)
    last_id = top_id
    new = 0
    while True:
        t0 = time.time()
        rows = read_batch(crm, table, cols, f"`{key}` > %s", (last_id,), f"`{key}`")
        t1 = time.time()
        if not rows:
            break
        insert_rows(tc, table, cols, rows, run_id)
        last_id = rows[-1][key_index]
        save_state(tc, table, last_id=last_id)
        tc.commit()
        new += len(rows)
        stats["rows"] += len(rows)
        stats["batches"] += 1
        stats["read"] += t1 - t0
        stats["write"] += time.time() - t1
        stats["last_id"] = last_id
        log(f"  {table} ใหม่ {len(rows):,} แถว · อ่าน {t1 - t0:.1f}s · เขียน {time.time() - t1:.1f}s · id ล่าสุด {last_id}")
        if len(rows) < C.BATCH_ROWS:
            break

    # 3. จำเวลาเริ่มรอบนี้
    save_state(tc, table, mode="incr", status="done", watermark=started, last_id=last_id, run_id=run_id)
    tc.commit()
    history_end(tc, run_id, table, "done", stats)
    log(f"{table}: CDC เสร็จ · แก้ไข {changed:,} · ใหม่ {new:,} แถว · รอบหน้าเริ่มจาก {started}")
    return "done"


def run_cdc(src, tc, table, *args, **kwargs):
    """ล็อกตารางก่อนดึง ถ้ามีรอบอื่นกำลังดึงตารางนี้อยู่ให้ข้าม (กันแถวซ้ำ)"""
    if C.TABLES[table].get("snapshot"):                     # ทำ CDC ไม่ได้ → โหลดใหม่ทั้งตาราง
        from snapshot import run_snapshot
        return run_snapshot(src, tc, table, *args, **kwargs)
    if not lock_table(tc, table):
        log(f"{table}: มีรอบอื่นกำลังโหลดตารางนี้อยู่ -> ข้ามรอบนี้")
        return "locked"
    try:
        return _run_cdc(src, tc, table, *args, **kwargs)
    finally:
        unlock_table(tc, table)


def main():
    parser = argparse.ArgumentParser(description="ดึงเฉพาะข้อมูลที่เปลี่ยนจาก CRM")
    parser.add_argument("--table", choices=list(C.TABLES), help="เฉพาะตารางนี้ (ไม่ใส่ = ทุกตาราง)")
    args = parser.parse_args()

    start_log("phase2")
    run_id = new_run_id()
    crm = crm_connect()
    tc = target_connect()
    log(f"Phase 2 · run_id {run_id}")

    tables = [args.table] if args.table else C.TABLES
    for table in tables:
        try:
            run_cdc(crm, tc, table, run_id)
        except Exception as e:
            log(f"{table}: ล้ม {type(e).__name__}: {str(e)[:200]}")
            try:
                tc.rollback()
                history_end(tc, run_id, table, "failed", {}, f"{type(e).__name__}: {e}")
            except Exception:
                tc = target_connect()
                crm = crm_connect()
    log("จบ Phase 2 · ดูสถานะ: python step1_check.py")


if __name__ == "__main__":
    main()
