# -*- coding: utf-8 -*-
"""
รอบกลางคืน (Task Scheduler เรียกไฟล์นี้) — เลือก Phase ให้เองทีละตาราง

    python nightly.py                    ตาม MAX_ROWS_PER_RUN ใน config.py
    python nightly.py --max-rows 5000000 คืนนี้ Phase 1 ไม่เกิน 5 ล้านแถวต่อตาราง
    python nightly.py --table members    เฉพาะตารางเดียว (Airflow ใช้แบบนี้: 1 task ต่อ 1 ตาราง)

  ตารางที่ Phase 1 ยังไม่ครบ → Phase 1 ต่อจาก id ล่าสุด (ไม่เกิน max rows)
  ตารางที่ Phase 1 ครบแล้ว  → Phase 2 CDC (แถวใหม่ + แถวที่ updatedAt เปลี่ยน)
  ตารางหนึ่งพัง ตารางอื่นยังทำต่อ · exit 1 ถ้ามีตารางพัง (Task Scheduler แสดง LastTaskResult = 1)
  CDC ไม่เห็นแถวที่ถูกลบที่ต้นทาง → เดือนละครั้ง: python phase1_initial.py --table <ชื่อ> --restart (ทั้งฐานเล็ก ~2 นาที)
"""
import argparse
import sys

import config as C
from common import src_connect, get_state, history_end, log, new_run_id, start_log, target_connect
from phase1_initial import run_initial
from phase2_cdc import run_cdc


def main():
    ap = argparse.ArgumentParser(description="รอบกลางคืน: Phase 1 ต่อ หรือ Phase 2 CDC")
    ap.add_argument("--max-rows", type=int, default=C.MAX_ROWS_PER_RUN, help="Phase 1: ไม่เกินกี่แถวต่อตาราง (0 = ไม่จำกัด)")
    ap.add_argument("--table", choices=list(C.TABLES), help="เฉพาะตารางนี้ (ไม่ใส่ = ทุกตาราง)")
    ap.add_argument("--run-id", type=int, default=0, help="เลขรอบ (Airflow ส่งให้ทุก task ใช้เลขเดียวกัน · ไม่ใส่ = เวลาตอนนี้)")
    a = ap.parse_args()
    start_log(f"nightly_{a.table}" if a.table else "nightly")
    run_id = a.run_id or new_run_id()
    src, tc = src_connect(), target_connect()
    log(f"nightly · run_id {run_id} · Phase 1 max {a.max_rows or 'ไม่จำกัด'} แถว/ตาราง")
    failed = []
    for table in ([a.table] if a.table else C.TABLES):
        try:
            st = get_state(tc, table)
            if st and st["status"] == "done":
                run_cdc(src, tc, table, run_id)
            else:
                run_initial(src, tc, table, a.max_rows, run_id)
        except Exception as e:
            failed.append(table)
            log(f"{table}: พัง ✗ {type(e).__name__}: {str(e)[:200]} → คืนถัดไปทำต่อเอง")
            try:
                tc.rollback(); history_end(tc, run_id, table, "failed", {}, f"{type(e).__name__}: {e}")
            except Exception:
                tc, src = target_connect(), src_connect()
    log("จบรอบ" + (f" · พัง: {failed}" if failed else " · ไม่มีตารางพัง"))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
