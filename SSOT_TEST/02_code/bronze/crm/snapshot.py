# -*- coding: utf-8 -*-
"""
โหลดใหม่ทั้งตารางทุกคืน (snapshot) — ใช้กับตารางที่ config.TABLES ตั้ง snapshot=True
เพราะสิทธิ์ CRM ไม่ให้อ่าน id / คอลัมน์เวลา จึงจำไม่ได้ว่าดึงถึงไหน และหาแถวที่แก้ไม่ได้ (เช่น member_backup_register)

ไม่ได้รันเอง — phase1_initial / phase2_cdc / nightly เรียก run_snapshot ให้เมื่อเจอตารางแบบนี้

ขั้นตอน
  1. นับแถว CRM
  2. อ่านทีละ 50,000 แถว เรียงทุกคอลัมน์ + OFFSET (ลำดับคงที่) → พักใน stg.crm__<ตาราง>__snap
  3. นับแถว CRM อีกครั้ง · ถ้าจำนวนเปลี่ยนระหว่างอ่าน (มีคนเพิ่ม/ลบ) → OFFSET อาจเลื่อน → อ่านใหม่ (สูงสุด 3 ครั้ง)
  4. แทนที่ raw ทั้งตารางใน transaction เดียว — ระหว่างโหลด คนอ่าน raw ยังเห็นของรอบก่อนครบ
แถวที่ซ้ำกันทุกคอลัมน์ใน CRM (มีจริง) เก็บซ้ำตามต้นทาง
"""
import time

import config as C
from common import _insert_sql, crm_now, history_end, history_start, lock_table, log, save_state, target_columns, unlock_table

TRIES = 3


def _crm_count(crm, table):
    with crm.cursor() as cur:
        cur.execute(f"SELECT COUNT(*) FROM `{table}`")
        return cur.fetchone()[0]


def _read_to_stage(crm, tc, table, cols, stage, run_id, h):
    """อ่านทั้งตารางลง stage (ล้างก่อน) · คืนจำนวนแถว"""
    col_list = ", ".join(f"`{c}`" for c in cols)
    sql = f"SELECT {col_list} FROM `{table}` ORDER BY {col_list} LIMIT {C.BATCH_ROWS} OFFSET %s"
    cur = tc.cursor()
    cur.execute(f"TRUNCATE TABLE {stage}")
    tc.commit()
    cur.fast_executemany = True
    insert = _insert_sql(stage, cols)
    n = 0
    while True:
        t0 = time.time()
        with crm.cursor() as c:
            c.execute(sql, (n,))
            rows = c.fetchall()
        t1 = time.time()
        if rows:
            cur.executemany(insert, [tuple(r) + (run_id,) for r in rows])
            tc.commit()
        n += len(rows)
        h.update(batches=h["batches"] + 1, read=h["read"] + t1 - t0, write=h["write"] + time.time() - t1)
        log(f"  {table} snapshot +{len(rows):,} แถว (รวม {n:,}) · อ่าน {t1 - t0:.1f}s · เขียน {time.time() - t1:.1f}s")
        if len(rows) < C.BATCH_ROWS:
            return n


def _run_snapshot(crm, tc, table, run_id):
    raw = f"{C.TARGET_SCHEMA}.[{table}]"
    stage = f"stg.[{C.BU}__{table}__snap]"
    cols = target_columns(tc, table)
    col_list = ", ".join(f"[{c}]" for c in cols) + ", [_run_id]"
    started = crm_now(crm)
    history_start(tc, run_id, table, "snap")
    h = dict(rows=0, batches=0, read=0.0, write=0.0)

    cur = tc.cursor()
    cur.execute(f"IF OBJECT_ID('stg.{C.BU}__{table}__snap') IS NOT NULL DROP TABLE {stage}")
    cur.execute(f"SELECT TOP 0 {col_list} INTO {stage} FROM {raw}")
    tc.commit()

    for attempt in range(1, TRIES + 1):
        before = _crm_count(crm, table)
        n = _read_to_stage(crm, tc, table, cols, stage, run_id, h)
        after = _crm_count(crm, table)
        if before == after == n:
            break
        log(f"{table}: จำนวนแถวเปลี่ยนระหว่างอ่าน (ก่อน {before:,} · อ่านได้ {n:,} · หลัง {after:,}) → อ่านใหม่ ครั้งที่ {attempt}")
    else:
        raise RuntimeError(f"{table}: อ่าน {TRIES} ครั้งจำนวนแถวไม่นิ่ง — ไม่แทนที่ raw (ข้อมูลรอบก่อนยังอยู่)")

    t0 = time.time()
    cur.execute(f"TRUNCATE TABLE {raw}")                                     # อยู่ใน transaction เดียวกับ INSERT
    cur.execute(f"INSERT INTO {raw} ({col_list}) SELECT {col_list} FROM {stage}")
    save_state(tc, table, mode="snap", status="done", stage="raw", rows=n, batches=h["batches"],
               watermark=started, run_id=run_id)
    tc.commit()
    cur.execute(f"DROP TABLE {stage}")
    tc.commit()
    h.update(rows=n, write=h["write"] + time.time() - t0)
    history_end(tc, run_id, table, "done", h)
    log(f"{table}: snapshot เสร็จ ✓ {n:,} แถว (แทนที่ทั้งตาราง)")
    return "done"


def run_snapshot(crm, tc, table, run_id, *args, **kwargs):
    """ล็อกตารางก่อน — มีรอบอื่นโหลดตารางนี้อยู่ → ข้าม"""
    if not lock_table(tc, table):
        log(f"{table}: มีรอบอื่นกำลังโหลดตารางนี้อยู่ -> ข้ามรอบนี้")
        return "locked"
    try:
        return _run_snapshot(crm, tc, table, run_id)
    finally:
        unlock_table(tc, table)
