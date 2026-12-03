# -*- coding: utf-8 -*-
"""วัดความเร็วเครือข่ายระหว่างเครื่องนี้กับเครื่อง 250 (ใช้ข้อมูลจำลอง 'x' ไม่ใช่ข้อมูลลูกค้า · ไม่เขียนอะไรลงฐาน)

    python net_speed.py

ingest "เขียน" ลง 250 = อัปโหลด → ถ้าอัปโหลดต่ำกว่า ~10 Mbit/s การโหลดครั้งแรกจะช้ามาก (bcp ก็ไม่ช่วย)
ผล 18 พ.ย. 2026 (Wi-Fi PGRC7-Spare): ดาวน์โหลด 5–11 Mbit/s · อัปโหลด 0.1–0.3 Mbit/s
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "ingest"))
from lib import target_connect                                    # noqa: E402

cn = target_connect(autocommit=True)
c = cn.cursor()
for _ in range(2):                                                # ดาวน์โหลด: 250 ส่งข้อความ 5 MB กลับมา
    t0 = time.time(); c.execute("SELECT REPLICATE(CAST('x' AS varchar(max)), 5000000)").fetchone(); dt = time.time() - t0
    print(f"ดาวน์โหลด 5 MB จาก 250 : {dt:6.1f}s → {40 / dt:6.1f} Mbit/s", flush=True)
s = "y" * 1_000_000
for _ in range(2):                                                # อัปโหลด: ส่งข้อความ 1 MB ไป 250 (ไม่เก็บ)
    t0 = time.time(); c.execute("SELECT LEN(CAST(? AS varchar(max)))", s).fetchone(); dt = time.time() - t0
    print(f"อัปโหลด 1 MB ไป 250    : {dt:6.1f}s → {8 / dt:6.1f} Mbit/s", flush=True)
print("อัปโหลด ≥ 10 Mbit/s = พอสำหรับโหลดครั้งแรก · ต่ำกว่า 1 Mbit/s = เปลี่ยนเครือข่าย (LAN สาย / Wi-Fi หลัก) หรือรันบนเครื่อง 250")
