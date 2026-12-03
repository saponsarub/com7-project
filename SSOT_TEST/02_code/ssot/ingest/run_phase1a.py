# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════════════════════════════╗
║  run_phase1a.py — ตัวคุมรอบ: เรียก 03 (ดึง) แล้ว 04 (ตรวจ) ให้ครบในคำสั่งเดียว            ║
║  Task Scheduler เรียกไฟล์นี้ (ผ่าน run_ingest.ps1) ทุกคืน                                ║
╚══════════════════════════════════════════════════════════════════════════════════════╝

    python run_phase1a.py --bu crm                     CRM: ดึงจนครบ → ตรวจ
    python run_phase1a.py --bu crm --max-batches 200   CRM: ดึงไม่เกิน 200 batch/ตาราง (= 10 ล้านแถว) → ตรวจ · รอบหน้าทำต่อ
    python run_phase1a.py --bu crm --bu k2             หลาย BU
    python run_phase1a.py                              ทุก BU
    python run_phase1a.py --plan                       แสดงลำดับ + ประมาณเวลา (ไม่แตะฐานใด)
    python run_phase1a.py --bu crm --no-validate       ดึงอย่างเดียว ไม่ตรวจ

ลำดับ: สาย A = K2 → D365 → CRM → ITEC ทีละระบบ · สาย B = ITOS คู่ขนาน (ช้าเพราะ linked server) · แล้วค่อยตรวจ
แต่ละขั้นเป็น process แยก → BU หนึ่งพัง BU ถัดไปยังเดินต่อ · รันซ้ำ = ทำต่อจากจุดที่ค้าง
ทุกขั้นในรอบเดียวกันใช้ run_id เดียวกัน (เวลาเริ่ม yyyymmddhhmmss) → meta.load_history ของคืนนั้นดูได้ด้วย WHERE run_id = ...
ก่อนรันครั้งแรกต้องผ่าน 00_create_db --apply และ 02_create_raw_tables --apply แล้ว
"""
import argparse
import json
import math
import subprocess
import sys
import time
from datetime import datetime

from lib import HERE, OUT, log, start_log
from manifest import BATCH, TABLES

ORDER = ["k2", "itos", "d365", "crm", "gicore", "itec"]   # สาย A ทำทีละระบบ (ยกเว้น itos = สาย B คู่ขนาน)
SEC_PER_BATCH = 4                                           # วัดได้ 2–5 วินาที / 50k แถว


def plan():
    """--plan: พิมพ์ทุกตารางพร้อมจำนวนแถว/จำนวน batch และเวลาโดยประมาณ (อ่านจาก _out/discover_summary.json · ไม่ต่อฐาน)"""
    p = OUT / "discover_summary.json"
    rows = {s["table"]: s.get("rows", 0) for s in json.loads(p.read_text(encoding="utf-8"))} if p.exists() else {}
    tot = 0
    for bu in ORDER:
        ts = [t for t in TABLES if t.bu == bu]
        print(f"\n[{bu}]")
        for t in ts:
            r = rows.get(t.fq, 0); b = math.ceil(r / BATCH)
            if not t.wait:
                tot += b
            flag = f"รอ: {t.wait}" if t.wait else ""
            print(f"  {t.name:28} {t.mode:9} {r:>13,} แถว (ก่อนกรอง) {b:>6,} batch  {flag}")
    print(f"\nรวม ≤ {tot:,} batch ≈ {tot * SEC_PER_BATCH / 3600:.1f} ชม. (ก่อนกรองปี 2023 / dou7+bnn — ของจริงน้อยกว่านี้)")


def step(script, *args):
    """รันสคริปต์ 1 ตัวเป็น process แยก (เช่น 03_load_raw.py --bu crm) แล้วรอจนจบ · คืน exit code (0 = ไม่มีปัญหา)"""
    cmd = [sys.executable, str(HERE / script), *args]
    log("▶", " ".join(cmd[1:]))
    return subprocess.run(cmd).returncode


def main():
    """1. ออกเลขรอบ (run_id = เวลาเริ่ม) 1 เลขใช้ทั้งคืน
       2. รัน 03_load_raw ทีละ BU (ITOS คู่ขนาน) — ส่ง --max-batches ต่อให้ถ้าใส่มา
       3. รัน 04_validate ทุก BU ที่เลือก
       4. exit 1 ถ้ามี BU ไหนพัง (Task Scheduler แสดง LastTaskResult = 1)
    """
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--no-validate", action="store_true")
    ap.add_argument("--bu", action="append", choices=ORDER, help="เฉพาะ BU นี้ (ใส่ซ้ำได้) · ไม่ใส่ = ทุก BU")
    ap.add_argument("--max-batches", type=int, default=0, help="หยุดหลัง N batch ต่อตาราง · คืนถัดไปทำต่อ (0 = ไม่จำกัด)")
    a = ap.parse_args()
    if a.plan:
        plan(); return
    bus = [b for b in ORDER if not a.bu or b in a.bu]
    extra = ["--max-batches", str(a.max_batches)] if a.max_batches else []
    start_log("run_phase1a")
    t0 = time.time(); bad = []
    rid = datetime.now().strftime("%Y%m%d%H%M%S")
    log(f"run_id {rid} · BU {bus}" + (f" · max {a.max_batches} batch/ตาราง" if extra else ""))
    # สาย B: ITOS ช้า (linked server ~60 วิ/batch) → รันคู่ขนานกับสาย A ที่เหลือ
    itos = None
    if "itos" in bus:
        log("▶ (คู่ขนาน) 03_load_raw.py --bu itos")
        itos = subprocess.Popen([sys.executable, str(HERE / "03_load_raw.py"), "--bu", "itos", "--run-id", rid, *extra])
    for bu in [b for b in bus if b != "itos"]:                       # สาย A: K2 → D365 → CRM → ITEC
        if step("03_load_raw.py", "--bu", bu, "--run-id", rid, *extra):
            bad.append(bu)
    if itos and itos.wait():
        bad.append("itos")
    if not a.no_validate:                                           # ตรวจหลังทั้ง 2 สายเสร็จ
        for bu in bus:
            if step("04_validate.py", "--bu", bu, "--run-id", rid, *(["--all-status"] if extra else []),
                    *(["--no-source"] if bu == "itec" else [])):
                bad.append(f"{bu}:validate")
    log(f"รอบ {rid} เสร็จ {(time.time() - t0) / 60:.0f} นาที" + (f" · มีปัญหา: {bad}" if bad else ""))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
