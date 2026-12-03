# -*- coding: utf-8 -*-
"""
รอบกลางคืนของ CRM (Task Scheduler / pipeline เรียกไฟล์นี้)

แต่ละตาราง:
- ถ้ายังโหลดครั้งแรกไม่ครบ  -> โหลดต่อจาก id ล่าสุด (phase1_initial)
- ถ้าโหลดครบแล้ว            -> ดึงเฉพาะแถวใหม่และแถวที่แก้ไข (phase2_cdc)
ตารางไหนล้ม ตารางอื่นยังทำต่อ และจบด้วย exit code 1

วิธีใช้:
    python nightly.py
    python nightly.py --max-rows 5000000     โหลดครั้งแรกไม่เกิน 5 ล้านแถวต่อตาราง
    python nightly.py --table members        เฉพาะตารางเดียว
"""
import argparse
import sys

import config as C
from common import crm_connect, get_state, history_end, log, new_run_id, start_log, target_connect
from phase1_initial import run_initial
from phase2_cdc import run_cdc


def main():
    parser = argparse.ArgumentParser(description="รอบกลางคืนของ CRM")
    parser.add_argument("--max-rows", type=int, default=C.MAX_ROWS_PER_RUN, help="โหลดครั้งแรก: ไม่เกินกี่แถวต่อตาราง (0 = ไม่จำกัด)")
    parser.add_argument("--table", choices=list(C.TABLES), help="เฉพาะตารางนี้ (ไม่ใส่ = ทุกตาราง)")
    parser.add_argument("--run-id", type=int, default=0, help="เลขรอบ (ไม่ใส่ = ใช้เวลาตอนนี้)")
    args = parser.parse_args()

    start_log(f"nightly_{args.table}" if args.table else "nightly")
    run_id = args.run_id or new_run_id()
    crm = crm_connect()
    tc = target_connect()
    log(f"nightly · run_id {run_id} · Phase 1 max {args.max_rows or 'ไม่จำกัด'} แถว/ตาราง")

    tables = [args.table] if args.table else C.TABLES
    failed = []
    for table in tables:
        try:
            state = get_state(tc, table)
            if state and state["status"] == "done":
                run_cdc(crm, tc, table, run_id)
            else:
                run_initial(crm, tc, table, args.max_rows, run_id)
        except Exception as e:
            failed.append(table)
            log(f"{table}: ล้ม {type(e).__name__}: {str(e)[:200]} -> คืนถัดไปทำต่อเอง")
            try:
                tc.rollback()
                history_end(tc, run_id, table, "failed", {}, f"{type(e).__name__}: {e}")
            except Exception:
                tc = target_connect()  # connection เสีย ต่อใหม่ให้ตารางถัดไป
                crm = crm_connect()

    if failed:
        log(f"จบรอบ · ตารางที่ล้ม: {failed}")
        sys.exit(1)
    log("จบรอบ · ไม่มีตารางล้ม")
    sys.exit(0)


if __name__ == "__main__":
    main()
