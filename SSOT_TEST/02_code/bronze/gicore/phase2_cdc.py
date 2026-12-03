# -*- coding: utf-8 -*-
"""
Phase 2 · CDC อัปเดตรายวัน — ดึงเฉพาะแถวใหม่ + แถวที่เปลี่ยน (ใช้ได้เมื่อตารางนั้น Phase 1 ครบแล้ว)

    python phase2_cdc.py                   ทุกตารางที่ Phase 1 ครบแล้ว
    python phase2_cdc.py --table members   เฉพาะตารางเดียว

ทำงานยังไง (ต่อ 1 ตาราง)
  ก. แถวที่เปลี่ยน : cdc_col (เช่น updated_at) ≥ เวลาเริ่มรอบที่แล้ว − overlap_days
                    → ลบแถว id เดียวกันใน 250 แล้วใส่ใหม่ (upsert · ไม่มีแถวซ้ำ)
                    อ่านเรียงตาม (cdc_col, id) ให้ GI Core ใช้ index ของ cdc_col ไม่สแกนทั้งตาราง
  ข. แถวใหม่      : id > id สูงสุดที่มีใน 250 → เพิ่มต่อท้าย
  ค. จำเวลา GI Core ตอนเริ่มรอบนี้ → รอบหน้าเริ่มจากตรงนี้

ข้อจำกัด: แถวที่ถูก "ลบ" ที่ GI Core ยังค้างอยู่ใน 250 → เดือนละครั้งควร phase1_initial.py --table <ชื่อ> --restart
"""
import argparse
import time
from datetime import timedelta

import config as C
from common import (lock_table, unlock_table, src_connect, src_now, get_state, history_end, history_start, insert_rows, log, max_id, new_run_id,
                    read_batch, save_state, start_log, target_columns, target_connect, upsert_rows)


def _run_cdc(src, tc, table, run_id):
    """อัปเดต 1 ตาราง · คืน 'done' หรือ 'skip' (Phase 1 ยังไม่ครบ)"""
    cfg = C.TABLES[table]
    key, col = cfg["key"], cfg["cdc_col"]
    st = get_state(tc, table)
    if not st or st["status"] != "done":
        log(f"{table}: Phase 1 ยังไม่ครบ → ข้าม (รัน phase1_initial.py ก่อน)")
        return "skip"

    started = src_now(src)                                       # เวลาเริ่มรอบนี้ (จะกลายเป็นจุดเริ่มรอบหน้า)
    since = st["watermark"] - timedelta(days=cfg["overlap_days"])
    top = max_id(tc, table, key)                                 # id สูงสุดใน 250 ตอนเริ่ม
    cols = target_columns(tc, table)
    ci, ki = cols.index(col), cols.index(key)
    history_start(tc, run_id, table, "incr", since)
    h = dict(rows=0, batches=0, read=0.0, write=0.0, last_id=top)
    log(f"{table}: CDC · แถวที่เปลี่ยนตั้งแต่ {since} · แถวใหม่ id > {top:,}")

    # ก. แถวที่เปลี่ยน (เฉพาะ id ที่มีอยู่แล้ว) — เดินหน้าทีละ batch ด้วยคู่ (เวลา, id) ล่าสุด
    last_t, last_k, changed = since, 0, 0
    while True:
        t0 = time.time()
        data = read_batch(src, table, cols,
                          f"`{key}` <= %s AND (`{col}` > %s OR (`{col}` = %s AND `{key}` > %s))",
                          (top, last_t, last_t, last_k), f"`{col}`, `{key}`")
        t1 = time.time()
        if not data:
            break
        upsert_rows(tc, table, cols, key, data, run_id)
        tc.commit()
        changed += len(data)
        last_t, last_k = data[-1][ci], data[-1][ki]
        h.update(rows=h["rows"] + len(data), batches=h["batches"] + 1, read=h["read"] + t1 - t0, write=h["write"] + time.time() - t1)
        log(f"  {table} แก้ไข {len(data):,} แถว · อ่าน {t1 - t0:.1f}s · เขียน {time.time() - t1:.1f}s")
        if len(data) < C.BATCH_ROWS:
            break

    # ข. แถวใหม่ (id > ที่มี)
    last_id, new = top, 0
    while True:
        t0 = time.time()
        data = read_batch(src, table, cols, f"`{key}` > %s", (last_id,), f"`{key}`")
        t1 = time.time()
        if not data:
            break
        insert_rows(tc, table, cols, data, run_id)
        last_id = data[-1][ki]
        save_state(tc, table, last_id=last_id)
        tc.commit()
        new += len(data)
        h.update(rows=h["rows"] + len(data), batches=h["batches"] + 1, read=h["read"] + t1 - t0,
                 write=h["write"] + time.time() - t1, last_id=last_id)
        log(f"  {table} ใหม่ {len(data):,} แถว · อ่าน {t1 - t0:.1f}s · เขียน {time.time() - t1:.1f}s · id ล่าสุด {last_id}")
        if len(data) < C.BATCH_ROWS:
            break

    # ค. จำเวลาเริ่มรอบนี้
    save_state(tc, table, mode="incr", status="done", watermark=started, last_id=last_id, run_id=run_id)
    tc.commit()
    history_end(tc, run_id, table, "done", h)
    log(f"{table}: CDC ✓ แก้ไข {changed:,} · ใหม่ {new:,} แถว · รอบหน้าเริ่มจาก {started}")
    return "done"



def run_cdc(src, tc, table, *args, **kw):
    """ห่อ _run_cdc ด้วยล็อกรายตาราง — มีรอบอื่นโหลดตารางนี้อยู่ → ข้าม (ไม่โหลดซ้อน)"""
    if not lock_table(tc, table):
        log(f"{table}: ⚠ มีรอบอื่นกำลังโหลดตารางนี้อยู่ → ข้ามรอบนี้ (กันแถวซ้ำ)")
        return "locked"
    try:
        return _run_cdc(src, tc, table, *args, **kw)
    finally:
        unlock_table(tc, table)


def main():
    ap = argparse.ArgumentParser(description="Phase 2 · CDC อัปเดตรายวัน")
    ap.add_argument("--table", choices=list(C.TABLES), help="เฉพาะตารางนี้ (ไม่ใส่ = ทุกตาราง)")
    a = ap.parse_args()
    start_log("phase2")
    run_id = new_run_id()
    src, tc = src_connect(), target_connect()
    log(f"Phase 2 · run_id {run_id}")
    for table in ([a.table] if a.table else C.TABLES):
        try:
            run_cdc(src, tc, table, run_id)
        except Exception as e:
            log(f"{table}: พัง ✗ {type(e).__name__}: {str(e)[:200]}")
            try:
                tc.rollback(); history_end(tc, run_id, table, "failed", {}, f"{type(e).__name__}: {e}")
            except Exception:
                tc, src = target_connect(), src_connect()
    log("จบ Phase 2 · ดูสถานะ: python step1_check.py")


if __name__ == "__main__":
    main()
