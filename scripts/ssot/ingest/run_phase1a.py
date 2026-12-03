# -*- coding: utf-8 -*-
"""รันทั้ง Phase 1A ตามลำดับ — ใช้ทั้งโหลดครั้งแรก และรอบกลางคืน 00:00 (Task Scheduler)

    python scripts/ssot/ingest/run_phase1a.py --plan       แสดงลำดับ + ประมาณเวลา (ไม่แตะฐานใด)
    python scripts/ssot/ingest/run_phase1a.py              โหลด → ตรวจ ทุก BU ตามลำดับ

ลำดับ: สาย A = K2 → D365 → CRM → ITEC ทีละระบบ · สาย B = ITOS คู่ขนาน (ช้าเพราะ linked server) · แล้วค่อยตรวจ
แต่ละขั้นเป็น process แยก → BU หนึ่งพัง BU ถัดไปยังเดินต่อ · รันซ้ำ = ทำต่อจากจุดที่ค้าง
ก่อนรันครั้งแรกต้องผ่าน 00_create_db --apply และ 02_create_raw_tables --apply แล้ว
"""
import argparse
import json
import math
import subprocess
import sys
import time

from lib import HERE, OUT, log
from manifest import BATCH, TABLES

ORDER = ["k2", "itos", "d365", "crm", "itec"]          # สาย A ทำทีละระบบ (ยกเว้น itos = สาย B คู่ขนาน)
SEC_PER_BATCH = 4                                           # วัดได้ 2–5 วินาที / 50k แถว


def plan():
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
    cmd = [sys.executable, str(HERE / script), *args]
    log("▶", " ".join(cmd[1:]))
    return subprocess.run(cmd).returncode


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--no-validate", action="store_true")
    a = ap.parse_args()
    if a.plan:
        plan(); return
    t0 = time.time(); bad = []
    # สาย B: ITOS ช้า (linked server ~60 วิ/batch) → รันคู่ขนานกับสาย A ที่เหลือ
    log("▶ (คู่ขนาน) 03_load_raw.py --bu itos")
    itos = subprocess.Popen([sys.executable, str(HERE / "03_load_raw.py"), "--bu", "itos"])
    for bu in [b for b in ORDER if b != "itos"]:                     # สาย A: K2 → D365 → CRM → ITEC
        if step("03_load_raw.py", "--bu", bu):
            bad.append(bu)
    if itos.wait():
        bad.append("itos")
    if not a.no_validate:                                           # ตรวจหลังทั้ง 2 สายเสร็จ
        for bu in ORDER:
            step("04_validate.py", "--bu", bu, *(["--no-source"] if bu == "itec" else []))
    log(f"เสร็จ {(time.time() - t0) / 60:.0f} นาที" + (f" · มีปัญหา: {bad}" if bad else ""))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
