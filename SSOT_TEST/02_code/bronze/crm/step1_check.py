# -*- coding: utf-8 -*-
"""
ขั้น 1 · เช็กว่าพร้อมไหม + ดูสถานะ (อ่านอย่างเดียว ไม่เขียนอะไร) — รันได้บ่อยเท่าที่อยากดู

    python step1_check.py            จำนวนแถว CRM = นับจริง COUNT(*) (ทั้ง 4 ตารางใช้ไม่กี่วินาที–นาที)
    python step1_check.py --fast     จำนวนแถว CRM = ค่าประมาณจาก information_schema (เร็ว แต่คลาด 10–20% หรือมากกว่า)

แสดง: ต่อ CRM ได้ไหม · ต่อเครื่อง 250 ได้ไหม · แต่ละตาราง CRM มีกี่แถว · 250 มีแล้วกี่แถว · อยู่ Phase ไหน · รอบหน้าจะทำอะไร
"""
import sys

import config as C
from common import crm_connect, get_state, raw_count, target_connect

EXACT = "--fast" not in sys.argv          # ค่าเริ่มต้น = นับจริง

print("① ต่อ CRM ...", end=" ", flush=True)
crm = crm_connect()
with crm.cursor() as c:
    c.execute("SELECT VERSION()")
    print("ได้ · MySQL", c.fetchone()[0])

print("② ต่อเครื่อง 250 ...", end=" ", flush=True)
tc = target_connect()
print("ได้ ·", C.TARGET_DATABASE)

print(f"\n③ สถานะ (CRM = {'นับจริง COUNT(*)' if EXACT else '~ ค่าประมาณจาก information_schema (--fast)'})\n")
print(f"{'ตาราง':28} {'CRM':>13} {'250 มีแล้ว':>12} {'%':>6}  {'Phase':10} {'สถานะ':9} {'id ล่าสุด':>10}  รอบหน้า")
for table in C.TABLES:
    with crm.cursor() as c:
        if EXACT:
            c.execute(f"SELECT COUNT(*) FROM `{table}`")
        else:
            c.execute("SELECT TABLE_ROWS FROM information_schema.TABLES WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s",
                      (C.CRM_DATABASE, table))
        src = c.fetchone()[0] or 0
    try:
        got = raw_count(tc, table)
    except Exception:
        got = None
    st = get_state(tc, table)
    if got is None:
        phase, status, last, nxt = "-", "-", "-", "ยังไม่มีตาราง → รัน step2_create_tables.py"
    elif C.TABLES[table].get("snapshot"):
        phase, status, last, nxt = "snapshot", (st or {}).get("status", "-"), "-", "โหลดใหม่ทั้งตาราง (ไม่มี id/เวลาให้ทำ CDC)"
    elif st is None:
        phase, status, last, nxt = "-", "-", "-", "Phase 1 เริ่มใหม่ (ล้างตาราง แล้วโหลดจาก id แรก)"
    elif st["status"] == "done":
        phase, status, last, nxt = ("1 ครบแล้ว" if st["mode"] == "full" else "2 CDC"), "done", st["last_id"], \
            f"Phase 2 CDC (แถวใหม่ + แถวที่แก้ตั้งแต่ {st['watermark']} − {C.TABLES[table]['overlap_days']} วัน)"
    else:
        phase, status, last, nxt = "1 migrate", st["status"], st["last_id"], f"Phase 1 ต่อจาก id {st['last_id']}"
    pct = f"{got / src * 100:5.1f}" if src and got is not None else "-"
    src_txt = f"{src:,}" if EXACT else f"~{src:,}"
    print(f"{table:28} {src_txt:>13} {got if got is None else format(got, ','):>12} {pct:>6}  {phase:10} {status:9} {str(last):>10}  {nxt}")

print(f"\nตั้งค่า: BATCH_ROWS = {C.BATCH_ROWS:,} · MAX_ROWS_PER_RUN = {C.MAX_ROWS_PER_RUN or 'ไม่จำกัด'} (config.py)")
if not EXACT:
    print("หมายเหตุ: ~ = ค่าประมาณของ MySQL (InnoDB) คลาดได้ 10–20% หรือมากกว่า → % เกิน 100 ได้ทั้งที่ไม่มีแถวซ้ำ · นับจริง: python step1_check.py")
else:
    print("หมายเหตุ: 250 อาจมากกว่า CRM เล็กน้อย = แถวที่ CRM ลบไปหลังโหลด (CDC ไม่เห็นการลบ → phase1_initial.py --table <ชื่อ> --restart เป็นระยะ)")
